"""
Tests for Agents
"""

import pytest
import pandas as pd
import numpy as np
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent.parent))

from agents.alert_agent import AlertAgent
from agents.report_agent import ReportAgent


@pytest.fixture
def sample_data():
    """Create sample sales data with anomaly"""
    revenue = np.concatenate([
        np.random.uniform(1500, 2000, 40),
        np.random.uniform(500, 800, 10)  # Revenue drop
    ])
    
    return pd.DataFrame({
        'date': pd.date_range('2024-01-01', periods=50),
        'revenue': revenue,
        'units': np.random.randint(10, 20, 50),
        'region': np.random.choice(['North', 'South', 'East', 'West'], 50),
        'product': np.random.choice(['Product A', 'Product B'], 50),
    })


def test_alert_detection(sample_data):
    """Test alert detection"""
    agent = AlertAgent()
    results = agent.run_all_checks(sample_data)
    
    assert 'total_alerts' in results
    assert 'alerts' in results
    assert isinstance(results['alerts'], list)


def test_revenue_drop_detection(sample_data):
    """Test revenue drop detection"""
    agent = AlertAgent()
    alerts = agent.check_revenue_drop(sample_data)
    
    # Should detect the revenue drop
    assert len(alerts) > 0
    assert alerts[0]['type'] == 'revenue_drop'


def test_recommendations(sample_data):
    """Test recommendation generation"""
    agent = AlertAgent()
    results = agent.run_all_checks(sample_data)
    recommendations = agent.get_recommendations(results['alerts'])
    
    assert isinstance(recommendations, list)


def test_report_generation():
    """Test PDF report generation"""
    agent = ReportAgent()
    
    sample_analytics = {
        'kpis': {
            'total_revenue': 100000,
            'total_units': 1000,
            'total_orders': 500,
            'avg_order_value': 200
        }
    }
    
    sample_forecast = {'7_day': [], '30_day': []}
    sample_insights = "Test insights"
    
    report_path = agent.generate_report(
        sample_analytics,
        sample_forecast,
        sample_insights
    )
    
    assert Path(report_path).exists()
    assert report_path.endswith('.pdf')


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
