## Multi-Agent Document Analysis System using MCP Protocol

An MVP technical assignment demonstrating a simple **multi-agent** workflow for document-grounded question answering. The system exposes a **Model Context Protocol (MCP)**-style tool server, retrieves relevant document chunks using **FAISS + sentence-transformers**, and uses a **local LLM via Ollama** (`llama3`) to generate answers grounded in the retrieved context.

### 1. Project Overview

The goal is to answer technical questions using a small internal knowledge base of markdown documents. Instead of sending entire documents to the LLM, the system performs semantic retrieval to select the most relevant chunks and then instructs the LLM to answer **only using that context**. This pattern reduces irrelevant context, improves traceability, and keeps the design modular.

### 2. System Architecture

High-level flow:

User → **Manager Agent** → **MCP Tool Server** → **Retriever (FAISS)** → **Specialist Agent (Ollama LLM)** → Answer

- **Manager Agent**: fetches context by calling the MCP tool server.
- **Retriever**: loads markdown docs, chunks them, embeds chunks, and performs similarity search.
- **Specialist Agent**: calls Ollama (`llama3`) with a “use only provided context” prompt and returns an answer + sources.

### 3. MCP Protocol Implementation

The FastAPI server exposes two endpoints:

- **Tool discovery**: `GET /mcp/v1/tools`
  - Returns the list of available tools and their input schema.
- **Tool invocation**: `POST /mcp/v1/tools/document_retriever`
  - **Input**

    ```json
    { "query": "text" }
    ```

  - **Output**

    ```json
    {
      "results": [
        { "content": "...", "source": "pipeline.md" }
      ]
    }
    ```

This mirrors the MCP idea of a tool catalog + callable tools, enabling agents to use tools through a consistent interface.

### 4. Agent Design

#### Manager Agent

Implemented in `agents/manager.py` (`run_manager(question: str)`):

- Decides tool usage (in this MVP: always calls the retriever tool)
- Calls the MCP server endpoint at `http://127.0.0.1:8000/mcp/v1/tools/document_retriever`
- Passes `(question, results)` to the specialist agent
- Returns the final response

#### Specialist Agent

Implemented in `agents/specialist.py` (`answer_with_context(question: str, context: list)`):

- Uses a local Ollama LLM (`llama3`) via `http://localhost:11434/api/generate`
- Builds a grounded prompt:
  - System: “You are a technical analyst. Answer only using the provided context.”
  - User: question + combined context
- Returns:
  - `answer`: model response text
  - `sources`: unique list of context sources (filenames)

### 5. Retrieval System

- **Knowledge base**: markdown files in `knowledge_base/`
- **Chunking**: text is split into ~250-character chunks (whitespace-aware)
- **Embeddings**: `sentence-transformers` model `all-MiniLM-L6-v2`
- **Index**: FAISS `IndexFlatIP` with normalized embeddings (cosine similarity)
- **Caching**: the index and metadata are built once at import time and kept in memory

### 6. Project Structure

```
multi_agent_doc_system/
├── agents/
│   ├── __init__.py
│   ├── manager.py
│   └── specialist.py
├── server/
│   ├── __init__.py
│   ├── main.py
│   └── retriever.py
├── knowledge_base/
│   ├── pipeline.md
│   ├── performance.md
│   └── roadmap.md
├── orchestrator.py
├── requirements.txt
├── test_retriever.py
├── test_manager.py
└── test_specialist.py
```

### 7. Setup Instructions

#### Install dependencies

```bash
pip install -r requirements.txt
```

#### Start Ollama (local LLM)

Ensure Ollama is running and the `llama3` model is available. The specialist agent calls:
- `http://localhost:11434/api/generate`

#### Start MCP tool server

From the project root:

```bash
uvicorn server.main:app --reload
```

The manager agent expects the MCP server at `http://127.0.0.1:8000`.

#### Run orchestrator (end-to-end)

```bash
python orchestrator.py
```

### 8. Example Usage

**Question**

“What caused pipeline latency, and what optimization improved throughput?”

**Example Output (format)**

Final Answer:
Inefficient batching caused elevated latency, especially tail latency during low-volume periods. Throughput improved after introducing an adaptive flush policy (max batch size or max wait time) and tuning Spark micro-batch/backpressure settings to better match traffic and partitioning.

Sources:
- pipeline.md

**Example Output:**

Question:
What caused pipeline latency?

Answer:
Latency increased due to inefficient batching in the data pipeline.

Sources:
- pipeline.md

### 9. Design Decisions

- **Why MCP protocol**: a tool catalog + invocation pattern creates a clean contract between agents and tools. It makes the retriever usable by any agent without tight coupling to internal module details.
- **Why FAISS for retrieval**: fast similarity search, minimal dependencies, and a good fit for an in-memory MVP index.
- **Why local LLM (Ollama)**: enables offline/dev-friendly experimentation with predictable latency and without external API costs; keeps data local.

### 10. Self-Evaluation

#### Strengths
- Modular architecture (server/tools/retriever separated from agents)
- MCP-compliant tool server interface for retrieval
- End-to-end orchestration from CLI (retrieval → grounded generation)

#### Limitations
- Small knowledge base and no incremental ingestion pipeline
- Basic manager logic (always calls a single tool)
- No explicit tool selection intelligence or multi-step planning

#### Future Improvements
- Tool selection reasoning (decide when/which tools to call)
- Multi-tool support (summarization, calculators, validators, etc.)
- Better chunking/ranking (overlap, section-aware chunking, reranking)
- Web UI and/or additional API endpoints for integration

