# Backend Rules — Quick Reference

- Architecture: Keep modules small, single-responsibility; use the event bus for integration.
- Separation: Modules handle business logic; connectors handle external I/O; no tight coupling.
- Events: Use explicit event types; include `correlation_id` for traceability; propagate it downstream.
- Configuration: Never hardcode secrets. All credentials via env; `.env.example` documents variables.
- Logging: Use structured JSON logs; include relevant `extra` context; no PII or secrets in logs.
- Errors: Prefer error events (`*.error`) for recoverable issues; include enough context to debug.
- Testing: Add async tests for new event flows; mock external services; keep tests deterministic.
- Performance: Keep handlers non-blocking; await I/O; use `monitor_performance` where helpful.
- HTTP Gateway: Validate inputs; basic/bearer auth via env; never pass secrets back to clients.
- Security: Input validation, least-privilege, no secret exfiltration, review external calls before enabling.
- Documentation: Update docs on behavior/config changes; include sample events and expected results.
- Branching: Feature branches only; tests must pass in CI; seek review before merge.
