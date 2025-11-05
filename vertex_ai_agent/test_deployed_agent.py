#!/usr/bin/env python3
"""
Test the deployed Vertex AI Coaching Agent
"""

import vertexai
from pathlib import Path

# Configuration
PROJECT_ID = "reflected-gamma-475220-v1"
LOCATION = "us-central1"

# Get agent resource name from config
config_file = Path(__file__).parent.parent / "config" / "vertex_ai_agent.txt"
AGENT_RESOURCE_NAME = config_file.read_text().strip()

print("=" * 70)
print("Testing Deployed OwnerRx Coaching Agent")
print("=" * 70)

# Initialize Vertex AI
print(f"\n1. Initializing Vertex AI...")
print(f"   Project: {PROJECT_ID}")
print(f"   Location: {LOCATION}")
vertexai.init(project=PROJECT_ID, location=LOCATION)
print("   ✓ Initialized")

# Get the deployed agent
print(f"\n2. Loading deployed agent...")
print(f"   Resource: {AGENT_RESOURCE_NAME}")

try:
    from vertexai import agent_engines
    agent = agent_engines.get(AGENT_RESOURCE_NAME)
    print("   ✓ Agent loaded")
except Exception as e:
    print(f"   ✗ Error loading agent: {e}")
    import sys
    sys.exit(1)

# Test with sample data
print(f"\n3. Testing agent with sample transcript...")

test_transcript = """
Session with John Smith, owner of a $3M consulting firm.

Key discussion points:
- Struggling with delegation - still involved in every client decision
- Team of 8 people but revenue hasn't grown in 2 years
- Working 60+ hours/week and feeling burned out
- Expressed desire to scale to $5M but doesn't know how

Breakthrough moment: Realized that his inability to delegate is the bottleneck.
Committed to identifying 10 decisions he can hand off to his team this week.
"""

# Create message with instruction to process the transcript
message = f"""Please analyze this coaching session transcript for client John Smith from 2025-11-03:

{test_transcript}

Generate a comprehensive analysis including session summary, action items, follow-up email, next agenda, and longitudinal analysis."""

print(f"   Client: John Smith")
print(f"   Date: 2025-11-03")
print(f"   Transcript length: {len(test_transcript)} characters")

try:
    print(f"\n4. Calling agent...")
    print(f"   (This may take 30-60 seconds...)")

    # Stream the agent query with required message and user_id parameters
    response_chunks = []
    for chunk in agent.stream_query(message=message, user_id="test-user"):
        response_chunks.append(str(chunk))

    response = "".join(response_chunks)

    print(f"\n   ✓ Agent responded successfully!")
    print(f"\n" + "=" * 70)
    print("AGENT RESPONSE:")
    print("=" * 70)
    print(response)

    print(f"\n" + "=" * 70)
    print("✅ TEST PASSED!")
    print("=" * 70)
    print(f"\nThe agent is deployed and working correctly.")
    print(f"\nNext steps:")
    print(f"1. Deploy Cloud Function to handle Drive file uploads")
    print(f"2. Test end-to-end workflow with real transcripts")

except Exception as e:
    print(f"\n   ✗ Error calling agent: {e}")
    print(f"\nDEBUG INFO:")
    print(f"   Agent resource: {AGENT_RESOURCE_NAME}")
    print(f"   Error type: {type(e).__name__}")
    import sys
    import traceback
    traceback.print_exc()
    sys.exit(1)
