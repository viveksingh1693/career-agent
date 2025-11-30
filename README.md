
# Career Agent

An experimental assistant for job search and resume analysis. This repository contains a lightweight agent setup (based on Google ADK patterns) that provides tools for searching, embedding documents, and generating concise responses using RAG (Retrieval-Augmented Generation).

**Quick Overview**
- **Project:** `career-agent`
- **Primary package:** `job_search_agent`
- **Purpose:** Load and index PDF documents, generate embeddings, query the indexed content, and provide conversational answers or analysis related to job-search and resumes.

**Contents**
- `job_search_agent/` : Main agent package and tools
	- `agent.py` : Root agent and sub-agent definitions
	- `tools/` : Tool definitions (search, date, analysis wrapper)
	- `embedding.py` : Document ingestion, chunking, embeddings, and query functions
	- `rag_system_prompt.py` : System prompt used for RAG responses
	- `prompt.py` : Agent instruction text
	- `data/` : Local data storage (Chroma DB persistence and sample PDFs)

**Requirements**
- Python 3.9+ (use a virtual environment)
- Packages (install with `pip`): `chromadb`, `openai`, `python-dotenv`, `PyPDF2`, plus any Google ADK packages required by your environment. Example:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

If the repo doesn't include `requirements.txt`, install the minimum packages manually:

```powershell
pip install chromadb openai python-dotenv PyPDF2
```

**Environment**
- Create a `.env` file with required keys (examples):

```text
OPENAI_API_KEY=your_openai_api_key_here
# Add any Google ADK or provider-specific keys as needed
```

**Data and Persistence**
- The Chroma DB persistence directory used by default is `job_search_agent/data/chroma_persistent_storage`.
- Place PDF documents you want indexed under `job_search_agent/data/pdfs/`.

**Technologies Used**
- **Python:** Core language for the project (3.9+ recommended).
- **ChromaDB:** Local vector store used for persistent embeddings and similarity search.
- **OpenAI:** Embedding and chat APIs used for generating embeddings and responses (`text-embedding-3-small`, `gpt-3.5-turbo`, etc.).
- **Google ADK (Agents SDK):** Agent orchestration, tools, and runner patterns used to compose agents and tools.
- **python-dotenv:** Loads environment variables from a `.env` file.
- **PyPDF2:** Extracts text from PDF documents for ingestion.
- **chromadb.utils.embedding_functions:** OpenAI-compatible embedding function helper used to register embedding functions with Chroma.
- **PowerShell / Windows:** The examples and commands in this README are Windows PowerShell-friendly (adjust for other shells).

**Usage**
- To run the (local) web/agent server used in this project, you may already have a helper command (`adk web`) configured in your environment — run:

```powershell
adk web
```

- To import and call the embedding/query functions from another module, use:

```python
from job_search_agent.embedding import query_documents, generate_response

relevant = query_documents("Give me a brief overview of the documents.")
answer = generate_response("Summarize the documents.", relevant)
print(answer)
```

**Developer Notes**
- The package uses relative imports so modules work correctly when imported as a package. Running `embedding.py` directly may require the package context; use `python -m job_search_agent.embedding` if needed.
- The `embedding.py` file provides a modular API: `load_documents_from_directory`, `split_text`, `prepare_chunked_documents`, `get_openai_embedding`, `upsert_documents`, `query_documents`, and `generate_response`.
- `tools/tools.py` wraps some of these functions as agent tools and exposes `get_current_date`, `search_tool`, and `analysis_resume_tool` to the ADK agents.

**Troubleshooting**
- If you see `ImportError: attempted relative import with no known parent package`, run modules using `-m` from the repository root (for example: `python -m job_search_agent.embedding`).
- Ensure your `.env` file is present and `OPENAI_API_KEY` is set; missing keys can cause API failures.

**Next Steps / Ideas**
- Add a `requirements.txt` or `pyproject.toml` to lock dependencies.
- Add unit tests for embedding and query functions.
- Add a small CLI or lightweight web UI for interacting with the agent.

---

If you'd like, I can also:
- generate a `requirements.txt` with pinned versions,
- add a small `run.py` CLI to demonstrate ingestion and query flows, or
- create unit tests for the embedding pipeline.

