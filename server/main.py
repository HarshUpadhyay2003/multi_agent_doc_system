import logging

from fastapi import FastAPI
from pydantic import BaseModel

from server.retriever import retrieve

logging.basicConfig(
    level=logging.INFO,
    format="[%(name)s] %(message)s",
)
logger = logging.getLogger("Retriever")

app = FastAPI()


@app.get("/mcp/v1/tools")
def list_tools() -> dict:
    return {
        "tools": [
            {
                "name": "document_retriever",
                "description": "Retrieves relevant document chunks",
                "input_schema": {"query": "string"},
            }
        ]
    }


class DocumentRetrieverRequest(BaseModel):
    query: str


@app.post("/mcp/v1/tools/document_retriever")
def document_retriever(req: DocumentRetrieverRequest) -> dict:
    query = req.query
    logger.info(f"Query received: {query}")
    results = retrieve(query)
    logger.info(f"Returning {len(results)} results")
    return {"results": results}


