"""
Chat Agent using Agno framework with Redis vector database and OpenAI.
"""
import os
import asyncio
from typing import Optional, List
from dotenv import load_dotenv
from PyPDF2 import PdfReader

from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.vectordb.redis import RedisDB
from agno.knowledge.knowledge import Knowledge
from agno.db.redis import RedisDb

# Load environment variables
load_dotenv()


def create_chat_agent(
    name: Optional[str] = None,
    model: Optional[str] = None,
    redis_url: Optional[str] = None,
    use_knowledge: bool = True,
    initial_knowledge: Optional[List[str]] = None,
) -> Agent:
    """
    Create a chat agent with Redis vector database for knowledge/memory and OpenAI.

    Args:
        name: Agent name (defaults to env var AGENT_NAME or 'ChatAssistant')
        model: OpenAI model to use (defaults to env var AGENT_MODEL or 'gpt-4o-mini')
        redis_url: Redis connection URL (defaults to env var REDIS_URL or 'redis://localhost:6379/0')
        use_knowledge: Whether to enable knowledge base with vector search (default: True)
        initial_knowledge: Optional list of documents to load into knowledge base at creation

    Returns:
        Configured Agent instance with knowledge base
    """
    # Get configuration from environment or use defaults
    agent_name = name or os.getenv("AGENT_NAME", "ChatAssistant")
    agent_model = model or os.getenv("AGENT_MODEL", "gpt-4o-mini")

    # Build Redis URL from environment variables
    if redis_url is None:
        redis_url = os.getenv("REDIS_URL")
        if redis_url is None:
            # Build from individual components
            host = os.getenv("REDIS_HOST", "localhost")
            port = os.getenv("REDIS_PORT", "6379")
            db = os.getenv("REDIS_DB", "0")
            password = os.getenv("REDIS_PASSWORD", "")

            if password:
                redis_url = f"redis://:{password}@{host}:{port}/{db}"
            else:
                redis_url = f"redis://{host}:{port}/{db}"

    # Verify OpenAI API key is set
    if not os.getenv("OPENAI_API_KEY"):
        raise ValueError(
            "OPENAI_API_KEY environment variable is not set. "
            "Please set it in your .env file or environment."
        )

    # Create Redis database for session/history storage
    session_db = RedisDb(
        db_url=redis_url,
    )

    # Optionally create knowledge base with Redis vector store
    knowledge = None
    if use_knowledge:
        vector_db = RedisDB(
            index_name=f"{agent_name}_vectors",
            redis_url=redis_url,
        )
        knowledge = Knowledge(
            name=f"{agent_name} Knowledge",
            vector_db=vector_db,
        )

    # Create the agent with Redis-backed knowledge and session storage
    agent = Agent(
        name=agent_name,
        model=OpenAIChat(id=agent_model),
        knowledge=knowledge,
        db=session_db,
        add_history_to_context=True,
        num_history_messages=10,
        markdown=True,
        search_knowledge=True,  # Enable agentic RAG - agent will search knowledge base at runtime
    )

    # Load initial knowledge if provided
    if initial_knowledge and knowledge:
        print(f"📚 Loading {len(initial_knowledge)} documents into knowledge base...")
        load_knowledge(agent, initial_knowledge)

    return agent


def load_pdf(pdf_path: str, chunk_size: int = 1000) -> List[str]:
    """
    Load and extract text from a PDF file, splitting into chunks.

    Args:
        pdf_path: Path to the PDF file
        chunk_size: Maximum characters per chunk (default: 1000)

    Returns:
        List of text chunks from the PDF
    """
    reader = PdfReader(pdf_path)
    chunks = []

    for page_num, page in enumerate(reader.pages):
        text = page.extract_text()

        # Split page text into chunks if it's too long
        if len(text) <= chunk_size:
            chunks.append(text)
        else:
            # Split into chunks at sentence boundaries when possible
            words = text.split()
            current_chunk = []
            current_length = 0

            for word in words:
                word_length = len(word) + 1  # +1 for space
                if current_length + word_length > chunk_size and current_chunk:
                    chunks.append(" ".join(current_chunk))
                    current_chunk = [word]
                    current_length = word_length
                else:
                    current_chunk.append(word)
                    current_length += word_length

            if current_chunk:
                chunks.append(" ".join(current_chunk))

    return chunks


def load_knowledge(agent: Agent, documents: List[str]) -> None:
    """
    Load documents into the agent's knowledge base (Redis vector database).

    The agent will automatically use this knowledge when answering questions.

    Args:
        agent: The agent instance
        documents: List of text documents to add to the knowledge base
    """
    if not agent.knowledge:
        raise ValueError("Agent does not have a knowledge base configured. Create agent with use_knowledge=True")

    print(f"📚 Adding {len(documents)} documents to knowledge base...")

    # Use async method to load documents - this is the proper way per Agno docs
    async def _load_async():
        for i, doc in enumerate(documents):
            await agent.knowledge.add_content_async(
                name=f"doc_{i}",
                text_content=doc
            )

    # Try to run async, but handle if event loop is already running
    try:
        asyncio.run(_load_async())
    except RuntimeError:
        # Event loop already running (e.g., in uvicorn reload)
        # Use nest_asyncio or run in existing loop
        import nest_asyncio
        nest_asyncio.apply()
        asyncio.run(_load_async())

    print(f"✓ Loaded {len(documents)} documents into the Redis vector database")


def main():
    """
    Simple interactive chat loop for testing.
    """
    print("Creating chat agent...")
    agent = create_chat_agent()
    
    print(f"\n🤖 {agent.name} is ready! Type 'quit' or 'exit' to end the conversation.\n")
    
    while True:
        try:
            user_input = input("You: ").strip()
            
            if not user_input:
                continue
                
            if user_input.lower() in ["quit", "exit", "bye"]:
                print(f"\n{agent.name}: Goodbye! 👋\n")
                break
            
            # Get response from agent
            response = agent.run(user_input)
            print(f"\n{agent.name}: {response.content}\n")
            
        except KeyboardInterrupt:
            print(f"\n\n{agent.name}: Goodbye! 👋\n")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}\n")


if __name__ == "__main__":
    main()

