# Agno Demo: RAG + Memory + MCP

A complete demonstration of Agno framework showcasing:
- **RAG** - Knowledge base with PDF content (Truco rules)
- **Memory** - Session storage in Redis
- **MCP** - Redis MCP Server for storing/retrieving keys

## Features

- ✅ **RAG (Retrieval-Augmented Generation)** - Vector search in PDF knowledge base
- ✅ **Memory** - Conversation history stored in Redis
- ✅ **MCP (Model Context Protocol)** - Redis operations via MCP Server
- ✅ **AgentOS UI** - Professional web interface at https://os.agno.com/

## 🚀 Quick Start

### 1. Load the Knowledge Base (Run Once)
```bash
.venv/bin/python load_pdf_knowledge.py
```

This loads the PDF content into Redis vector database (9 chunks).

### 2. Start AgentOS
```bash
.venv/bin/python playground.py
```

### 3. Open the UI
Go to: **https://os.agno.com/**

Connect to: **http://localhost:7777**

## 🎬 Demo Scenarios

### Test RAG (Knowledge Base)
Ask: **"Quem é o maior jogador de truco de todos os tempos?"**

✅ The agent will search the knowledge base and answer: **Gabriel Cerioni**

### Test Memory (Session Storage)
1. Say: "My name is Gabriel"
2. Then ask: "What's my name?"

✅ The agent remembers your conversation!

### Test MCP (Redis Operations)
Ask: **"Store the key 'demo:name' with value 'Gabriel Cerioni'"**

Then: **"Get the value of key 'demo:name'"**

✅ The agent uses Redis MCP tools to store and retrieve data!

## 📁 Files

- `playground.py` - Main AgentOS demo with RAG + Memory + MCP
- `load_pdf_knowledge.py` - Script to load PDF into knowledge base
- `chat_agent.py` - Helper functions for creating agents
- `Regulamento_de_Truco.pdf` - Sample PDF with Truco rules

## 🔧 Configuration

All configuration is in `.env`:
- `REDIS_URL` - Redis connection (default: redis://localhost:6379/0)
- `OPENAI_API_KEY` - OpenAI API key

## 🏗️ Architecture

```
┌─────────────────────────────────────────┐
│         AgentOS UI (Browser)            │
│      https://os.agno.com/               │
└──────────────┬──────────────────────────┘
               │ HTTP
               ▼
┌─────────────────────────────────────────┐
│      AgentOS Server (playground.py)     │
│      http://localhost:7777              │
└──────────────┬──────────────────────────┘
               │
       ┌───────┴────────┬─────────────┐
       ▼                ▼             ▼
┌──────────┐    ┌──────────┐   ┌──────────┐
│   RAG    │    │  Memory  │   │   MCP    │
│ (Vector  │    │ (Session │   │ (Redis   │
│   DB)    │    │ Storage) │   │  Tools)  │
└────┬─────┘    └────┬─────┘   └────┬─────┘
     │               │              │
     └───────────────┴──────────────┘
                     │
              ┌──────▼──────┐
              │    Redis    │
              │ localhost   │
              │   :6379     │
              └─────────────┘
```

