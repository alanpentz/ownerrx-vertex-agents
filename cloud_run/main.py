"""
Cloud Run: Process Coaching Session Transcripts from Google Drive

HTTP endpoint to process transcripts with Vertex AI agent
"""

import os
import json
from datetime import datetime
from typing import Dict, Any
from flask import Flask, request, jsonify

# Import Drive adapter and Vertex AI client
try:
    from drive_integration.drive_adapter import DriveAdapter
    import vertexai
    from vertexai import agent_engines
except ImportError as e:
    print(f"Import error: {e}")


# Configuration from environment variables
PROJECT_ID = os.getenv('GCP_PROJECT', 'reflected-gamma-475220-v1')
LOCATION = os.getenv('GCP_LOCATION', 'us-central1')
AGENT_RESOURCE_NAME = os.getenv('VERTEX_AI_AGENT_NAME')
TRANSCRIPTS_FOLDER_ID = os.getenv('DRIVE_TRANSCRIPTS_FOLDER_ID')
PROCESSED_FOLDER_ID = os.getenv('DRIVE_PROCESSED_FOLDER_ID')
LOGS_FOLDER_ID = os.getenv('DRIVE_LOGS_FOLDER_ID')

# Create Flask app
app = Flask(__name__)


def process_transcript_file(file_id: str, file_name: str) -> Dict[str, Any]:
    """
    Process a transcript file through the Vertex AI agent

    Args:
        file_id: Google Drive file ID
        file_name: Name of the transcript file

    Returns:
        Dictionary with processing results
    """
    try:
        print(f"Starting processing for file: {file_name} (ID: {file_id})")

        # Initialize Drive adapter
        drive = DriveAdapter()

        # Parse client name and session date from filename
        client_name, session_date = drive.parse_transcript_filename(file_name)

        if not client_name or not session_date:
            return {
                "success": False,
                "error": f"Could not parse client name and date from filename: {file_name}",
                "filename": file_name
            }

        print(f"Parsed: Client={client_name}, Date={session_date}")

        # Read transcript content
        transcript_content = drive.read_file_content(file_id)

        if not transcript_content:
            return {
                "success": False,
                "error": "Could not read transcript content",
                "filename": file_name
            }

        print(f"Read transcript: {len(transcript_content)} characters")

        # Initialize Vertex AI
        vertexai.init(project=PROJECT_ID, location=LOCATION)

        # Get the deployed agent
        if not AGENT_RESOURCE_NAME:
            return {
                "success": False,
                "error": "VERTEX_AI_AGENT_NAME not configured",
                "filename": file_name
            }

        agent = agent_engines.get(AGENT_RESOURCE_NAME)

        # Query the agent to process the session
        print(f"Invoking Vertex AI agent...")

        query_message = f"""
Process this coaching session and generate all artifacts:

CLIENT: {client_name}
SESSION DATE: {session_date}

TRANSCRIPT:
{transcript_content}

Generate:
1. Comprehensive coaching session analysis
2. Session summary
3. Action items tracking with accountability
4. Follow-up email
5. Next session agenda
6. Longitudinal analysis

Return each artifact as a separate section with clear headers.
"""

        # Process with agent using stream_query
        response_chunks = []
        for chunk in agent.stream_query(message=query_message, user_id=client_name):
            response_chunks.append(str(chunk))

        response = "".join(response_chunks)

        print(f"Agent processing completed")

        # Parse response into artifacts
        artifacts = parse_agent_response(response, client_name, session_date)

        if not artifacts:
            return {
                "success": False,
                "error": "Could not parse artifacts from agent response",
                "filename": file_name
            }

        # Upload artifacts to Drive
        print(f"Uploading artifacts to Drive...")

        uploaded_files = drive.upload_session_artifacts(
            client_name=client_name,
            session_date=session_date,
            artifacts=artifacts,
            processed_folder_id=PROCESSED_FOLDER_ID
        )

        # Log processing
        log_entry = create_log_entry(file_name, client_name, session_date, uploaded_files)
        log_processing(drive, log_entry)

        # Return success
        result = {
            "success": True,
            "client_name": client_name,
            "session_date": session_date,
            "artifacts_uploaded": len(uploaded_files),
            "artifact_names": list(uploaded_files.keys()),
            "processing_time": datetime.now().isoformat()
        }

        print(f"✓ Processing completed successfully: {result}")
        return result

    except Exception as e:
        print(f"Error processing transcript: {str(e)}")
        import traceback
        traceback.print_exc()
        return {
            "success": False,
            "error": str(e),
            "filename": file_name
        }


def parse_agent_response(response: Any, client_name: str, session_date: str) -> Dict[str, str]:
    """
    Parse agent response into individual artifact files
    """
    import re

    # Extract text content from response
    if hasattr(response, 'content'):
        full_text = response.content
    elif hasattr(response, 'text'):
        full_text = response.text
    elif isinstance(response, str):
        full_text = response
    else:
        full_text = str(response)

    # Create artifacts dictionary
    artifacts = {
        "coaching_session_analysis.md": extract_section(full_text, "COACHING SESSION ANALYSIS"),
        "session_summary.md": extract_section(full_text, "SESSION SUMMARY"),
        "action_items_tracking.md": extract_section(full_text, "ACTION ITEMS TRACKING"),
        "follow_up_email.md": extract_section(full_text, "FOLLOW-UP EMAIL"),
        "next_session_agenda.md": extract_section(full_text, "NEXT SESSION AGENDA"),
        "longitudinal_analysis.md": extract_section(full_text, "LONGITUDINAL ANALYSIS")
    }

    # Filter out empty artifacts
    artifacts = {k: v for k, v in artifacts.items() if v and len(v.strip()) > 50}

    return artifacts


def extract_section(text: str, section_name: str) -> str:
    """Extract a named section from agent response text"""
    import re

    # Try to find section with various header formats
    patterns = [
        f"#{1,6}\\s*{section_name}",  # Markdown headers
        f"\\*\\*{section_name}\\*\\*",  # Bold text
        f"{section_name}:",  # Colon separator
        f"{section_name}\\n",  # Simple line
    ]

    start_pos = -1
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            start_pos = match.end()
            break

    if start_pos == -1:
        return ""

    # Find next section or end of text
    next_section_patterns = [
        r"#{1,6}\s*[A-Z]",  # Next markdown header
        r"\*\*[A-Z]",  # Next bold section
    ]

    end_pos = len(text)
    for pattern in next_section_patterns:
        match = re.search(pattern, text[start_pos:], re.IGNORECASE)
        if match:
            end_pos = start_pos + match.start()
            break

    return text[start_pos:end_pos].strip()


def create_log_entry(filename: str, client: str, date: str, uploaded_files: Dict) -> str:
    """Create a log entry for processing"""
    timestamp = datetime.now().isoformat()
    log = f"""
[{timestamp}] Processing Complete
-----------------------------------
Transcript: {filename}
Client: {client}
Session Date: {date}
Artifacts Generated: {len(uploaded_files)}
Files: {', '.join(uploaded_files.keys())}
Status: SUCCESS

"""
    return log


def log_processing(drive: DriveAdapter, log_entry: str):
    """Append log entry to processing log file"""
    try:
        # Create log filename for current month
        log_filename = f"processing_log_{datetime.now().strftime('%Y-%m')}.txt"

        # Check if log file exists
        existing_logs = drive.list_files_in_folder(LOGS_FOLDER_ID)
        log_file = next((f for f in existing_logs if f['name'] == log_filename), None)

        if log_file:
            # Append to existing log
            existing_content = drive.read_file_content(log_file['id'])
            new_content = existing_content + log_entry
            drive.upload_file(log_filename, new_content, LOGS_FOLDER_ID)
        else:
            # Create new log file
            drive.upload_file(log_filename, log_entry, LOGS_FOLDER_ID)

    except Exception as e:
        print(f"Warning: Could not write to processing log: {e}")


@app.route('/', methods=['POST'])
def process_request():
    """
    HTTP endpoint for processing transcripts

    Request JSON:
        {
            "file_id": "Google Drive file ID",
            "file_name": "Transcript filename"
        }
    """
    try:
        request_json = request.get_json(silent=True)

        if not request_json:
            return jsonify({"error": "No JSON body provided"}), 400

        file_id = request_json.get('file_id')
        file_name = request_json.get('file_name', 'unknown.txt')

        if not file_id:
            return jsonify({"error": "file_id required"}), 400

        # Process the file
        result = process_transcript_file(file_id, file_name)

        if result['success']:
            return jsonify(result), 200
        else:
            return jsonify(result), 500

    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "service": "ownerrx-coaching-processor"}), 200


if __name__ == "__main__":
    # For local testing
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port, debug=True)
