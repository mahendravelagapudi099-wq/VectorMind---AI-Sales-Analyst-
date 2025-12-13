# Project Overview & Impact

## 🎯 Business Problem

In the modern retail landscape, small to mid-sized businesses (SMBs) struggle to extract meaningful insights from their transaction data. While they have access to Excel sheets and basic charts, they lack:

1. **Context**: Knowing *why* sales changed, not just *that* they changed.
2. **Foresight**: Ability to predict inventory needs based on future trends.
3. **Accessibility**: A simple way to ask questions without knowing SQL or Python.

**VectorMind solves this** by democratizing access to high-end data analytics through a conversational AI interface.

The system operates on standard retail transaction data.

- **Input**: CSV/Excel files containing `Date`, `Product`, `Region`, `Revenue`, `Quantity`.
- **Volume**: Capable of handling thousands of transaction records locally using efficient vector indexing.
- **Granularity**: Daily transaction level for precise trend analysis.

## 🧠 Analysis & Methodology

1. **Descriptive Analytics**: Aggregates KPIs, regional performance, and product mix using Pandas.
2. **Predictive Analytics**: Uses time-series forecasting (Prophet/Holt-Winters logic) to project future revenue.
    - *Embedding*: Converts transaction rows into vector embeddings (ChromaDB).
    - *Retrieval*: Fetches relevant data based on user queries (e.g., "North region performance").
    - *Context Injection*: Augments the LLM prompt with specific daily records to answer granular "Why" questions.

## 💡 Key Insights & Impact

- **Reduced Analysis Time**: exploring data takes seconds via chat instead of hours in Excel.
- **Proactive Decision Making**: Alerts for "Low Inventory" or "Revenue Drops" allow managers to react before it's too late.
- **Professional Communication**: Automated PDF reports standardize how teams communicate progress to stakeholders.

---

## 🏗️ Project Architecture

### System Architecture

![Architecture Diagram](docs/Architecture.png)

The system follows an 8-layer architecture:

1. **Data Layer** → 2. **Analytics** → 3. **Forecasting** → 4. **RAG (Vector Store)** → 5. **LLM** → 6. **Agents** → 7. **Dashboard** → 8. **Reports**

### Database Schema

![ER Diagram](docs/ER_Diagram.png)

---

## 📂 Detailed Folder Structure

### 🗂️ `/agents/` - Intelligent Automation Layer

Contains AI agents that perform autonomous tasks:

| File | Purpose |
|------|---------|
| `alert_agent.py` | Monitors KPIs and generates smart alerts (e.g., revenue drops, low inventory warnings) |
| `report_agent.py` | Generates professional PDF reports with executive summaries, charts, and forecasts |

**Key Features:**

- Automated anomaly detection
- Context-aware alert generation
- Multi-format report generation (PDF with embedded visualizations)

---

### 📊 `/analytics/` - Data Processing Engine

Core analytics and KPI calculation:

| File | Purpose |
|------|---------|
| `analytics_engine.py` | Computes KPIs (total revenue, top products, regional performance), aggregates metrics, and performs descriptive analytics |

**Capabilities:**

- Revenue trend analysis
- Product performance ranking
- Regional sales breakdown
- Time-series aggregation

---

### 🔮 `/forecasting/` - Predictive Analytics

Time-series forecasting for future revenue prediction:

| File | Purpose |
|------|---------|
| `forecast_engine.py` | Implements statistical forecasting models (Holt-Winters, moving averages) for 7-day and 30-day revenue predictions |

**Methods:**

- Exponential smoothing
- Trend detection
- Seasonality handling

---

### 🧠 `/llm/` - Language Model Integration

Connects to AI language models:

| File | Purpose |
|------|---------|
| `llm_client.py` | Manages API connections to Cohere/Ollama, handles prompt engineering, and processes LLM responses |

**Features:**

- Multi-provider support (Cohere, Ollama)
- Streaming responses
- Context window management
- Error handling and retries

---

### 🔍 `/rag/` - Retrieval-Augmented Generation

Vector database and semantic search:

| File | Purpose |
|------|---------|
| `embedder.py` | Converts transaction data into vector embeddings for semantic search |
| `vector_store.py` | Manages ChromaDB vector database operations (insert, query, delete) |
| `rag_pipeline.py` | Orchestrates the RAG workflow: query → retrieve → augment → generate |

**RAG Workflow:**

1. **Embed**: Convert user questions into vectors
2. **Retrieve**: Find similar transactions from ChromaDB
3. **Augment**: Inject relevant data into LLM context
4. **Generate**: Produce data-grounded answers

---

### 💾 `/data/` - Data Management

Handles data loading and validation:

| File | Purpose |
|------|---------|
| `data_loader.py` | Loads CSV/Excel files, validates schema, cleans data, and prepares it for analytics |
| `sales_data.csv` | Sample sales dataset with columns: Date, Product, Region, Revenue, Quantity |

**Data Pipeline:**

- File format detection (CSV/Excel)
- Schema validation
- Missing value handling
- Date parsing and normalization

---

### 🧪 `/tests/` - Quality Assurance

Unit tests for core components:

| File | Purpose |
|------|---------|
| `test_data_loader.py` | Tests data loading, validation, and error handling |
| `test_rag.py` | Tests vector embeddings, retrieval accuracy, and RAG pipeline |
| `test_agents.py` | Tests alert generation and report creation logic |

**Testing Coverage:**

- Data validation
- RAG retrieval accuracy
- Agent output quality

---

### 📄 `/docs/` - Documentation & Assets

Project documentation and visual assets:

| File/Folder | Purpose |
|-------------|---------|
| `Architecture.png` | System architecture diagram (8-layer flow) |
| `ER_Diagram.png` | Entity-Relationship diagram for data model |
| `Problem_Statement.pdf` | Detailed problem definition and project scope |
| `Project_Report.pdf` | Comprehensive project report with methodology and results |
| `samples/Sample_AI_Sales_Report.pdf` | Example of AI-generated sales report output |

---

### 📱 `/pages/` - Multi-Page Dashboard

Streamlit multi-page application:

| File | Purpose |
|------|---------|
| `1_User_Guide.py` | Interactive user guide with step-by-step instructions on how to use VectorMind |

---

### 📊 `/reports/` - Generated Outputs

Auto-generated PDF reports stored here:

- Weekly sales reports with KPIs
- Executive summaries
- Forecast visualizations
- Alert summaries

---

## 🔑 Key Application Files

### Core Application Files

| File | Purpose |
|------|---------|
| `app.py` | **Main entry point** - Initializes the system, loads data, sets up RAG pipeline, and coordinates all components |
| `dashboard.py` | **Streamlit UI** - Interactive dashboard with KPI cards, charts, "Ask AI Anything" chat, alerts, and report generation |
| `config.py` | **Configuration management** - Stores API keys, model settings, file paths, and system parameters |
| `requirements.txt` | **Dependencies** - Lists all Python packages needed (streamlit, pandas, chromadb, cohere, etc.) |

### Supporting Files

| File | Purpose |
|------|---------|
| `README.md` | Quick start guide and project overview |
| `PROJECT_OVERVIEW.md` | This file - detailed project documentation |
| `LICENSE` | MIT License for open-source distribution |
| `.gitignore` | Specifies files to exclude from version control |

---

## 📚 Documentation References

- **Architecture Diagram**: [docs/Architecture.png](docs/Architecture.png)
- **ER Diagram**: [docs/ER_Diagram.png](docs/ER_Diagram.png)
- **Problem Statement**: [docs/Problem_Statement.pdf](docs/Problem_Statement.pdf)
- **Project Report**: [docs/Project_Report.pdf](docs/Project_Report.pdf)
- **Sample Output**: [docs/samples/Sample_AI_Sales_Report.pdf](docs/samples/Sample_AI_Sales_Report.pdf)

---

## 🏆 Conclusion

VectorMind isn't just a dashboard; it's an **AI-powered teammate**. By combining rigorous statistical methods with the flexibility of Large Language Models, it delivers a tool that is both powerful for analysts and accessible for business owners.
