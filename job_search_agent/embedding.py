"""
Embedding Module
Enterprise-grade module for document embedding and RAG operations.
Provides functions for document loading, chunking, embedding, querying, and response generation.
"""

import os
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv
import chromadb
from openai import OpenAI
from chromadb.utils import embedding_functions
import PyPDF2
import sys

# Handle both module import and direct script execution
try:
    from .rag_system_prompt import agent_instruction as RAGSystemPrompt
except ImportError:
    from rag_system_prompt import agent_instruction as RAGSystemPrompt

# ============================================================================
# Configuration and Initialization
# ============================================================================

# Load environment variables from .env file
load_dotenv()
openai_key = os.getenv("OPENAI_API_KEY")

# Initialize OpenAI embedding function
openai_ef = embedding_functions.OpenAIEmbeddingFunction(
    api_key=openai_key, model_name="text-embedding-3-small"
)

# Initialize the Chroma client with persistence
chroma_client = chromadb.PersistentClient(
    path="job_search_agent/data/chroma_persistent_storage"
)
collection_name = "document_qa_collection"
collection = chroma_client.get_or_create_collection(
    name=collection_name, embedding_function=openai_ef
)

# Initialize OpenAI client
client = OpenAI(api_key=openai_key)


# ============================================================================
# Document Processing Functions
# ============================================================================

def load_documents_from_directory(directory_path: str) -> List[Dict[str, str]]:
    """
    Load PDF documents from a specified directory.
    
    Args:
        directory_path: Path to the directory containing PDF files
        
    Returns:
        List of dictionaries with 'id' and 'text' keys
    """
    print("==== Loading documents from directory ====")
    documents = []
    for filename in os.listdir(directory_path):
        if filename.endswith(".pdf"):
            with open(
                os.path.join(directory_path, filename), "rb"
            ) as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text()
                documents.append({"id": filename, "text": text})
    return documents


def split_text(
    text: str, chunk_size: int = 1000, chunk_overlap: int = 20
) -> List[str]:
    """
    Split text into overlapping chunks.
    
    Args:
        text: Text to split
        chunk_size: Size of each chunk
        chunk_overlap: Overlap between chunks
        
    Returns:
        List of text chunks
    """
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start = end - chunk_overlap
    return chunks


# ============================================================================
# Embedding Functions
# ============================================================================

def get_openai_embedding(text: str) -> List[float]:
    """
    Generate embeddings using OpenAI API.
    
    Args:
        text: Text to generate embeddings for
        
    Returns:
        List of embedding values
    """
    response = client.embeddings.create(
        input=text, model="text-embedding-3-small"
    )
    embedding = response.data[0].embedding
    print("==== Generating embeddings... ====")
    return embedding


# ============================================================================
# Document Storage Functions
# ============================================================================

def upsert_documents(chunked_documents: List[Dict[str, Any]]) -> None:
    """
    Upsert documents with embeddings into Chroma collection.
    
    Args:
        chunked_documents: List of documents with id, text, and embedding keys
    """
    for doc in chunked_documents:
        print("==== Inserting chunks into db ====")
        collection.upsert(
            ids=[doc["id"]],
            documents=[doc["text"]],
            embeddings=[doc["embedding"]]
        )


def prepare_chunked_documents(
    documents: List[Dict[str, str]],
    chunk_size: int = 1000,
    chunk_overlap: int = 20
) -> List[Dict[str, Any]]:
    """
    Prepare documents by chunking and generating embeddings.
    
    Args:
        documents: List of documents with id and text
        chunk_size: Size of text chunks
        chunk_overlap: Overlap between chunks
        
    Returns:
        List of chunked documents with embeddings
    """
    chunked_documents = []
    for doc in documents:
        chunks = split_text(doc["text"], chunk_size, chunk_overlap)
        print("==== Splitting docs into chunks ====")
        for i, chunk in enumerate(chunks):
            chunked_doc = {
                "id": f"{doc['id']}_chunk{i+1}",
                "text": chunk,
                "embedding": get_openai_embedding(chunk)
            }
            chunked_documents.append(chunked_doc)
    return chunked_documents


# ============================================================================
# Query and Response Functions
# ============================================================================

def query_documents(question: str, n_results: int = 2) -> List[str]:
    """
    Query documents based on a question.
    
    Args:
        question: Question to search for relevant documents
        n_results: Number of results to return
        
    Returns:
        List of relevant document chunks
    """
    results = collection.query(query_texts=question, n_results=n_results)
    
    # Extract the relevant chunks
    relevant_chunks = [
        doc for sublist in results["documents"] for doc in sublist
    ]
    print("==== Returning relevant chunks ====")
    return relevant_chunks


def generate_response(
    question: str, relevant_chunks: List[str]
) -> Any:
    """
    Generate a response from OpenAI using relevant document chunks.
    
    Args:
        question: The user's question
        relevant_chunks: List of relevant document chunks
        
    Returns:
        OpenAI message response object
    """
    context = "\n\n".join(relevant_chunks)
    prompt = (
        RAGSystemPrompt
        + "\n\nContext:\n"
        + context
        + "\n\nQuestion:\n"
        + question
    )
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {
                "role": "system",
                "content": prompt,
            },
            {
                "role": "user",
                "content": question,
            },
        ],
    )

    answer = response.choices[0].message
    return answer


# ============================================================================
# Public API Exports
# ============================================================================

__all__ = [
    # Document processing
    "load_documents_from_directory",
    "split_text",
    "prepare_chunked_documents",
    # Embedding
    "get_openai_embedding",
    # Storage
    "upsert_documents",
    # Query and response
    "query_documents",
    "generate_response",
    # Configuration objects
    "collection",
    "client",
]