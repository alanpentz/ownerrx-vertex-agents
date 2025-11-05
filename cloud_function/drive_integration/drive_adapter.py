"""
Google Drive API Adapter for OwnerRx Coaching Session Processing

Handles all Google Drive operations:
- Reading transcripts from upload folder
- Creating organized folder structures
- Uploading session artifacts
- Managing permissions and sharing
"""

import os
import io
from typing import Dict, List, Optional, Tuple
from pathlib import Path
from datetime import datetime

try:
    from google.oauth2 import service_account
    from google.auth import default
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaIoBaseDownload, MediaFileUpload, MediaIoBaseUpload
    from googleapiclient.errors import HttpError
except ImportError:
    print("Google API libraries not installed. Run: pip install google-auth google-api-python-client")


class DriveAdapter:
    """
    Adapter for Google Drive operations with coaching session-specific functionality
    """

    # MIME types
    FOLDER_MIME = 'application/vnd.google-apps.folder'
    TEXT_MIME = 'text/plain'
    MARKDOWN_MIME = 'text/markdown'

    def __init__(self, service_account_path: Optional[str] = None):
        """
        Initialize Drive adapter with service account credentials

        Args:
            service_account_path: Path to service account JSON key file
        """
        self.service_account_path = service_account_path or os.getenv(
            'GOOGLE_SERVICE_ACCOUNT_KEY',
            'config/service_account_key.json'
        )

        self.credentials = None
        self.service = None
        self._initialize_service()

    def _initialize_service(self):
        """Initialize Google Drive API service"""
        try:
            SCOPES = ['https://www.googleapis.com/auth/drive']

            # Try service account first
            if os.path.exists(self.service_account_path):
                try:
                    self.credentials = service_account.Credentials.from_service_account_file(
                        self.service_account_path,
                        scopes=SCOPES
                    )
                    print(f"✓ Using service account credentials")
                except Exception as sa_error:
                    print(f"Warning: Could not use service account: {sa_error}")
                    self.credentials = None

            # Fall back to Application Default Credentials
            if self.credentials is None:
                self.credentials, project = default(scopes=SCOPES)
                print(f"✓ Using Application Default Credentials (project: {project})")

            self.service = build('drive', 'v3', credentials=self.credentials)
            print(f"✓ Drive API initialized successfully")

        except Exception as e:
            print(f"Error initializing Drive service: {e}")
            raise

    def find_folder_by_name(self, folder_name: str, parent_id: Optional[str] = None) -> Optional[str]:
        """
        Find a folder by name, optionally within a parent folder

        Args:
            folder_name: Name of folder to find
            parent_id: Optional parent folder ID to search within

        Returns:
            Folder ID if found, None otherwise
        """
        try:
            query = f"name='{folder_name}' and mimeType='{self.FOLDER_MIME}' and trashed=false"
            if parent_id:
                query += f" and '{parent_id}' in parents"

            results = self.service.files().list(
                q=query,
                spaces='drive',
                fields='files(id, name)'
            ).execute()

            files = results.get('files', [])
            if files:
                return files[0]['id']
            return None

        except HttpError as error:
            print(f"Error finding folder: {error}")
            return None

    def create_folder(self, folder_name: str, parent_id: Optional[str] = None) -> Optional[str]:
        """
        Create a folder in Drive

        Args:
            folder_name: Name of folder to create
            parent_id: Optional parent folder ID

        Returns:
            ID of created folder
        """
        try:
            file_metadata = {
                'name': folder_name,
                'mimeType': self.FOLDER_MIME
            }

            if parent_id:
                file_metadata['parents'] = [parent_id]

            file = self.service.files().create(
                body=file_metadata,
                fields='id, name, webViewLink'
            ).execute()

            print(f"✓ Created folder: {folder_name} (ID: {file.get('id')})")
            return file.get('id')

        except HttpError as error:
            print(f"Error creating folder: {error}")
            return None

    def create_folder_path(self, path: str, root_folder_id: Optional[str] = None) -> Optional[str]:
        """
        Create a nested folder path (like mkdir -p)

        Args:
            path: Folder path like "Client/2025-11-03/Artifacts"
            root_folder_id: Optional root folder to start from

        Returns:
            ID of the final folder in the path
        """
        parts = [p for p in path.split('/') if p]
        current_parent = root_folder_id

        for part in parts:
            # Check if folder exists
            folder_id = self.find_folder_by_name(part, current_parent)

            if not folder_id:
                # Create it
                folder_id = self.create_folder(part, current_parent)

            current_parent = folder_id

        return current_parent

    def upload_file(self, file_name: str, content: str, parent_folder_id: Optional[str] = None,
                   mime_type: str = None) -> Optional[str]:
        """
        Upload a file to Google Drive

        Args:
            file_name: Name for the file
            content: File content as string
            parent_folder_id: Parent folder ID
            mime_type: MIME type of file (auto-detected if not provided)

        Returns:
            File ID of uploaded file
        """
        try:
            # Auto-detect MIME type
            if mime_type is None:
                if file_name.endswith('.md'):
                    mime_type = self.MARKDOWN_MIME
                else:
                    mime_type = self.TEXT_MIME

            file_metadata = {'name': file_name}
            if parent_folder_id:
                file_metadata['parents'] = [parent_folder_id]

            # Upload content as bytes
            media = MediaIoBaseUpload(
                io.BytesIO(content.encode('utf-8')),
                mimetype=mime_type,
                resumable=True
            )

            file = self.service.files().create(
                body=file_metadata,
                media_body=media,
                fields='id, name, webViewLink'
            ).execute()

            print(f"✓ Uploaded: {file_name} (ID: {file.get('id')})")
            return file.get('id')

        except HttpError as error:
            print(f"Error uploading file: {error}")
            return None

    def read_file_content(self, file_id: str) -> Optional[str]:
        """
        Read content of a text file from Drive

        Args:
            file_id: ID of file to read

        Returns:
            File content as string
        """
        try:
            request = self.service.files().get_media(fileId=file_id)
            file_content = io.BytesIO()
            downloader = MediaIoBaseDownload(file_content, request)

            done = False
            while not done:
                status, done = downloader.next_chunk()

            content = file_content.getvalue().decode('utf-8')
            return content

        except HttpError as error:
            print(f"Error reading file: {error}")
            return None

    def get_file_metadata(self, file_id: str) -> Optional[Dict]:
        """
        Get metadata for a file

        Args:
            file_id: File ID

        Returns:
            Dictionary of file metadata
        """
        try:
            file = self.service.files().get(
                fileId=file_id,
                fields='id, name, mimeType, createdTime, modifiedTime, webViewLink, parents'
            ).execute()
            return file

        except HttpError as error:
            print(f"Error getting file metadata: {error}")
            return None

    def list_files_in_folder(self, folder_id: str, mime_type: Optional[str] = None) -> List[Dict]:
        """
        List files in a folder

        Args:
            folder_id: Folder ID to list files from
            mime_type: Optional MIME type filter

        Returns:
            List of file metadata dictionaries
        """
        try:
            query = f"'{folder_id}' in parents and trashed=false"
            if mime_type:
                query += f" and mimeType='{mime_type}'"

            results = self.service.files().list(
                q=query,
                spaces='drive',
                fields='files(id, name, mimeType, createdTime, modifiedTime)',
                orderBy='createdTime desc'
            ).execute()

            return results.get('files', [])

        except HttpError as error:
            print(f"Error listing files: {error}")
            return []

    def get_folder_link(self, folder_id: str) -> str:
        """
        Get shareable web link for a folder

        Args:
            folder_id: Folder ID

        Returns:
            Web view link
        """
        return f"https://drive.google.com/drive/folders/{folder_id}"

    def parse_transcript_filename(self, filename: str) -> Tuple[Optional[str], Optional[str]]:
        """
        Parse client name and date from transcript filename

        Expected formats:
        - ClientName_YYYY-MM-DD.txt
        - ClientName_YYYYMMDD.txt
        - ClientName YYYY-MM-DD.txt

        Args:
            filename: Transcript filename

        Returns:
            Tuple of (client_name, session_date) or (None, None) if parsing fails
        """
        # Remove extension
        name_part = filename.replace('.txt', '').replace('.md', '')

        # Try different separators
        for sep in ['_', ' ', '-']:
            if sep in name_part:
                parts = name_part.rsplit(sep, 1)
                if len(parts) == 2:
                    client_name = parts[0].replace('_', ' ').replace('-', ' ').strip()
                    date_str = parts[1].strip()

                    # Try to parse date
                    try:
                        # Try YYYY-MM-DD
                        if '-' in date_str:
                            datetime.strptime(date_str, '%Y-%m-%d')
                            return client_name, date_str
                        # Try YYYYMMDD
                        elif len(date_str) == 8:
                            parsed = datetime.strptime(date_str, '%Y%m%d')
                            return client_name, parsed.strftime('%Y-%m-%d')
                    except ValueError:
                        continue

        print(f"Warning: Could not parse filename: {filename}")
        return None, None

    def setup_coaching_folder_structure(self, root_folder_name: str = "OwnerRx Coaching Sessions") -> Dict[str, str]:
        """
        Set up the standard coaching session folder structure

        Args:
            root_folder_name: Name of root folder

        Returns:
            Dictionary mapping folder names to IDs
        """
        print(f"\nSetting up folder structure: {root_folder_name}")

        # Find or create root folder
        root_id = self.find_folder_by_name(root_folder_name)
        if not root_id:
            root_id = self.create_folder(root_folder_name)

        folder_structure = {
            'root': root_id,
            'transcripts': self.create_folder_path('1_Transcripts_Upload_Here', root_id),
            'processed': self.create_folder_path('2_Processed_Sessions', root_id),
            'summaries': self.create_folder_path('3_Client_Summaries', root_id),
            'logs': self.create_folder_path('4_Processing_Logs', root_id)
        }

        print(f"\n✓ Folder structure created:")
        for name, folder_id in folder_structure.items():
            print(f"  {name}: {self.get_folder_link(folder_id)}")

        return folder_structure

    def upload_session_artifacts(self, client_name: str, session_date: str, artifacts: Dict[str, str],
                                 processed_folder_id: str) -> Dict[str, str]:
        """
        Upload all session artifacts to organized folder structure

        Args:
            client_name: Client name
            session_date: Session date (YYYY-MM-DD)
            artifacts: Dictionary of {filename: content}
            processed_folder_id: ID of "Processed Sessions" folder

        Returns:
            Dictionary mapping artifact names to file IDs
        """
        print(f"\nUploading artifacts for {client_name} - {session_date}")

        # Create folder path: Processed/ClientName/YYYY-MM-DD/
        session_folder_id = self.create_folder_path(
            f"{client_name}/{session_date}",
            processed_folder_id
        )

        uploaded_files = {}
        for filename, content in artifacts.items():
            file_id = self.upload_file(filename, content, session_folder_id)
            if file_id:
                uploaded_files[filename] = file_id

        print(f"✓ Uploaded {len(uploaded_files)} artifacts")
        print(f"✓ Folder link: {self.get_folder_link(session_folder_id)}")

        return uploaded_files

    def get_health_status(self) -> Dict:
        """
        Check health of Drive API connection

        Returns:
            Dictionary with health status
        """
        try:
            # Try to get info about the authenticated user
            about = self.service.about().get(fields='user').execute()

            return {
                "status": "healthy",
                "service_account": about.get('user', {}).get('emailAddress', 'Unknown'),
                "api_connected": True
            }

        except Exception as e:
            return {
                "status": "unhealthy",
                "error": str(e),
                "api_connected": False
            }


# Example usage
def main():
    """Test Drive adapter functionality"""

    # Initialize adapter
    adapter = DriveAdapter()

    # Check health
    health = adapter.get_health_status()
    print(f"\nDrive API Health: {health}")

    if health['status'] == 'healthy':
        # Set up folder structure
        folders = adapter.setup_coaching_folder_structure()

        # Test file operations
        test_content = "This is a test transcript for UTAK coaching session."
        test_file_id = adapter.upload_file(
            "test_transcript.txt",
            test_content,
            folders['transcripts']
        )

        if test_file_id:
            # Read it back
            content = adapter.read_file_content(test_file_id)
            print(f"\n✓ Read test file: {len(content)} characters")

            # Test parsing filename
            client, date = adapter.parse_transcript_filename("UTAK_2025-11-03.txt")
            print(f"✓ Parsed filename: Client={client}, Date={date}")

            # Test artifact upload
            test_artifacts = {
                "test_analysis.md": "# Test Analysis\n\nThis is test content.",
                "test_summary.md": "# Test Summary\n\nAnother test file."
            }

            uploaded = adapter.upload_session_artifacts(
                "UTAK",
                "2025-11-03",
                test_artifacts,
                folders['processed']
            )

            print(f"\n✓ System test completed successfully!")
            print(f"✓ Uploaded {len(uploaded)} test artifacts")


if __name__ == "__main__":
    main()
