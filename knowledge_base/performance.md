## Q3 Model Performance Report

This report summarizes Q3 performance for the document understanding and retrieval models used in the Multi-Agent Document Analysis System. The system combines an embedding model for semantic search with downstream reasoning components that assemble answers from retrieved context. The goals for Q3 were to improve answer quality on long, technical documents and reduce regressions caused by data drift.

### Accuracy

Across the Q3 evaluation set (internal technical memos, incident reports, and product roadmaps), the system achieved:

- **Retrieval quality**: higher recall@k after improving chunking consistency and reducing noisy boilerplate in documents.
- **Answer accuracy**: noticeable lift in exactness and fewer hallucinated details, primarily due to better context selection and stricter response grounding.

We tracked accuracy using a mix of automated metrics (gold answer matching where available) and human review rubrics (correctness, completeness, citation quality, and safety). The biggest improvements were seen in multi-paragraph questions that required synthesizing information across sections.

### Data Drift

During Q3 we identified drift in two forms:

- **Vocabulary drift**: new product names and internal acronyms were not well represented in the embedding space, reducing retrieval precision.
- **Topic drift**: a shift toward operational and monitoring-focused documents increased the frequency of queries about latency, deployment, and SLAs.

We detected drift using embedding distribution monitoring (centroid shifts and increased distance variance) and periodic “canary” queries that historically performed well. Drift was most visible in the first month of Q3, coinciding with a documentation overhaul.

### Retraining and Improvements

To address drift and improve robustness, we applied:

- **Targeted data refresh**: new Q3 documents were added to the knowledge base and chunked using a consistent policy to avoid overly long or overly short segments.
- **Hard-negative mining**: for retrieval, we added negatives that were semantically similar but incorrect, improving discrimination.
- **Evaluation tightening**: we expanded the benchmark with failure-case prompts and added a requirement that answers must be grounded in retrieved context.

Overall, Q3 delivered better retrieval coverage, improved answer correctness, and a clearer monitoring loop to catch drift earlier.


