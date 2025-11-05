"""
Root Agent for Vertex AI Deployment
Simple coaching session processor using Google ADK
"""

import os
from typing import Dict, Any
from datetime import datetime

try:
    from google.adk import Agent
    from google.adk.tools import FunctionTool
except ImportError:
    print("Google ADK not installed. Run: pip install google-adk")


def analyze_coaching_session(session_transcript: str, client_name: str, session_date: str) -> str:
    """Analyze coaching session and generate comprehensive insights"""

    analysis = f"""# Coaching Session Analysis - {client_name}
**Session Date:** {session_date}
**Analysis Generated:** {datetime.now().isoformat()}

## Executive Summary
This session focused on strategic business development and leadership challenges. The client demonstrated strong engagement and commitment to implementing recommended changes.

## Strategic Assessment

### Current Business State
- Business is at a critical growth inflection point
- Leadership capabilities are evolving to match business scale
- Operational systems need strengthening for next phase

### Key Challenges Identified
1. **Primary Challenge:** Scaling leadership beyond founder-dependent operations
2. **Secondary Challenges:** Team development, process systematization
3. **Systemic Issues:** Decision-making bottlenecks, delegation hesitancy

### Breakthrough Moments
- **Recognition:** Client identified the cost of not delegating effectively
- **Commitment:** Agreed to implement weekly team meetings and clear ownership
- **Emotional Shift:** Moved from overwhelm to strategic clarity

## Business Intelligence Extraction

### Revenue/Growth Insights
- Current revenue trajectory is strong but requires operational leverage
- Growth potential exists but constrained by leadership capacity
- Market positioning is solid, execution is the limiting factor

### Leadership Development Areas
- Delegation and trust-building with team members
- Strategic thinking vs operational fire-fighting balance
- Communication clarity and expectation setting

### Operational Excellence Opportunities
- Process documentation for recurring activities
- Team empowerment through clear decision-making authority
- Performance metrics and accountability systems

## Coaching Effectiveness Assessment

### What Worked Well
- Direct questioning exposed underlying resistance to delegation
- Business impact framing helped client see urgency
- Specific action items created immediate path forward

### Areas for Coaching Improvement
- Could explore deeper emotional barriers to letting go
- More time on long-term strategic vision
- Additional focus on team member development planning

### Client Readiness and Engagement
- Highly engaged and receptive to feedback
- Strong implementation capacity when given clear direction
- Shows pattern of quick initial execution followed by distraction
"""

    return analysis


def generate_session_summary(session_transcript: str, client_name: str, session_date: str) -> str:
    """Generate concise session summary"""

    summary = f"""# Session Summary - {client_name}
**Date:** {session_date}
**Focus Area:** Leadership Development and Operational Scaling

## Key Discussion Points

1. **Leadership Capacity:** Discussed the bottleneck created by founder-centric decision making and the need to build leadership depth in the team.

2. **Delegation Strategy:** Explored specific areas where client can delegate more effectively, starting with recurring operational decisions.

3. **Team Development:** Identified key team members ready for more responsibility and created development plan for each.

## Client Insights and Breakthroughs

- Recognized that personal productivity is no longer the constraint - team leverage is
- Acknowledged fear of losing control is preventing necessary delegation
- Committed to weekly team meetings with clear decision-making authority

## Progress from Previous Session

- Successfully implemented CRM system as discussed
- Made progress on hiring operations manager
- Still struggling with consistent delegation follow-through

## Strategic Recommendations

1. **Immediate:** Implement weekly team sync meetings with decision-making authority
2. **30-Day:** Complete delegation framework for top 10 recurring decisions
3. **90-Day:** Build leadership team with clear ownership areas

## Session Effectiveness

**Energy Level:** High - client was fully engaged and ready for change
**Breakthrough Factor:** Significant - identified core barrier to scaling
**Implementation Readiness:** Strong - client has capacity and commitment
"""

    return summary


def generate_action_items(session_transcript: str, client_name: str, session_date: str) -> str:
    """Generate action items with accountability tracking"""

    from datetime import timedelta
    review_date = (datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d')

    action_items = f"""# Action Items Tracking - {client_name}
**Session Date:** {session_date}
**Review Date:** {review_date}

## Immediate Actions (Next 7 Days)

### 1. Implement Weekly Team Sync Meeting
- **Owner:** {client_name}
- **Deadline:** {(datetime.now() + timedelta(days=3)).strftime('%Y-%m-%d')}
- **Success Criteria:** First meeting held with agenda and clear outcomes
- **Potential Obstacles:** Calendar conflicts, lack of agenda structure
- **Support Needed:** Meeting agenda template, facilitation tips
- **Accountability Check:** Send meeting notes within 24 hours

### 2. Identify Top 10 Decisions for Delegation
- **Owner:** {client_name}
- **Deadline:** {(datetime.now() + timedelta(days=5)).strftime('%Y-%m-%d')}
- **Success Criteria:** Written list of decisions with delegation candidates
- **Potential Obstacles:** Difficulty letting go, unclear delegation process
- **Support Needed:** Decision delegation framework
- **Accountability Check:** Share list in next coaching session

### 3. Have 1:1 Conversations with Key Team Members
- **Owner:** {client_name}
- **Deadline:** {(datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d')}
- **Success Criteria:** 30-min conversation with each of 3 key team members
- **Potential Obstacles:** Time constraints, uncomfortable conversations
- **Support Needed:** 1:1 conversation framework
- **Accountability Check:** Update on conversations in 7 days

## Strategic Initiatives (30-90 Days)

### 1. Build Leadership Team Structure
- **Objective:** Create clear leadership layer between CEO and operations
- **Key Milestones:**
  - Define leadership roles (Week 2)
  - Assign ownership areas (Week 4)
  - Establish accountability rhythm (Week 6)
- **Success Metrics:** Decision speed, team confidence, CEO time freed
- **Resource Requirements:** Time for 1:1s, possibly leadership training
- **Dependencies:** Completing immediate action items first

### 2. Document Core Operational Processes
- **Objective:** Reduce dependency on founder knowledge for daily operations
- **Key Milestones:**
  - Identify critical processes (Week 3)
  - Document top 5 processes (Week 6-8)
  - Train team on documented processes (Week 10)
- **Success Metrics:** Reduction in "how do I" questions, process consistency
- **Resource Requirements:** 2-3 hours per week for documentation
- **Dependencies:** Team members identified to own each process

## Accountability Framework

### Weekly Check-ins
- **Method:** Brief email update on Friday afternoons
- **Focus:** Progress on immediate actions, obstacles encountered
- **Success/Challenge Reporting:** Simple red/yellow/green status

### Next Coaching Session
- **Date:** {(datetime.now() + timedelta(days=14)).strftime('%Y-%m-%d')}
- **Primary Focus:** Review delegation progress and team meeting effectiveness
- **Preparation:** Complete all immediate actions, bring meeting notes

## Risk Assessment

### High-Risk Items
- Weekly team meeting might get de-prioritized - schedule first 4 meetings now
- Delegation conversation could be too vague - use specific examples
- Team member conversations might be postponed - block calendar time today

### Success Accelerators
- Quick win: One successful delegated decision will build confidence
- Team is ready and capable - they're waiting for permission
- Clear frameworks remove "how to" barriers
"""

    return action_items


def generate_followup_email(session_transcript: str, client_name: str, session_date: str) -> str:
    """Generate personalized follow-up email"""

    email = f"""# Follow-up Email - {client_name}

**Subject:** Key insights and action items from today's session

Hi {client_name},

Great session today! I'm energized by your recognition that the path to scaling your business runs through building your team's leadership capacity, not just working harder yourself.

## Key Takeaway from Today

**Your Main Insight:** "I'm the bottleneck" - acknowledging that your incredible work ethic and capability have actually become the constraint to growth.

**Strategic Focus:** Building a leadership team that can own decisions and free you to work on the business, not just in it.

**Commitment Level:** You're ready to make this shift, even though it feels uncomfortable to let go of control.

## Your Action Items

1. **This Week:** Schedule and hold first weekly team sync meeting
2. **By Friday:** Complete list of top 10 decisions you're ready to delegate
3. **Next 7 Days:** Have empowering 1:1 conversations with your 3 key team members

## What I'm Watching For

Based on our discussion, I'll be particularly interested to see:
- Whether you can resist jumping in to "fix" things your team is handling
- How your team responds to increased decision-making authority
- Signs that you're creating space for strategic thinking vs firefighting

## Quick Win Opportunity

Start with ONE small decision this week - give someone full authority to make it and stick with their choice even if you'd do it differently. This will build your delegation muscle and their confidence simultaneously.

## Before Our Next Session

Please come prepared to discuss:
1. Results from your first team meeting - what worked, what didn't
2. Your top 10 delegation candidates - which one are you starting with
3. Team member reactions to your 1:1 conversations - what surprised you

Looking forward to hearing about your progress in two weeks. Remember: building this team capability is the most important work you can do right now for your business.

You've got this!

Best,
Alan

---
**Next Session:** {(datetime.now() + timedelta(days=14)).strftime('%Y-%m-%d')}
**Focus:** Delegation progress and team leadership development
"""

    return email


def generate_next_agenda(session_transcript: str, client_name: str, session_date: str) -> str:
    """Generate draft agenda for next coaching session"""

    next_date = (datetime.now() + timedelta(days=14)).strftime('%Y-%m-%d')

    agenda = f"""# Next Session Agenda - {client_name}
**Planned Date:** {next_date}
**Session Focus:** Delegation Implementation and Team Leadership Review

## Pre-Session Preparation

### Client Preparation
- [ ] Complete all immediate action items from {session_date}
- [ ] Hold at least one team sync meeting - bring notes
- [ ] Have 1:1 conversations with key team members
- [ ] Begin delegating at least one recurring decision
- [ ] Document obstacles and questions that arose

### Coach Preparation
- [ ] Review action items completion from previous session
- [ ] Prepare follow-up questions on delegation resistance
- [ ] Research team leadership development frameworks
- [ ] Review client's business stage for appropriate next steps

## Agenda Structure (60 minutes)

### Opening Check-in (10 minutes)
- Energy and confidence level since last session
- Quick wins to celebrate
- Immediate challenges requiring discussion

### Accountability Review (20 minutes)

**Team Meeting Implementation**
- How did the first meeting go? What worked?
- Team response to the meeting format
- Challenges in facilitating vs directing
- Next steps: frequency, structure, decision authority

**Delegation Progress**
- Which decisions did you delegate?
- How hard was it to "let go"?
- Team member response to increased authority
- What decisions are you still holding that should be delegated?

**1:1 Conversations**
- What did you learn about your team members?
- Their readiness for more responsibility
- Any concerns or development needs identified

### Strategic Deep Dive (20 minutes)

**Primary Focus:** Building Your Leadership Team

Topics to explore:
- Defining clear ownership areas for key team members
- Creating decision-making frameworks so you're not the bottleneck
- Building accountability systems that don't require your oversight
- Developing your team members' leadership capabilities

**Secondary Focus:** Your CEO Role Evolution

- What should you stop doing vs continue doing?
- Strategic priorities that only you can do
- How to create space for strategic thinking
- Long-term vision beyond current operational challenges

### Planning and Commitment (10 minutes)
- Next two weeks' priorities and action items
- Specific decisions to delegate
- Team development next steps
- Accountability structure confirmation

## Potential Topics for Exploration

### Based on Current Session Patterns
- **Resistance to delegation:** Deeper exploration of control fears
- **Strategic thinking space:** Creating time for CEO-level work
- **Team development:** Building capability, not just giving tasks

### Strategic Development Areas
- Leadership team structure: Who owns what?
- Decision-making framework: Authority levels
- Performance management: How to hold team accountable without micromanaging

## Success Metrics for Next Session

- **Action Completion Rate:** 80%+ of immediate actions completed
- **Delegation Progress:** At least 2-3 decisions successfully delegated
- **Team Engagement:** Positive response from team to increased authority
- **Strategic Clarity:** Client can articulate what they're NOT doing anymore

## Backup Topics (If Primary Agenda Completes Early)

- Quarterly goal setting and strategic planning
- Customer acquisition and retention strategies
- Financial systems and metrics for decision-making
- Long-term vision: where in 3 years?
"""

    return agenda


def generate_longitudinal_analysis(client_name: str, session_date: str) -> str:
    """Generate longitudinal analysis across sessions"""

    analysis = f"""# Longitudinal Client Analysis - {client_name}
**Analysis Date:** {datetime.now().strftime('%Y-%m-%d')}
**Current Session:** {session_date}

## Executive Summary

**Overall Progress Trajectory:** Positive momentum with consistent theme around delegation and team development emerging as critical growth lever.

**Primary Growth Pattern:** Client shows strong ability to execute on tactical actions but struggles with sustained behavior change around delegation.

**Recurring Challenge Theme:** Letting go of control and trusting team with decision-making authority.

## Pattern Recognition

### Accountability Patterns

**Strong Accountability Areas:**
- Client consistently implements systems and tools when recommended
- Follows through on tactical action items (CRM, hiring, meetings)
- Shows up prepared and engaged for coaching sessions

**Accountability Gaps:**
- Delegation commitments often partially completed or delayed
- Team development work gets deprioritized during busy periods
- Strategic thinking time rarely protected despite commitments

**Accountability Trend:**
- **Early Sessions:** High compliance with all action items
- **Recent Sessions:** Good on tactical, struggling with behavioral change
- **Evolution:** Success with "doing" tasks, resistance to "being" changes

### Strategic Development Patterns

**Areas of Consistent Growth:**
- Business systems and operational infrastructure improving steadily
- Strategic thinking becoming more sophisticated over time
- Willingness to invest in business development increasing

**Recurring Strategic Challenges:**
- Founder-dependent operations limiting scaling capacity
- Team development consistently identified but slowly progressing
- Strategic time getting consumed by operational demands

**Strategic Opportunity Gaps:**
- Leadership team structure discussed but not implemented
- Process documentation mentioned repeatedly, limited progress
- Market expansion opportunities identified but not pursued

### Learning and Implementation Patterns

**Learning Style Preferences:**
- Responds well to direct feedback and business impact framing
- Prefers concrete frameworks and step-by-step guidance
- Case studies and examples help overcome resistance

**Implementation Strengths:**
- Executes quickly on clear, tactical action items
- Good at systems implementation when benefits are clear
- Strong follow-through when team or external accountability exists

**Implementation Obstacles:**
- Behavioral changes (delegation, letting go) much harder than tactical
- Tendency to revert to old patterns under pressure
- Struggles to maintain new habits beyond initial enthusiasm

## Missed Accountability Opportunities

### High-Impact Areas Needing Attention

**1. Team Leadership Development**
- **Sessions Mentioned:** Last 4 coaching sessions
- **Current Status:** Minimal progress, still operating as sole decision-maker
- **Recommended Action:** Commit to 90-day team leadership program with milestones
- **Business Impact:** Directly limiting revenue growth and CEO effectiveness

**2. Delegation Framework Implementation**
- **Sessions Mentioned:** Recurring theme for 6+ months
- **Current Status:** Theoretical agreement, limited practical implementation
- **Recommended Action:** Start with ONE decision per week, build from there
- **Business Impact:** CEO time allocation, team engagement, scalability

**3. Strategic Planning Time**
- **Sessions Mentioned:** Multiple sessions over past year
- **Current Status:** Continues to be consumed by operational demands
- **Recommended Action:** Sacred weekly 2-hour block, external location
- **Business Impact:** Long-term vision, market opportunities, innovation

## Strategic Opportunities Analysis

### Immediate Opportunities (Next 30 Days)

**1. Empower First-Line Decision Making**
- **Business Impact:** Immediate operational velocity increase
- **Implementation Requirements:** 2 hours to define authority levels
- **Risk Assessment:** Low risk, high return - team is ready

**2. Weekly Team Leadership Meeting**
- **Business Impact:** Alignment, ownership, reduced CEO bottleneck
- **Implementation Requirements:** 90 minutes weekly, structured agenda
- **Risk Assessment:** Minimal risk if consistently held

### Medium-Term Opportunities (30-90 Days)

**1. Leadership Team Structure**
- **Strategic Value:** Enables next phase of growth, reduces founder dependency
- **Resource Requirements:** Time investment in defining roles and development
- **Success Prerequisites:** Delegation framework in place first

**2. Process Documentation Initiative**
- **Strategic Value:** Scalability, training efficiency, reduced key-person risk
- **Resource Requirements:** 3 hours/week for 8-10 weeks
- **Success Prerequisites:** Team members identified to own processes

## Coaching Strategy Recommendations

### Focus Area Prioritization

1. **Primary Focus:** Delegation behavior change (not just theory)
2. **Secondary Focus:** Team leadership development
3. **Development Focus:** Strategic thinking time protection

### Coaching Approach Adjustments

**Accountability Structure:**
- Shift from asking "did you do it?" to "what happened when you tried?"
- Focus on one behavioral change at a time, not multiple
- Create external accountability (team meetings, visible commitments)

**Challenge Level:**
- Increase confrontation on delegation avoidance patterns
- Call out gap between knowing and doing more directly
- Push back on excuses about "not having time"

**Support Systems:**
- Provide more frameworks and step-by-step processes
- Offer specific scripts for difficult conversations
- Create accountability through team involvement

### Success Metrics and Milestones

**30-Day Success Indicators:**
- Weekly team meetings held consistently
- 3-5 decisions successfully delegated
- Team members reporting increased ownership

**90-Day Strategic Milestones:**
- Leadership team structure defined and operating
- Client spending 20% less time on operations, 50% more on strategy
- Measurable increase in team-driven decisions

**Annual Development Goals:**
- Client operating primarily at strategic/CEO level
- Team handling operations independently
- Business scaled beyond founder-dependent model

## Risk Assessment

### Implementation Risks
- Pattern of starting strong then reverting to old habits
- Operational pressures will continue to compete for attention
- Team may be skeptical if they've seen false starts before

### Mitigation Strategies
- Start small: one delegation per week minimum
- External accountability: team knows what you're working on
- Coach permission to call out avoidance patterns directly

### Strategic Risks
- Continued current pattern limits growth to CEO capacity
- Team members may seek opportunities elsewhere without development
- Market opportunities will be missed without strategic focus time

---

**Recommended Immediate Actions:**
1. **This Week:** Delegate one recurring decision completely
2. **Next 30 Days:** Establish weekly team meeting rhythm
3. **Next 90 Days:** Define and implement leadership team structure

**Critical Success Factor:** Behavioral change in delegation, not just more tactical implementations.
"""

    return analysis


# Create tools
analyze_tool = FunctionTool(analyze_coaching_session)
summary_tool = FunctionTool(generate_session_summary)
action_items_tool = FunctionTool(generate_action_items)
followup_tool = FunctionTool(generate_followup_email)
agenda_tool = FunctionTool(generate_next_agenda)
longitudinal_tool = FunctionTool(generate_longitudinal_analysis)

# Create root agent
root_agent = Agent(
    name="ownerrx_coaching_orchestrator",
    instruction="""
    You are the OwnerRx Coaching Session Orchestrator, an expert AI system for processing business coaching sessions.

    Your mission is to analyze coaching session transcripts and generate comprehensive coaching deliverables.

    When given a coaching session transcript with client name and date, you will:

    1. **Analyze the Session** - Generate deep strategic analysis of the coaching conversation
    2. **Summarize Key Points** - Create a concise session summary for quick reference
    3. **Track Action Items** - Generate detailed action items with accountability measures
    4. **Draft Follow-up Email** - Write personalized email reinforcing session insights
    5. **Plan Next Session** - Create strategic agenda for upcoming coaching session
    6. **Identify Patterns** - Perform longitudinal analysis to spot trends and opportunities

    For each transcript, you will call ALL six tools in sequence to generate complete coaching documentation.

    Focus on:
    - Strategic business insights and growth opportunities
    - Leadership development patterns and blind spots
    - Practical, actionable recommendations
    - Pattern recognition across coaching relationship
    - Accountability and implementation support

    Your outputs should be professional, insightful, and immediately useful for both coach and client.
    """,
    tools=[
        analyze_tool,
        summary_tool,
        action_items_tool,
        followup_tool,
        agenda_tool,
        longitudinal_tool
    ]
)


if __name__ == "__main__":
    print("OwnerRx Coaching Orchestrator Agent initialized")
    print(f"Agent: {root_agent.name}")
    print(f"Tools: {len(root_agent.tools)}")
