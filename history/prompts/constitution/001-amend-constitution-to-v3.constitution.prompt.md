---
id: 001
title: Amend constitution to v3
stage: constitution
date: 2026-01-29
surface: agent
model: claude-sonnet-4-5-20250929
feature: none
branch: 001-phase-ii-todo
user: Claude Sonnet 4.5
command: /sp.constitution Amend and extend the global constitution for the "Evolution of Todo" project to introduce Phase III, while preserving Phase I and Phase II unchanged.
labels: [constitution,phase3,mcp,ai]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .specify/memory/constitution.md
tests:
  - none
---

## Prompt

```
/sp.constitution Amend and extend the global constitution for the "Evolution of Todo" project to introduce Phase III, while preserving Phase I and Phase II unchanged.

PURPOSE:
This constitution defines authoritative phase boundaries, allowed technologies, and architectural constraints. Phase isolation is mandatory.

================================
PHASE I — Console Prototype
================================
- In-memory console application
- No persistence
- No authentication
- No web technologies
- No AI or agents

================================
PHASE II — Full-Stack Web Application
================================
- Backend: Python REST API
- Frontend: Next.js (React + TypeScript)
- Database: Neon Serverless PostgreSQL
- ORM: SQLModel
- Authentication: Better Auth (signup/signin only)
- REST-based CRUD for todos
- No AI, no agents, no MCP

================================
PHASE III — AI-Powered Todo Chatbot (Current Phase)
================================
OBJECTIVE:
Enable natural-language task management via an AI chatbot using MCP (Model Context Protocol) and agent-driven execution.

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

================================
STRICTLY DISALLOWED (EVEN IN PHASE III)
================================
- Background workers
- Cron jobs
- Message queue
```

## Response snapshot

Updated the project constitution to version 3.0.0, introducing detailed specifications for Phase III while preserving Phase I and Phase II unchanged. The new constitution includes:

- Expanded Phase-Based Development principle with detailed Phase III requirements
- Updated Technology Stack Compliance for MCP/AI tools
- Enhanced Phase Isolation principle with MCP/AI constraints
- Detailed Phase III Technology Matrix with specific MCP and AI requirements
- New MCP and AI Constraints section
- Strictly Disallowed Technologies section that reinforces prohibitions on background workers, cron jobs, and message queues even in Phase III
- Updated governance information with new version 3.0.0

## Outcome

- ✅ Impact: Constitution updated to v3.0.0 with Phase III specifications while preserving Phase I and II
- 🧪 Tests: N/A (documentation update)
- 📁 Files: Updated .specify/memory/constitution.md
- 🔁 Next prompts: Ready for Phase III development following new constitution
- 🧠 Reflection: Successfully integrated user's Phase III requirements while maintaining backward compatibility

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): PASS
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Begin Phase III implementation following new constitution