# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Code Agent is an intelligent coding assistant and automation platform designed to help developers with code analysis, generation, refactoring, and project automation. The project follows a modular architecture with support for multiple programming languages.

## Project Structure

```
code-agent/
├── README.md              # Project overview and quick start
├── ARCHITECTURE.md        # Detailed system architecture and design
├── API.md                # REST API documentation and examples  
├── CONTRIBUTING.md       # Development guidelines and workflow
├── RUNBOOK.md           # Operations, deployment, and maintenance
├── CHANGELOG.md         # Version history and release notes
├── CLAUDE.md           # This file - Claude Code guidance
├── src/                # Source code (to be created)
├── tests/              # Test files (to be created)
├── docs/               # Additional documentation (to be created)
├── scripts/            # Build and utility scripts (to be created)
└── config/             # Configuration files (to be created)
```

## Development Setup

This project is currently in the planning phase. When implementing:

1. **Technology Stack**: Choose between Node.js/TypeScript or Python based on team expertise
2. **Database**: PostgreSQL for persistent storage, Redis for caching
3. **Vector Store**: ChromaDB for code embeddings and semantic search
4. **Container**: Docker with Kubernetes deployment support
5. **Testing**: Jest/Pytest with comprehensive test coverage

## Commands

Commands will be added once the technology stack is chosen:

```bash
# Installation
npm install / pip install -r requirements.txt

# Development
npm run dev / python main.py

# Testing  
npm test / pytest

# Linting
npm run lint / flake8 src/

# Build
npm run build / python -m build

# Deploy
docker build -t codeagent . && kubectl apply -f k8s/
```

## Architecture

The system follows a layered architecture:

- **API Layer**: RESTful endpoints for external integrations
- **Core Engine**: Task orchestration and processing logic
- **Language Processors**: Pluggable language-specific analyzers
- **Memory System**: Vector store for code embeddings and context
- **External Services**: LLM APIs, Git integration, CI/CD systems

Key architectural decisions:
- Microservices-ready modular design
- Plugin architecture for language extensibility  
- Stateless processing for horizontal scaling
- Event-driven architecture with webhook support

## Documentation

- **README.md** - Start here for project overview and setup
- **ARCHITECTURE.md** - Deep dive into system design and components
- **API.md** - Complete API reference with examples
- **CONTRIBUTING.md** - Development workflow and coding standards
- **RUNBOOK.md** - Production deployment and operations
- **CHANGELOG.md** - Version history and migration guides

## Development Guidelines

When implementing features:
1. Follow the architecture patterns defined in ARCHITECTURE.md
2. Add comprehensive tests (unit, integration, E2E)
3. Update API documentation for any new endpoints
4. Follow the branching strategy in CONTRIBUTING.md
5. Update CHANGELOG.md with changes
6. Ensure Docker builds and Kubernetes deployment works