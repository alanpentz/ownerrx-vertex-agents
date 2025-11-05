# OwnerRx Vertex AI Agents

**Status**: Experimental Cloud Deployment Repository

## Purpose

This repository contains Google Vertex AI cloud deployment experiments for OwnerRx AI agents. This is separate from production agents which run locally.

## Structure

Cloud deployment code copied from ownerrx-corporate for experimentation:

- `vertex_ai_agent/` - Vertex AI deployment scripts
- `cloud_function/` - Google Cloud Function deployments
- `cloud_run/` - Google Cloud Run deployments
- Deployment configurations and scripts

## Note

**This is an experimental repository.** Production agents that run locally are maintained in the [ownerrx-corporate](https://github.com/alanpentz/ownerrx-corporate) repository.

Cloud migration is on hold while local agent architecture is stabilized.

## Related Repositories

- **ownerrx-corporate**: Production local agents, business intelligence pipeline, corporate operations
- **OwnerRx-Content**: Playbooks, assessments, frameworks, agent definitions (content only)

## Development Status

Cloud deployment experiments are paused. This repository preserves cloud deployment attempts separate from production local agents.
