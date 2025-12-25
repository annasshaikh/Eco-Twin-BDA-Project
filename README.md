

# 🏢 EcoTwin Enterprise: Digital Twin & Energy Analytics Platform

![Status](https://img.shields.io/badge/Status-Production%20Ready-success)
![Docker](https://img.shields.io/badge/Docker-Containerized-blue)
![Spark](https://img.shields.io/badge/Apache%20Spark-Structured%20Streaming-orange)
![AI](https://img.shields.io/badge/AI-Google%20Gemini-purple)

**EcoTwin Enterprise** is an industrial-grade **Digital Twin platform** designed for real-time building telemetry, energy optimization, and automated facility management. It integrates high-throughput IoT simulation with a modern big data stack to provide actionable insights, automated billing, and AI-driven maintenance recommendations.

---

## 👥 Project Team

This project was designed and implemented by the Big Data Analytics team:

*   **Annas Shaikh (Me)**
*   **Umair**

---

## 🏗️ System Architecture

The project is built on a distributed microservices architecture, containerized with Docker, and orchestrated to handle both real-time streams and batch processing.

### High-Level Data Flow
1.  **Ingestion:** IoT Producers generate 70+ metrics/sec per building (Physics-based simulation).
2.  **Streaming:** Kafka buffers data; Spark Structured Streaming processes micro-batches.
3.  **Enrichment:** Spark performs a "Hot-Reload" join with CSV metadata to allow dynamic updates without restarting the pipeline.
4.  **Storage:**
    *   **Hot (Real-time):** Redis (Snapshot caching).
    *   **Warm (History):** MongoDB (Persistent telemetry).
    *   **Cold (Archive):** Hadoop HDFS (Long-term Parquet storage).
5.  **Intelligence:** FastAPI service wraps Google Gemini (Gemma-3-27b) for natural language queries.
6.  **Presentation:** Streamlit dashboard for real-time monitoring and reporting.



---

## 🛠️ Technology Stack


| Category | Technology | Version | Usage |
| :--- | :--- | :--- | :--- |
| **Streaming** | **Apache Kafka** | 7.5.0 | Message Broker for high-frequency IoT streams |
| | **Zookeeper** | 7.5.0 | Cluster coordination and management |
| **Processing** | **Apache Spark** | 3.4.1 | Distributed micro-batch processing engine |
| | **PySpark** | 3.5.0 | Python interface for Structured Streaming |
| **Ingestion/CI** | **GitHub Actions**| Cloud | Automated daily API data fetching workflow |
| | **AWS S3** | Cloud | Object storage for environmental context CSVs |
| **Orchestration** | **Apache Airflow** | 2.7.1 | Scheduling billing DAGs and HDFS archival policies |
| **Databases** | **MongoDB** | 4.4.18 | Hot storage for enriched, persistent telemetry |
| | **Redis** | Alpine (Latest) | In-memory caching for sub-second dashboard updates |
| **Big Data Storage**| **Hadoop HDFS** | 3.2.1 (BDE 2.0)| Cold storage for long-term Parquet archives |
| **Backend/AI** | **FastAPI** | Latest | REST API wrapper for the Intelligence Layer |
| | **Google Gemini** | Gemma-3-27b-it | LLM for natural language facility analysis |
| **Frontend** | **Streamlit** | ≥ 1.27.0 | Real-time interactive web dashboard |
| | **Plotly** | Latest | Interactive data visualization library |
| **Web Server** | **Nginx** | Alpine | Static file server for the Data Lake (Reports) |
| **DevOps** | **Docker** | Latest | Container runtime environment |
| | **Docker Compose**| v3.8 | Multi-container service orchestration |
---

## 🚀 Setup & Installation Guide

### 1. Prerequisites
Ensure you have the following installed on your machine:
*   **Docker Desktop** (with Docker Compose)
*   **Python 3.9+** (for running local producers)
*   **Git**

### 2. Clone the Repository
```bash
git clone https://github.com/your-username/ecotwin-enterprise.git
cd ecotwin-enterprise
```

### 3. Environment Configuration
Create a `.env` file in the root directory. You will need API keys for the external data sources and the AI service.

```env
# AWS Credentials (Optional - for S3 backups)
AWS_ACCESS_KEY_ID=your_aws_key
AWS_SECRET_ACCESS_KEY=your_aws_secret
AWS_DEFAULT_REGION=us-east-1


# External Data APIs (Optional - for raw_data.py)
EIA_API_KEY=your_eia_key

# AI Service - Google Gemini
GEMINI_API_KEY=your_google_gemini_key
```

### AI Service Configuration
To enable the **EcoBot AI Assistant**, you must provide a valid Google Gemini API key. The AI service uses this key to analyze building telemetry data and provide natural language insights. Follow these steps:

1. Obtain a Google Gemini API key from [Google AI Studio](https://aistudio.google.com/app/apikey).
2. Add `GEMINI_API_KEY=your_google_gemini_key` to your `.env` file (as shown above).
3. The Docker containers will automatically load this key from the `.env` file during startup.
4. You can also set the key directly in `docker-compose.yml` under the `ai_service` environment variables if preferred.
5. Verify the connection in the Streamlit Dashboard under **EcoBot AI Assistant** page—it should display a success message on startup.

Without a valid Gemini API key, the AI Assistant features will be unavailable, but the rest of the platform will function normally.

### 4. Create Local Python Virtual Environment (For Producers)
While the core infrastructure runs in Docker, the IoT producers (simulators) run locally to simulate external devices pushing data to the cluster.

```bash
# Create venv
python -m venv venv

# Activate venv
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

---

## ⚡ How to Run the Platform

Follow these steps in order to bring the system online.

### Step 1: Launch Infrastructure
Start the Docker containers (Kafka, Spark, Mongo, Redis, Airflow, HDFS, etc.).

```bash
docker-compose up -d --build
```
*Wait approximately 30-60 seconds for all services (especially Kafka and Hadoop NameNode) to initialize.*

### Step 2: Initialize Airflow (First Run Only)
If this is your first time running the project, you need to create the admin user for Airflow.
*Note: The `docker-compose` command for Airflow usually handles initialization, but if you cannot log in:*

```bash
# Check airflow logs to see if init completed
docker logs airflow-1
```
*Credentials are set to `admin` / `admin` in the `docker-compose.yml`.*

### Step 3: Submit the Spark Streaming Job
Submit the PySpark application to the Spark Master container. This connects to Kafka and begins listening for data.

```bash
sudo docker exec -it spark-master /opt/bitnami/spark/bin/spark-submit \
  --master spark://spark-master:7077 \
  --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.4.1,org.mongodb.spark:mongo-spark-connector_2.12:10.2.1 \
  /opt/bitnami/spark/realtime/spark_processor.py
```
*You should see logs indicating "Hot Refresh Engine Online".*

### Step 4: Start IoT Simulation (Producers)
In your local terminal (with the virtual environment activated), run the producers. This will start sending fake telemetry data to Kafka.

```bash
python realtime/producers.py
```
*You will see logs like `[Building-A-HQ] Successfully connected to Kafka`.*

### Step 5: Access the Interfaces
The platform exposes several web interfaces:

*   **📊 Main Dashboard:** [http://localhost:8501](http://localhost:8501)
*   **🌪️ Airflow UI:** [http://localhost:8080](http://localhost:8080) *(User: admin, Pass: admin)*
*   **📂 Data Lake Reports:** [http://localhost:9001](http://localhost:9001)
*   **🐘 Hadoop NameNode:** [http://localhost:9870](http://localhost:9870)
*   **🍃 Mongo Express:** [http://localhost:8081](http://localhost:8081)
*   **⚡ Spark Master UI:** [http://localhost:8082](http://localhost:8082)

---

## 📖 Operational Guide

### 1. Using the AI Assistant
1.  Navigate to the **EcoBot AI Assistant** page in the Streamlit Dashboard.
2.  Select a building context (e.g., "Building-A-HQ") and Data Mode (Live vs History).
3.  Ask questions like:
    *   *"Why is energy consumption high right now?"*
    *   *"Analyze the temperature trends for the last 4 hours."*

### 2. Updating Building Metadata (Hot-Reload)
1.  Go to the **Building Manager** page in the Dashboard.
2.  Edit the Square Footage or Manager Name for a building.
3.  Click **Save**.
4.  *Result:* The Spark Streaming job (Step 3) will automatically pick up this change in the next 5-second micro-batch without restarting the code.

### 3. Generating Bills
1.  Open the **Airflow UI** (`localhost:8080`).
2.  Enable the `ecotwin_daily_billing` DAG.
3.  Trigger it manually or wait for the schedule.
4.  View the generated report in the **Billing & Reports** page on the Dashboard.

---

## 📂 Project Structure

```
EcoTwin-Enterprise/
├── airflow_dags/           # Airflow DAGs for billing and archival
│   ├── daily_report.py
│   └── hdfs_archiver.py
├── realtime/               # Core application logic
│   ├── data/               # CSV metadata and logs
│   ├── pages/              # Streamlit multipage files
│   ├── ai_service.py       # FastAPI Wrapper for Gemini
│   ├── producers.py        # IoT Simulation script
│   ├── spark_processor.py  # Spark Structured Streaming job
│   └── web_dashboard.py    # Main Streamlit Entry point
├── docker-compose.yml      # Infrastructure definition
├── Dockerfile.airflow      # Custom Airflow image
├── Dockerfile.spark        # Custom Spark image
├── Dockerfile.ai           # AI Service image
├── requirements.txt        # Python dependencies
└── README.md               # Documentation
```

---

## ⚠️ Troubleshooting

*   **Kafka Connection Failed:** Ensure all Docker containers are running (`docker-compose ps`). If Kafka exits with code 137, increase Docker memory allocation.
*   **Spark Job Fails:** Check if the MongoDB container is healthy. Spark needs Mongo to write the stream.
*   **AI Service Error:** Verify your `GEMINI_API_KEY` in the `docker-compose.yaml` file or `docker-compose.yml` is valid.