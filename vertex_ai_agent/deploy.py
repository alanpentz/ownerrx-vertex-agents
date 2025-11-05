#!/usr/bin/env python3
"""
Deploy OwnerRx Coaching Orchestrator to Vertex AI Agent Engine
"""

import sys
import os
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

try:
    import vertexai
    from vertexai import agent_engines
    from coaching_agent import root_agent
except ImportError as e:
    print(f"Import error: {e}")
    print("\nPlease install required packages:")
    print("pip install 'google-cloud-aiplatform[adk,agent_engines]>=1.124.0'")
    sys.exit(1)

# Configuration
PROJECT_ID = "reflected-gamma-475220-v1"
LOCATION = "us-central1"
STAGING_BUCKET = "gs://ownerrx-agent-staging"
DISPLAY_NAME = "OwnerRx Coaching Orchestrator"
DESCRIPTION = "Automated coaching session processing with comprehensive analysis and artifact generation"


def main():
    """Deploy agent to Vertex AI"""

    print("=" * 70)
    print("OwnerRx Coaching Orchestrator - Vertex AI Deployment")
    print("=" * 70)

    # Initialize Vertex AI
    print(f"\n1. Initializing Vertex AI...")
    print(f"   Project: {PROJECT_ID}")
    print(f"   Location: {LOCATION}")
    print(f"   Staging Bucket: {STAGING_BUCKET}")

    try:
        vertexai.init(
            project=PROJECT_ID,
            location=LOCATION,
            staging_bucket=STAGING_BUCKET
        )
        print("   ✓ Vertex AI initialized")
    except Exception as e:
        print(f"   ✗ Error initializing Vertex AI: {e}")
        sys.exit(1)

    # Wrap agent for deployment
    print(f"\n2. Wrapping agent for deployment...")
    try:
        app = agent_engines.AdkApp(
            agent=root_agent,
            enable_tracing=True,
        )
        print(f"   ✓ Agent wrapped successfully")
        print(f"   Agent name: {root_agent.name}")
        print(f"   Tools: {len(root_agent.tools)}")
    except Exception as e:
        print(f"   ✗ Error wrapping agent: {e}")
        sys.exit(1)

    # Deploy to Vertex AI
    print(f"\n3. Deploying to Vertex AI Agent Engine...")
    print("   This may take 5-10 minutes...")
    print("   (Building container, pushing to registry, deploying to Agent Engine)")

    try:
        # Include coaching_agent.py as an extra package so it's available when unpickling
        coaching_agent_path = Path(__file__).parent / "coaching_agent.py"

        remote_app = agent_engines.create(
            agent_engine=app,
            requirements=[
                "google-cloud-aiplatform[adk,agent_engines]>=1.124.0",
                "google-auth>=2.41.1",
                "google-api-python-client>=2.184.0",
            ],
            extra_packages=[str(coaching_agent_path)],
            display_name=DISPLAY_NAME,
            description=DESCRIPTION
        )

        print("\n   ✓ Deployment successful!")
        print(f"\n" + "=" * 70)
        print("DEPLOYMENT COMPLETE!")
        print("=" * 70)

        print(f"\n📝 Agent Details:")
        print(f"   Name: {DISPLAY_NAME}")
        print(f"   Resource Name: {remote_app.resource_name}")
        print(f"   Location: {LOCATION}")

        print(f"\n🔗 View in Console:")
        print(f"   https://console.cloud.google.com/vertex-ai/agent-builder/engines?project={PROJECT_ID}")

        print(f"\n💾 Save this resource name for Cloud Function:")
        print(f"   VERTEX_AI_AGENT_NAME={remote_app.resource_name}")

        print(f"\n✅ Next Steps:")
        print(f"   1. Test the agent with: python3 test_deployed_agent.py")
        print(f"   2. Update cloud_function/.env.yaml with agent resource name")
        print(f"   3. Deploy Cloud Function")

        # Save resource name to file
        config_file = Path(__file__).parent.parent / "config" / "vertex_ai_agent.txt"
        config_file.write_text(remote_app.resource_name)
        print(f"\n   💾 Agent resource name saved to: {config_file}")

        return 0

    except Exception as e:
        print(f"\n   ✗ Deployment failed: {e}")
        print(f"\nTroubleshooting:")
        print(f"   1. Check that staging bucket exists:")
        print(f"      gsutil ls {STAGING_BUCKET}")
        print(f"   2. Verify permissions:")
        print(f"      gcloud projects get-iam-policy {PROJECT_ID}")
        print(f"   3. Check API is enabled:")
        print(f"      gcloud services list --enabled | grep aiplatform")
        sys.exit(1)


if __name__ == "__main__":
    sys.exit(main())
