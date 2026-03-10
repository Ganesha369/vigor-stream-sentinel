# VigorStream Sentinel

## Architectural Overview
VigorStream Sentinel is a high-concurrency HealthTech gateway designed to sit between medical IoT devices (wearables, bedside monitors) and clinical dashboards. 

### Key Features
- **Asynchronous Ingestion**: Uses FastAPI's `BackgroundTasks` to ensure ingestion latency remains sub-millisecond, regardless of analysis complexity.
- **Edge-Ready Validation**: Strict Pydantic schemas ensure data integrity before it hits the processing engine.
- **Automated Triage**: A pluggable `SentinelEngine` that handles multi-variate anomaly detection.

## Senior Architect's Note
This system follows the **Command Query Responsibility Segregation (CQRS)** light pattern. The `ingest` endpoint is optimized for write-heavy telemetry, while the `triage` endpoint serves clinical read requests. In a production environment, the `SentinelEngine` would be replaced by a stream processor like Apache Flink or a dedicated ML service (SageMaker/Vertex AI), and the in-memory `alert_history` would be backed by a time-series database like **TimescaleDB** or **InfluxDB**.

## Setup
1. Install dependencies: `pip install -r requirements.txt`
2. Run the gateway: `python main.py`
3. Access Swagger UI at `http://localhost:8000/docs` to simulate device telemetry.