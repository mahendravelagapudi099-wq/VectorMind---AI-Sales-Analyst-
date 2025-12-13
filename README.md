# VectorMind - AI Sales Analyst 🚀

> **Turn your sales data into actionable strategies instantly.**  
> 100% Free • Local & Private • Powered by RAG + LLMs

![VectorMind Dashboard](assets/dashboard.png)

## 🎥 Demo

### 🖥️ Dashboard Interface

The interface is designed for clarity and ease of use in dark mode.
![Dashboard Screenshot](assets/demo.png)

### 📹 Video Walkthrough

<video width="100%" controls autoplay loop muted>
  <source src="assets/demo.mp4" type="video/mp4">
  Your browser does not support the video tag. <a href="assets/demo.mp4">Download the demo video</a>
</video>

## 📌 Project Overview

VectorMind is an intelligent sales analytics platform designed to bridge the gap between raw data and decision-making. Unlike traditional dashboards that just show charts, VectorMind effectively acts as a **virtual data analyst**—capable of explaining trends, forecasting future sales, and answering "Why?" questions using advanced AI.

### 🔑 Key Features

- **🤖 Ask AI Anything**: Chat with your data using RAG (Retrieval-Augmented Generation). Ask "Why did sales drop on Nov 4?" and get specific, evidence-backed answers.
- **📊 Interactive Dashboard**: Beautiful, dark-mode UI with automated KPI tracking and regional/product analysis.
- **🔮 Smart Forecasting**: Predict future revenue trends (7-day & 30-day) using statistical modeling.
- **📑 One-Click Reporting**: Generate professional PDF reports with executive summaries and visualizations instantly.
- **🔒 100% Private**: Runs locally on your machine. Your data never leaves your control.

### 📄 Sample Output

Check out a sample AI-generated sales report: [Sample_AI_Sales_Report.pdf](docs/samples/Sample_AI_Sales_Report.pdf)

## 🛠️ Tech Stack

- **Frontend**: Streamlit (Python)
- **AI/LLM**: Cohere (or Ollama for local), LangChain
- **Vector DB**: ChromaDB
- **Analytics**: Pandas, NumPy, Scikit-learn, Prophet
- **Visualization**: Plotly Express

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- A generic Sales Data CSV/Excel file

### Sample Data

A sample sales dataset is included in the repository for testing and demonstration purposes:

- **Path**: `data/sales_data.csv`
- **Description**: Pre-formatted sales data with columns for Date, Product, Region, Sales Amount, and other relevant metrics
- **Usage**: Upload this file through the dashboard's file uploader to explore VectorMind's features immediately

### Installation

1. **Clone the repository**

    ```bash
    git clone https://github.com/mahendravelagapudi099-wq/VectorMind---AI-Sales-Analyst-.git
    cd VectorMind
    ```

2. **Install dependencies**

    ```bash
    pip install -r requirements.txt
    ```

3. **Setup Environment**
    Create a `.env` file in the root directory:

    ```env
    COHERE_API_KEY=your_key_here
    ```

4. **Run the App**

    ```bash
    streamlit run app.py
    ```

## 📂 Project Structure

```
VectorMind/
├── assets/              # Images and screenshots
├── data/                # Data loading logic
├── docs/                # Documentation & Reports
├── llm/                 # LLM integration
├── rag/                 # RAG pipeline & vector store
├── reports/             # Generated PDF reports
├── dashboard.py         # Main UI application
├── requirements.txt     # Python dependencies
└── README.md            # You are here
```

## 📄 License

Distributed under the MIT License. See `LICENSE` for more information.

---

## 👤 Author

<div align="center">

### **Velagapudi Mahendra**

*AI & Data Analytics Enthusiast*

[![LinkedIn](https://img.shields.io/badge/LinkedIn-0077B5?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/velagapudi-mahendra-543481353)
[![GitHub](https://img.shields.io/badge/GitHub-100000?style=for-the-badge&logo=github&logoColor=white)](https://github.com/mahendravelagapudi099-wq)

---

</div>
