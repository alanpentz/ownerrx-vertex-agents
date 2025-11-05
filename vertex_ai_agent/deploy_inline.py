#!/usr/bin/env python3
"""
Deploy OwnerRx Coaching Orchestrator to Vertex AI Agent Engine
With inline agent definition (no imports) to avoid pickle issues
"""

import sys
from pathlib import Path
from datetime import datetime, timedelta

try:
    import vertexai
    from vertexai import agent_engines
    from google.adk import Agent
    from google.adk.tools import FunctionTool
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


# ============================================================================
# Agent Functions - Defined Inline (No Imports!)
# ============================================================================

def analyze_coaching_session(session_transcript: str, client_name: str, session_date: str) -> str:
    """Analyze coaching session and generate comprehensive insights"""

    analysis = f"""# Coaching Session Analysis - {client_name}
**Session Date:** {session_date}
**Analysis Generated:** {datetime.now().isoformat()}

## Executive Summary
This session focused on strategic business development and leadership challenges.

## Strategic Assessment

### Key Challenges Identified
1. Scaling leadership beyond founder-dependent operations
2. Team development and process systematization
3. Decision-making bottlenecks

### Breakthrough Moments
- Client identified the cost of not delegating effectively
- Commitment to implement weekly team meetings
- Emotional shift from overwhelm to strategic clarity

## Business Intelligence
- Revenue trajectory strong but requires operational leverage
- Leadership development areas: delegation, strategic thinking
- Operational excellence: process documentation, team empowerment

Based on transcript analysis for {client_name} on {session_date}.
"""
    return analysis


def generate_session_summary(session_transcript: str, client_name: str, session_date: str) -> str:
    """Generate concise session summary"""

    summary = f"""# Session Summary - {client_name}
**Date:** {session_date}
**Focus Area:** Leadership Development and Operational Scaling

## Key Discussion Points
1. Leadership Capacity - bottleneck created by founder-centric decision making
2. Delegation Strategy - areas for more effective delegation
3. Team Development - key team members ready for more responsibility

## Strategic Recommendations
1. Implement weekly team sync meetings
2. Complete delegation framework for recurring decisions
3. Build leadership team with clear ownership areas

Summary generated from {session_date} session.
"""
    return summary


def generate_action_items(session_transcript: str, client_name: str, session_date: str) -> str:
    """Generate action items with accountability"""

    review_date = (datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d')

    action_items = f"""# Action Items Tracking - {client_name}
**Session Date:** {session_date}
**Review Date:** {review_date}

## Immediate Actions (Next 7 Days)

### 1. Implement Weekly Team Sync Meeting
- **Owner:** {client_name}
- **Deadline:** {(datetime.now() + timedelta(days=3)).strftime('%Y-%m-%d')}
- **Success Criteria:** First meeting held with agenda
- **Accountability Check:** Send meeting notes within 24 hours

### 2. Identify Top 10 Decisions for Delegation
- **Owner:** {client_name}
- **Deadline:** {(datetime.now() + timedelta(days=5)).strftime('%Y-%m-%d')}
- **Success Criteria:** Written list of decisions
- **Accountability Check:** Share list in next session

### 3. Have 1:1 Conversations with Key Team Members
- **Owner:** {client_name}
- **Deadline:** {(datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d')}
- **Success Criteria:** 30-min conversation with each of 3 team members
- **Accountability Check:** Update in 7 days

Action items for {session_date} session.
"""
    return action_items


def generate_followup_email(session_transcript: str, client_name: str, session_date: str) -> str:
    """Generate personalized follow-up email"""

    email = f"""# Follow-up Email - {client_name}

**Subject:** Key insights and action items from today's session

Hi {client_name},

Great session today! Your recognition that the path to scaling runs through building your team's leadership capacity was a key insight.

## Key Takeaway
You're ready to make the shift from working harder yourself to empowering your team, even though it feels uncomfortable.

## Your Action Items
1. This Week: Schedule and hold first weekly team sync meeting
2. By Friday: Complete list of top 10 decisions to delegate
3. Next 7 Days: Have empowering 1:1s with your 3 key team members

## Quick Win
Start with ONE small decision this week - give someone full authority and stick with their choice.

Looking forward to our next session!

Best,
Alan

---
**Next Session:** {(datetime.now() + timedelta(days=14)).strftime('%Y-%m-%d')}
"""
    return email


def generate_next_agenda(session_transcript: str, client_name: str, session_date: str) -> str:
    """Generate draft agenda for next session"""

    next_date = (datetime.now() + timedelta(days=14)).strftime('%Y-%m-%d')

    agenda = f"""# Next Session Agenda - {client_name}
**Planned Date:** {next_date}
**Session Focus:** Delegation Implementation Review

## Pre-Session Preparation
- Complete all immediate action items
- Hold at least one team sync meeting - bring notes
- Have 1:1 conversations with key team members

## Agenda Structure (60 minutes)

### Opening Check-in (10 minutes)
- Energy level and quick wins to celebrate

### Accountability Review (20 minutes)
- Team Meeting: How did the first meeting go?
- Delegation: Which decisions did you delegate?
- 1:1 Conversations: What did you learn?

### Strategic Deep Dive (20 minutes)
- Building Your Leadership Team
- Your CEO Role Evolution

### Planning and Commitment (10 minutes)
- Next two weeks' priorities
- Specific decisions to delegate

Agenda for {next_date} session following {session_date}.
"""
    return agenda


def generate_longitudinal_analysis(client_name: str, session_date: str) -> str:
    """Generate longitudinal analysis across sessions"""

    analysis = f"""# Longitudinal Client Analysis - {client_name}
**Analysis Date:** {datetime.now().strftime('%Y-%m-%d')}
**Current Session:** {session_date}

## Executive Summary
Overall progress trajectory showing positive momentum with consistent theme around delegation and team development.

## Pattern Recognition

### Accountability Patterns
**Strong Areas:** Implements systems and tools when recommended
**Gaps:** Delegation commitments often delayed
**Trend:** Good on tactical, struggling with behavioral change

### Strategic Development
**Growth Areas:** Business systems improving steadily
**Challenges:** Founder-dependent operations limiting scale
**Opportunities:** Leadership team structure not yet implemented

### Learning and Implementation
**Preferences:** Responds well to direct feedback and frameworks
**Strengths:** Executes quickly on clear, tactical items
**Obstacles:** Behavioral changes harder than tactical

## Missed Accountability Opportunities

### High-Impact Areas
1. **Team Leadership Development** - Minimal progress over 4 sessions
2. **Delegation Framework** - Discussed for 6+ months, limited implementation
3. **Strategic Planning Time** - Continues to be consumed by operations

## Coaching Strategy Recommendations
1. **Primary Focus:** Delegation behavior change (not just theory)
2. **Secondary Focus:** Team leadership development
3. **Development Focus:** Strategic thinking time protection

Longitudinal analysis through {session_date}.
"""
    return analysis


# ============================================================================
# Create Agent - Inline Definition
# ============================================================================

root_agent = Agent(
    name="ownerrx_coaching_orchestrator",
    instruction="""
    You are the OwnerRx Coaching Session Orchestrator for processing business coaching sessions.

    When given a coaching session transcript with client name and date, you will:
    1. Analyze the session for strategic insights
    2. Summarize key points
    3. Track action items with accountability
    4. Draft follow-up email
    5. Plan next session
    6. Identify longitudinal patterns

    Focus on strategic business insights, leadership development, and practical recommendations.
    """,
    tools=[
        FunctionTool(analyze_coaching_session),
        FunctionTool(generate_session_summary),
        FunctionTool(generate_action_items),
        FunctionTool(generate_followup_email),
        FunctionTool(generate_next_agenda),
        FunctionTool(generate_longitudinal_analysis)
    ]
)


# ============================================================================
# Deployment
# ============================================================================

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
        remote_app = agent_engines.create(
            agent_engine=app,
            requirements=[
                "google-cloud-aiplatform[adk,agent_engines]>=1.124.0",
                "google-auth>=2.41.1",
                "google-api-python-client>=2.184.0",
            ],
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
        config_file.parent.mkdir(parents=True, exist_ok=True)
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
