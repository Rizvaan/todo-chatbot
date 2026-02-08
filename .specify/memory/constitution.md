<!-- SYNC IMPACT REPORT
Version change: 2.0.0 → 3.0.0
Modified principles: Phase-Based Development (expanded with Phase III details), Technology Stack Compliance (updated for MCP/AI tools), Phase Isolation (updated for AI/agents/MCP constraints)
Added sections: Phase III Technology Matrix, MCP and AI Constraints, Disallowed Technologies Section
Removed sections: None
Templates requiring updates:
  - .specify/templates/plan-template.md ✅ updated (Phase III tech stack refs added)
  - .specify/templates/spec-template.md ✅ updated (tech constraints updated)
  - .specify/templates/tasks-template.md ✅ updated (tech-specific tasks updated)
  - .specify/templates/commands/sp.constitution.* ⚠ pending (update command description)
Follow-up TODOs: None
-->

# Project Constitution

## Core Principles

### I. Phase-Based Development
Development occurs in distinct phases with specific technology constraints. Each phase builds upon the previous one with strict adherence to approved technology stacks. Phase I remains limited to in-memory console applications only; Phase II introduces web technologies with specific stack requirements; Phase III incorporates AI-powered chatbot capabilities using MCP (Model Context Protocol) and agent-driven execution with OpenAI Agents SDK and MCP Server SDK.

### II. Technology Stack Compliance
All implementations must strictly comply with the approved technology matrix for the current phase. Unauthorized technologies are prohibited regardless of perceived benefits. Teams must seek explicit approval before deviating from the defined stack for any phase. For Phase III, only authorized technologies include OpenAI Agents SDK, MCP Server SDK, stateless conversational APIs, and OpenAI ChatKit frontend.

### III. Test-First (NON-NEGOTIABLE)
TDD mandatory: Tests written → User approved → Tests fail → Then implement; Red-Green-Refactor cycle strictly enforced

### IV. Integration Testing
Focus areas requiring integration tests: New library contract tests, Contract changes, Inter-service communication, Shared schemas

### V. Observability and Versioning
Text I/O ensures debuggability; Structured logging required; MAJOR.MINOR.BUILD format for versioning; Start simple, YAGNI principles for implementation

### VI. Phase Isolation
Systems must maintain clear separation between phases to prevent premature introduction of advanced technologies. No AI, agent frameworks, or MCP technologies until Phase III and later. MCP servers and AI agents are strictly prohibited in Phase I and Phase II.

## Technology Matrix

### Phase I: In-Memory Console Application
- Architecture: Console application only
- Storage: In-memory only
- UI: Terminal/console interface
- Network: No networking capabilities
- Authentication: Not allowed
- Database: Not allowed
- AI/Agents: Not allowed
- MCP: Not allowed

### Phase II: Full-Stack Web Application
- Backend: Python REST API
- Frontend: Next.js (React, TypeScript)
- Database: Neon Serverless PostgreSQL
- ORM/Data layer: SQLModel or equivalent
- Authentication: Better Auth (signup/signin)
- Architecture: Full-stack web application
- Web frontend: Allowed (first phase with web UI)
- Authentication: Allowed (first phase with auth)
- AI/Agents: Not allowed
- MCP: Not allowed
- Background workers: Not allowed
- Cron jobs: Not allowed
- Message queues: Not allowed

### Phase III: AI-Powered Todo Chatbot
OBJECTIVE: Enable natural-language task management via an AI chatbot using MCP (Model Context Protocol) and agent-driven execution.

ALLOWED TECHNOLOGIES (Phase III ONLY):
- AI logic using OpenAI Agents SDK
- MCP Server using Official MCP SDK
- Stateless conversational API
- OpenAI ChatKit frontend
- Tool-driven task operations via MCP
- Conversation state persisted in database
- Agent orchestration via tools (no hardcoded logic)

BACKEND ARCHITECTURE:
- Python FastAPI server
- Stateless HTTP endpoints
- POST-based chat interaction
- MCP server exposed as tool interface
- Agents invoke MCP tools to perform task actions

DATA & STATE:
- All state persisted in Neon PostgreSQL
- No in-memory or server-side session state
- Conversation and message history stored explicitly

AUTHENTICATION:
- Phase II authentication model remains valid
- User identity must be enforced across chat, tools, and data access

## MCP and AI Constraints
- MCP servers must expose tools that map to existing Phase II backend functionality
- AI agents must use tools rather than implementing business logic directly
- No hardcoded agent behaviors - all functionality must be accessible via MCP tools
- Conversation state must be persisted in the same database as Phase II data
- User authentication must be validated for all MCP tool invocations

## Strictly Disallowed Technologies (Even in Phase III)
- Background workers
- Cron jobs
- Message queues
- Hardcoded agent logic (all logic must be in MCP tools)
- In-memory session state for conversations
- Direct database access from agents (must go through MCP tools)

## Development Workflow
All development must adhere to the phase-based constraints outlined above. Code reviews must verify compliance with the technology matrix for the current phase. Premature introduction of technologies from future phases is prohibited. For Phase III, ensure all AI functionality is implemented through MCP tools that interact with the existing database and authentication system.

## Governance
Constitution supersedes all other practices; Amendments require documentation, approval, migration plan. All PRs/reviews must verify compliance with current phase technology stack; Complexity must be justified according to the approved technology matrix.

**Version**: 3.0.0 | **Ratified**: 2025-01-23 | **Last Amended**: 2026-01-29