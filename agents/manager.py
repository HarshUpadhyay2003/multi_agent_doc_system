from __future__ import annotations

import logging
import time
from typing import Any

import requests

from agents.specialist import answer_with_context

logging.basicConfig(
    level=logging.INFO,
    format="[%(name)s] %(message)s",
)
logger = logging.getLogger("Manager")

MCP_RETRIEVER_URL = "http://127.0.0.1:8000/mcp/v1/tools/document_retriever"


def run_manager(question: str) -> dict[str, Any]:
    """
    Manager flow:
      1) call MCP document_retriever with {query: question}
      2) pass question + retrieved results to the specialist
      3) return the specialist's final answer
    """
    logger.info(f"Received question: {question}")
    logger.info("Calling document_retriever tool")
    start_time = time.time()
    resp = requests.post(MCP_RETRIEVER_URL, json={"query": question}, timeout=30)
    resp.raise_for_status()
    latency = time.time() - start_time
    logger.info(f"Tool call latency: {latency:.2f} seconds")
    data = resp.json()

    results = data.get("results") or []
    logger.info(f"Retrieved {len(results)} context chunks")
    logger.info("Sending context to specialist agent")
    return answer_with_context(question=question, context=results)


