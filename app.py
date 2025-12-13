"""
Main Application Entry Point
Orchestrates all components of VectorMind
"""

import pandas as pd
import logging
from pathlib import Path
from typing import Optional
import json

from data.data_loader import DataLoader
from analytics.analytics_engine import AnalyticsEngine
from forecasting.forecast_engine import ForecastEngine
from rag.rag_pipeline import RAGPipeline
from llm.llm_client import OllamaClient
from agents.report_agent import ReportAgent
from agents.alert_agent import AlertAgent
import config

# Setup logging
logging.basicConfig(
    level=getattr(logging, config.LOGGING_CONFIG['level']),
    format=config.LOGGING_CONFIG['format'],
    handlers=[
        logging.FileHandler(config.LOGGING_CONFIG['file']),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


class VectorMind:
    """Main VectorMind AI Sales Analyst System"""
    
    def __init__(self):
        """Initialize VectorMind system"""
        logger.info("Initializing VectorMind...")
        
        self.data_loader = DataLoader()
        self.rag_pipeline = RAGPipeline(
            embedding_model=config.RAG_CONFIG['embedding_model'],
            persist_directory=str(config.CHROMA_DIR),
            collection_name=config.RAG_CONFIG['collection_name']
        )
        self.llm_client = OllamaClient(
            base_url=config.LLM_CONFIG['base_url'],
            model=config.LLM_CONFIG['model']
        )
        self.report_agent = ReportAgent(reports_dir=str(config.REPORTS_DIR))
        self.alert_agent = AlertAgent(
            revenue_drop_threshold=config.AGENT_CONFIG['alert_threshold']['revenue_drop'],
            anomaly_threshold=config.AGENT_CONFIG['alert_threshold']['anomaly_score']
        )
        
        self.df: Optional[pd.DataFrame] = None
        self.analytics_results = {}
        self.forecast_results = {}
        
        logger.info("✓ VectorMind initialized successfully")
    
    def load_data(self, file_path: str) -> pd.DataFrame:
        """
        Load and normalize sales data
        
        Args:
            file_path: Path to data file
            
        Returns:
            Loaded DataFrame
        """
        logger.info(f"Loading data from {file_path}")
        self.df = self.data_loader.load(file_path)
        
        # Index data in RAG system
        logger.info("Indexing data in RAG system...")
        self.rag_pipeline.index_data(self.df, clear_existing=True)
        
        logger.info(f"✓ Data loaded: {len(self.df)} records")
        return self.df
    
    def analyze(self) -> dict:
        """
        Run complete analytics pipeline
        
        Returns:
            Analytics results
        """
        if self.df is None:
            raise ValueError("No data loaded. Call load_data() first.")
        
        logger.info("Running analytics...")
        
        # Analytics
        engine = AnalyticsEngine(self.df)
        self.analytics_results = engine.compute_all()
        
        # Forecasting
        forecast_engine = ForecastEngine(self.df)
        self.forecast_results = forecast_engine.forecast_all(
            config.ANALYTICS_CONFIG['forecast_days']
        )
        self.forecast_results['trend'] = forecast_engine.get_trend()
        self.forecast_results['seasonality'] = forecast_engine.detect_seasonality()
        
        logger.info("✓ Analytics complete")
        
        return {
            'analytics': self.analytics_results,
            'forecast': self.forecast_results
        }
    
    def generate_insights(self) -> str:
        """
        Generate AI insights using LLM
        
        Returns:
            AI-generated insights
        """
        if not self.analytics_results:
            raise ValueError("No analytics results. Call analyze() first.")
        
        logger.info("Generating AI insights...")
        
        # Check LLM connection
        if not self.llm_client.check_connection():
            logger.warning("Ollama not running. Skipping AI insights.")
            return "AI insights unavailable (Ollama not running)"
        
        insights = self.llm_client.generate_insights(self.analytics_results)
        
        logger.info("✓ AI insights generated")
        return insights
    
    def run_monitoring(self) -> dict:
        """
        Run automated monitoring and alerts
        
        Returns:
            Alert results
        """
        if self.df is None:
            raise ValueError("No data loaded. Call load_data() first.")
        
        logger.info("Running monitoring checks...")
        
        alerts = self.alert_agent.run_all_checks(self.df)
        
        if alerts['total_alerts'] > 0:
            logger.warning(f"⚠️ {alerts['total_alerts']} alerts detected")
        else:
            logger.info("✓ No alerts detected")
        
        return alerts
    
    def generate_report(self, report_type: str = "weekly") -> str:
        """
        Generate automated report
        
        Args:
            report_type: Type of report (daily, weekly, monthly)
            
        Returns:
            Path to generated report
        """
        if not self.analytics_results:
            raise ValueError("No analytics results. Call analyze() first.")
        
        logger.info(f"Generating {report_type} report...")
        
        # Get AI insights
        insights = self.generate_insights()
        
        # Generate report
        report_path = self.report_agent.generate_report(
            analytics_data=self.analytics_results,
            forecast_data=self.forecast_results,
            llm_insights=insights,
            report_type=report_type
        )
        
        logger.info(f"✓ Report generated: {report_path}")
        return report_path
    
    def query(self, question: str) -> str:
        """
        Query the system with natural language
        
        Args:
            question: User question
            
        Returns:
            AI answer
        """
        if self.df is None:
            raise ValueError("No data loaded. Call load_data() first.")
        
        logger.info(f"Processing query: {question}")
        
        # Get RAG context
        context = self.rag_pipeline.get_context_for_llm(question, top_k=5)
        
        # Check LLM connection
        if not self.llm_client.check_connection():
            return "Error: Ollama not running. Start it with: ollama serve"
        
        # Get LLM answer
        answer = self.llm_client.analyze_sales(context, question)
        
        return answer
    
    def run_full_workflow(self, data_file: str) -> dict:
        """
        Run complete end-to-end workflow
        
        Args:
            data_file: Path to data file
            
        Returns:
            Complete results
        """
        logger.info("=" * 60)
        logger.info("STARTING VECTORMIND FULL WORKFLOW")
        logger.info("=" * 60)
        
        # 1. Load data
        self.load_data(data_file)
        
        # 2. Analyze
        results = self.analyze()
        
        # 3. Generate insights
        insights = self.generate_insights()
        results['insights'] = insights
        
        # 4. Run monitoring
        alerts = self.run_monitoring()
        results['alerts'] = alerts
        
        # 5. Generate report
        report_path = self.generate_report()
        results['report_path'] = report_path
        
        logger.info("=" * 60)
        logger.info("WORKFLOW COMPLETE")
        logger.info("=" * 60)
        
        return results


def main():
    """Main entry point"""
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║                                                          ║
    ║              🚀 VectorMind AI Sales Analyst             ║
    ║                                                          ║
    ║         100% Free • 100% Local • 100% Private           ║
    ║                                                          ║
    ╚══════════════════════════════════════════════════════════╝
    """)
    
    # Initialize system
    vm = VectorMind()
    
    # Example: Load sample data
    sample_file = config.DATA_DIR / "sample_sales.csv"
    
    if sample_file.exists():
        print(f"\n📁 Loading data from {sample_file}...")
        results = vm.run_full_workflow(str(sample_file))
        
        print("\n✓ Workflow complete!")
        print(f"  - Total Revenue: ${results['analytics']['kpis']['total_revenue']:,.2f}")
        print(f"  - Alerts: {results['alerts']['total_alerts']}")
        print(f"  - Report: {results['report_path']}")
    else:
        print(f"\n⚠️ No sample data found at {sample_file}")
        print("\nTo use VectorMind:")
        print("  1. Place your sales data in the 'data' folder")
        print("  2. Run: python app.py")
        print("  3. Or launch dashboard: streamlit run dashboard.py")


if __name__ == "__main__":
    main()
