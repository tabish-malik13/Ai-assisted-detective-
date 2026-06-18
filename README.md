# Autonomous AI Log Remediation Platform

A high-throughput, event-driven polyglot system engineered to ingest, index, and autonomously analyze distributed system logs. This platform leverages a decoupled architecture, combining **Go** for ultra-low latency concurrent data ingestion and **Python (LangGraph/LangChain)** for stateful, multi-agent AI root-cause analysis and auto-remediation.

---

## 📌 Problem Statement

In an enterprise microservice architecture, logging isn't just about dumping strings to stdout. Real-world systems generate hundreds of thousands of log events per second across dozens of tenant environments. Without an intelligent, defensive capability at the edge, downstream AI and monitoring systems will face catastrophic resource exhaustion. Furthermore, ingesting raw data introduces massive security and compliance risks if Personally Identifiable Information (PII) is leaked into AI models or analytical stores.

### Key Operational Challenges (Enterprise Scale):
1. **Multi-Tenant Noisy Neighbor Problems:** A single failing microservice caught in an infinite crash loop can generate an explosive log spike, drowning out critical diagnostic logs from other healthy services (The "Noisy Neighbor" effect).
2. **Data Privacy & Compliance (PII/GDPR):** Automated AI analysis platforms CANNOT ingest raw user identifiers, passwords, authorization tokens, or credit card numbers. 
3. **High-Availability & Zero Log-Loss:** When downstream brokers (like Kafka) undergo cluster elections or face transient network partitions, standard HTTP web-servers simply drop logs, resulting in lost audits. 
4. **Context Fragmentation:** Historical debugging knowledge is buried across fragmented incident reports, causing engineering teams to repeatedly solve the same runtime bugs.

### The Solution:
This platform introduces an **AI-driven, edge-defensive pipeline** that acts as a secure, highly-available first-responder. 
The ingestion edge acts as a severe gatekeeper:
   - **Dynamic Token-Bucket Rate Limiting:** Isolates noise per service/tenant so one broken service can't DDoS the pipeline.
   - **On-the-Fly PII Redaction Engine:** Scans and strips sensitive tokens *before* reaching the message broker using regex heuristics.
   - **Dead Letter Queue (DLQ) & Fallback WAL:** Queues log packets structurally to disk if Kafka goes down, ensuring zero data loss.
   - **Dynamic Topic Routing:** Partitions severe alerts (FATAL/ERROR) strictly onto fast-lane Kafka topics, and standard logs (INFO/DEBUG) into standard topics.

---

## 🏗️ Architecture & Component Boundaries

The system is designed around a **decoupled, event-driven polyglot pattern** to optimize for both high-concurrency throughput and rich artificial intelligence state management.

```mermaid
graph TD
    %% Nodes Style Configuration
    classDef go fill:#00ADD8,stroke:#333,stroke-width:1px,color:#fff;
    classDef kafka fill:#111,stroke:#333,stroke-width:1px,color:#fff;
    classDef python fill:#3776AB,stroke:#333,stroke-width:1px,color:#fff;
    classDef ai fill:#6C5CE7,stroke:#333,stroke-width:1px,color:#fff;
    classDef db fill:#20BF6B,stroke:#333,stroke-width:1px,color:#fff;

    subgraph Microservices ["Distributed Application Layers"]
        Producer[Distributed Microservices]
    end

    subgraph Ingestion ["Ingestion Layer (Go)"]
        API["/v1/logs Endpoint <br> (Non-Blocking Hand-off)"]
        WP["Worker Pool <br> (Goroutines)"]
    end

    subgraph Queue ["Streaming Broker (Apache Kafka)"]
        Topic["Topic: production-critical-logs"]
    end

    subgraph AI_Engine ["Remediation Layer (Python)"]
        Worker["FastAPI Consumer <br> (Async Execution)"]
        Graph["LangGraph Engine <br> (Stateful Multi-Agent)"]
    end

    subgraph Agents ["Specialized Sub-Agents"]
        Agent1["Agent 1: Context Search <br> (LangChain)"]
        Agent2["Agent 2: Root-Cause <br> (LLM Reasoning)"]
        Agent3["Agent 3: Action Dispatcher <br> (Deploy / Escalate)"]
    end

    subgraph Storage ["Storage Layer"]
        Milvus[("Milvus <br> Vector DB")]
    end

    %% Flow Connections
    Producer -->|High-Volume HTTP POST| API
    API --> WP
    WP -->|Async Produce| Topic
    Topic -->|Event Subscription| Worker
    Worker --> Graph
    
    Graph --> Agent1
    Graph --> Agent2
    Graph --> Agent3
    
    Agent1 <-->|Semantic Query| Milvus

    %% Assigning Classes for Colors
    class API,WP go;
    class Topic kafka;
    class Worker python;
    class Graph,Agent1,Agent2,Agent3 ai;
    class Milvus db;
