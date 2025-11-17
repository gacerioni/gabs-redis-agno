#!/usr/bin/env python3
"""
Agno Playground with AgentOS UI for Demo

This demo showcases:
1. RAG - Knowledge base with PDF content (Truco rules)
2. Memory - Session storage in Redis
3. MCP - Redis MCP Server for storing/retrieving keys

Following: https://docs.agno.com/introduction/quickstart
"""
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.vectordb.redis import RedisDB
from agno.knowledge.knowledge import Knowledge
from agno.db.redis import RedisDb
from agno.tools.mcp import MCPTools
from agno.os import AgentOS
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Redis configuration
redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")

# Create Redis vector database for knowledge (RAG)
vector_db = RedisDB(
    index_name="truco_agent_vectors",
    redis_url=redis_url,
)

# Create knowledge base
knowledge = Knowledge(
    name="Truco Knowledge",
    vector_db=vector_db,
)

# Create Redis database for session storage (Memory)
session_db = RedisDb(db_url=redis_url)

# Create Redis MCP Tools (MCP Server)
redis_mcp = MCPTools(
    command=f"uvx --from redis-mcp-server@latest redis-mcp-server --url {redis_url}"
)

# Create the agent with RAG + Memory + MCP
agent = Agent(
    name="Truco Expert with Redis",
    model=OpenAIChat(id="gpt-4o"),
    knowledge=knowledge,
    db=session_db,
    tools=[redis_mcp],
    add_history_to_context=True,
    num_history_messages=10,
    markdown=True,
    search_knowledge=True,
    instructions=[
        "You are a Truco expert assistant with Redis capabilities.",
        "",
        "IMPORTANT: You have a knowledge base with Truco rules and information.",
        "ALWAYS search your knowledge base when asked about Truco, players, or rules.",
        "The knowledge base contains the definitive answer about who is the greatest Truco player.",
        "",
        "You also have Redis MCP tools to store and retrieve data.",
        "Use Redis tools ONLY when explicitly asked to store or get data from Redis.",
        "",
        "Remember: For Truco questions → search knowledge base first!",
    ],
)

# Create AgentOS
agent_os = AgentOS(agents=[agent])
app = agent_os.get_app()

# Run AgentOS
if __name__ == "__main__":
    agent_os.serve(app="playground:app", reload=True)

