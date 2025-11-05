"""
Minimal Cloud Function to test Vertex AI agent integration
"""

import os
import functions_framework
from datetime import datetime

# Import Vertex AI
try:
    import vertexai
    from vertexai import agent_engines
except ImportError as e:
    print(f"Import error: {e}")

# Configuration
PROJECT_ID = os.getenv('GCP_PROJECT', 'reflected-gamma-475220-v1')
LOCATION = os.getenv('GCP_LOCATION', 'us-central1')
AGENT_RESOURCE_NAME = os.getenv('VERTEX_AI_AGENT_NAME')


@functions_framework.http
def process_test_http(request):
    """
    HTTP Cloud Function to test Vertex AI agent
    """
    try:
        # Parse request
        request_json = request.get_json(silent=True)

        if not request_json:
            return {"error": "No JSON data provided"}, 400

        message = request_json.get('message', 'Test message')

        print(f"Received message: {message}")

        # Initialize Vertex AI
        vertexai.init(project=PROJECT_ID, location=LOCATION)

        # Get agent
        if not AGENT_RESOURCE_NAME:
            return {"error": "VERTEX_AI_AGENT_NAME not configured"}, 500

        agent = agent_engines.get(AGENT_RESOURCE_NAME)

        print("Agent loaded successfully")

        # Call agent
        response_chunks = []
        for chunk in agent.stream_query(message=message, user_id="test-user"):
            response_chunks.append(str(chunk))

        response = "".join(response_chunks)

        print(f"Agent responded: {len(response)} characters")

        return {
            "success": True,
            "response": response,
            "timestamp": datetime.now().isoformat()
        }

    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return {"error": str(e)}, 500
