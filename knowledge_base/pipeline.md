## Data Pipeline Overview (Kafka + Spark)

This document describes a lightweight but production-style data pipeline that uses **Kafka** as the ingestion backbone and **Apache Spark** for stream and batch processing. Event producers (web services, mobile apps, and internal microservices) publish messages to Kafka topics partitioned by customer or entity key. This partitioning keeps related events ordered and enables parallel consumption at scale. A schema registry (or at minimum, strict versioned JSON contracts) is used so that downstream jobs can evolve without frequent breakages.

On the processing side, Spark Structured Streaming reads from Kafka, performs validation, enrichment, and feature extraction, then writes results to two sinks: (1) an operational store (e.g., PostgreSQL/Redis) for low-latency lookups and (2) an analytics lake (Parquet/Delta) for historical queries and training data generation. The pipeline also emits derived events (e.g., “entity_updated”) back to Kafka to trigger downstream workflows. Checkpointing and exactly-once semantics are configured to avoid duplicates when jobs restart.

### Latency Issue: Inefficient Batching

In Q2 we observed elevated end-to-end latency during traffic spikes. The primary root cause was **inefficient batching** in the consumer layer: messages were accumulated using a fixed batch size and a conservative flush interval, causing “tail latency” whenever volume dipped below the threshold. In addition, micro-batch settings in Spark were tuned for throughput rather than responsiveness, and upstream producers occasionally used small message payloads that increased per-message overhead.

### Optimization and Throughput Improvement

We implemented two changes that improved both latency and throughput:

- **Adaptive batching**: consumers now flush based on a hybrid policy (max batch size OR max wait time), so low-traffic periods do not stall processing. We also aligned Kafka fetch settings with expected payload sizes to reduce overhead.
- **Better Spark tuning**: we reduced the micro-batch interval, enabled backpressure, and adjusted partition counts to match the number of Kafka partitions and executor cores.

Together, these optimizations reduced p95 processing delay and improved sustained throughput by keeping the pipeline continuously busy without waiting for unnecessarily large batches.


