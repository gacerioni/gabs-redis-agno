#!/usr/bin/env python3
"""
Load PDF into the knowledge base
Run this BEFORE starting the playground
"""
import asyncio
from chat_agent import load_pdf
from agno.vectordb.redis import RedisDB
from agno.knowledge.knowledge import Knowledge
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Redis configuration
redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")

async def main():
    # Create Redis vector database
    vector_db = RedisDB(
        index_name="truco_agent_vectors",
        redis_url=redis_url,
    )
    
    # Create knowledge base
    knowledge = Knowledge(
        name="Truco Knowledge",
        vector_db=vector_db,
    )
    
    # Load PDF
    pdf_path = "./Regulamento_de_Truco.pdf"
    print(f"Loading PDF: {pdf_path}")
    pdf_chunks = load_pdf(pdf_path)
    print(f"✓ Extracted {len(pdf_chunks)} chunks from PDF")
    
    # Add to knowledge base
    print(f"\nAdding {len(pdf_chunks)} chunks to knowledge base...")
    for i, chunk in enumerate(pdf_chunks):
        print(f"  Adding chunk {i+1}/{len(pdf_chunks)}...")
        await knowledge.add_content_async(
            name=f"truco_doc_{i}",
            text_content=chunk
        )
    
    print(f"\n✓ Successfully loaded {len(pdf_chunks)} chunks into Redis vector database!")
    print("You can now run: python playground.py")

if __name__ == "__main__":
    asyncio.run(main())

