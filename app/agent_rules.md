# Agent Task Manager Rules

This file contains the project rules and policies used by the AI Agent Task Manager. It is a summarized, human-readable version of the more detailed policies supplied to the agent.

Core principles
- Plan extensively; prefer small, well-defined tasks.
- Limit context size when prompting models; create new conversations for unrelated work.
- Use multiple models for different workloads when helpful.
- Enforce project rules for architecture, quality, security and testing.

Operational policies
- All changes by the agent happen on feature branches and require human approval to merge into `main`.
- The agent may create, edit, and run tests, but must not exfiltrate secrets or call external services without explicit permission.
- Provide explainability: every automated change must include a short summary and verification steps.

Testing & CI
- All new behavior must include tests and CI runs before merge.
- Tests that rely on external services must be mocked or skipped by default.

Security & permissions
- No hardcoded secrets. Use env vars and `.env.example`.
- Agent actions that touch infrastructure or secrets require human sign-off.

Note: This is a short summary of the comprehensive ruleset. The full rules were provided separately to the agent and are kept in project memory.
