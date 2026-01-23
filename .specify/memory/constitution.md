<!-- SYNC IMPACT REPORT
Version change: 1.0.0 → 2.0.0
Modified principles: None (new principles created)
Added sections: Technology Matrix for Phases I, II, III
Removed sections: None
Templates requiring updates:
  - .specify/templates/plan-template.md ⚠ pending (needs Phase II tech stack refs)
  - .specify/templates/spec-template.md ⚠ pending (may need tech constraints)
  - .specify/templates/tasks-template.md ⚠ pending (may need tech-specific tasks)
  - .specify/templates/commands/sp.constitution.* ⚠ pending (update command description)
Follow-up TODOs: None
-->

# Project Constitution

## Core Principles

### I. Phase-Based Development
Development occurs in distinct phases with specific technology constraints. Each phase builds upon the previous one with strict adherence to approved technology stacks. Phase I remains limited to in-memory console applications only; Phase II introduces web technologies with specific stack requirements; Phase III and beyond incorporate advanced cloud infrastructure and AI capabilities.

### II. Technology Stack Compliance
All implementations must strictly comply with the approved technology matrix for the current phase. Unauthorized technologies are prohibited regardless of perceived benefits. Teams must seek explicit approval before deviating from the defined stack for any phase.

### III. Test-First (NON-NEGOTIABLE)
TDD mandatory: Tests written → User approved → Tests fail → Then implement; Red-Green-Refactor cycle strictly enforced

### IV. Integration Testing
Focus areas requiring integration tests: New library contract tests, Contract changes, Inter-service communication, Shared schemas

### V. Observability and Versioning
Text I/O ensures debuggability; Structured logging required; MAJOR.MINOR.BUILD format for versioning; Start simple, YAGNI principles for implementation

### VI. Phase Isolation


Systems must maintain clear separation between phases to prevent premature introduction of advanced technologies. No AI or agent frameworks until Phase III and later.

## Technology Matrix

### Phase I: In-Memory Console Application
- Architecture: Console application only
- Storage: In-memory only
- UI: Terminal/console interface
- Network: No networking capabilities
- Authentication: Not allowed
- Database: Not allowed

### Phase II: Full-Stack Web Application
- Backend: Python REST API
- Database: Neon Serverless PostgreSQL
- ORM/Data layer: SQLModel or equivalent
- Frontend: Next.js (React, TypeScript)
- Authentication: Better Auth (signup/signin)
- Architecture: Full-stack web application
- Web frontend: Allowed (first phase with web UI)
- Authentication: Allowed (first phase with auth)

### Phase III and Later: Advanced Cloud Infrastructure
- Infrastructure: Advanced cloud infrastructure
- AI/Agents: AI and agent frameworks
- Orchestration: Advanced orchestration systems
- AI/Agent frameworks: Only allowed starting Phase III

## Development Workflow
All development must adhere to the phase-based constraints outlined above. Code reviews must verify compliance with the technology matrix for the current phase. Premature introduction of technologies from future phases is prohibited.

## Governance
Constitution supersedes all other practices; Amendments require documentation, approval, migration plan. All PRs/reviews must verify compliance with current phase technology stack; Complexity must be justified according to the approved technology matrix.

**Version**: 2.0.0 | **Ratified**: 2025-01-23 | **Last Amended**: 2026-01-23
