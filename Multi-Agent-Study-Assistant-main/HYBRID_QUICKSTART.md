# Multi-Agent Study Assistant - Hybrid Mode Quick Start Guide

## Overview

This guide explains how to run the Multi-Agent Study Assistant in **Hybrid Mode**, which combines:
- **Streamlit** - User interface
- **n8n** - Workflow automation engine for AI agents
- **ChromaDB** - Vector database for RAG (Retrieval-Augmented Generation)

## Architecture

```
+------------------+     +------------------+     +------------------+
|    Streamlit     |     |       n8n        |     |   LLM APIs       |
|    (Port 8501)   | <-> |   (Port 5678)    | <-> |  (OpenAI/Groq)   |
+------------------+     +------------------+     +------------------+
                               |
                               v
                         +------------------+
                         |    ChromaDB      |
                         |   (Port 8000)    |
                         +------------------+
```

## Prerequisites

- **Docker Desktop** (Windows/Mac) or Docker + Docker Compose (Linux)
- **Python 3.10+**
- **OpenAI API Key** (required for embeddings)
- **Groq API Key** (optional, free alternative for chat)

## Quick Start (Automated)

### Option 1: PowerShell Script (Windows)

```powershell
# Navigate to project directory
cd C:\Users\chlsk\Desktop\Multi-Agent-Study-Assistant-main\Multi-Agent-Study-Assistant-main

# Run setup script
.\scripts\setup_hybrid.ps1
```

### Option 2: Manual Setup

#### Step 1: Create .env file

```bash
cp .env.example .env
```

Edit `.env` and add your API keys:
```env
OPENAI_API_KEY=sk-your-openai-api-key
GROQ_API_KEY=gsk_your-groq-api-key

N8N_USER=admin
N8N_PASSWORD=your-secure-password

EXECUTION_MODE=n8n
```

#### Step 2: Install Python dependencies

```bash
pip install -r requirements.txt
```

#### Step 3: Start Docker services

```bash
# Start n8n and ChromaDB
docker-compose up -d n8n chromadb
```

#### Step 4: Setup n8n workflows

Wait for n8n to start (about 30 seconds), then run:

```bash
python scripts/setup_n8n_workflows.py
```

Or manually import workflows via n8n UI:
1. Open http://localhost:5678
2. Login with your credentials
3. Go to Settings > Credentials > Add Credential
4. Add OpenAI API credential
5. Import each workflow from `n8n/workflows/` folder
6. Activate all workflows

#### Step 5: Run Streamlit app

```bash
python -m streamlit run app.py
```

## Service URLs

| Service | URL | Description |
|---------|-----|-------------|
| Streamlit | http://localhost:8501 | Main application UI |
| n8n | http://localhost:5678 | Workflow editor |
| ChromaDB | http://localhost:8000 | Vector database API |

## Execution Modes

The app supports two execution modes controlled by `EXECUTION_MODE` environment variable:

### n8n Mode (`EXECUTION_MODE=n8n`)
- AI agents run as n8n workflows
- Better scalability and monitoring
- Visual workflow editing
- Requires Docker services running

### Local Mode (`EXECUTION_MODE=local`)
- AI agents run locally via Phidata
- No Docker required
- Simpler setup for development
- Original implementation

## n8n Workflows

| Workflow | Webhook Endpoint | Description |
|----------|------------------|-------------|
| Learning Plan | `/webhook/learning-plan` | Generates personalized learning plans |
| Quiz Generator | `/webhook/quiz` | Creates practice quizzes |
| Tutor | `/webhook/tutor` | Provides tutoring responses |
| RAG Search | `/webhook/rag-search` | Searches uploaded documents |

## Troubleshooting

### n8n connection failed
```bash
# Check if n8n is running
docker-compose ps

# View n8n logs
docker-compose logs n8n

# Restart n8n
docker-compose restart n8n
```

### ChromaDB connection failed
```bash
# Check ChromaDB status
curl http://localhost:8000/api/v1/heartbeat

# Restart ChromaDB
docker-compose restart chromadb
```

### Workflow not working
1. Check n8n UI for workflow errors
2. Verify OpenAI credential is configured
3. Ensure workflow is activated (toggle should be ON)
4. Check webhook URL matches expected endpoint

### Switching to Local Mode
If n8n setup is problematic, switch to local mode:
```bash
# Edit .env
EXECUTION_MODE=local

# Restart Streamlit
python -m streamlit run app.py
```

## Testing

Run integration tests:
```bash
python scripts/test_integration.py
```

Run infrastructure tests only:
```bash
python scripts/test_infrastructure.py
```

## Docker Commands Reference

```bash
# Start all services
docker-compose up -d

# Start only n8n and ChromaDB
docker-compose up -d n8n chromadb

# Stop all services
docker-compose down

# View logs
docker-compose logs -f

# Clean restart (removes volumes)
docker-compose down -v && docker-compose up -d
```

## File Structure

```
Multi-Agent-Study-Assistant/
├── app.py                    # Streamlit main app
├── agent_handler.py          # Agent orchestration (hybrid mode)
├── docker-compose.yml        # Docker services configuration
├── .env                      # Environment variables
├── services/
│   ├── n8n_client.py         # n8n webhook client
│   └── chroma_client.py      # ChromaDB client
├── n8n/
│   ├── workflows/
│   │   ├── learning_plan.json
│   │   ├── quiz_generator.json
│   │   ├── tutor.json
│   │   └── rag_search.json
│   └── README.md
└── scripts/
    ├── setup_hybrid.ps1      # Windows setup script
    ├── setup_n8n_workflows.py # Workflow auto-import
    └── test_integration.py   # Integration tests
```

## Support

For issues and questions:
- Check the [n8n documentation](https://docs.n8n.io/)
- Review workflow logs in n8n UI
- Run integration tests for diagnostics
