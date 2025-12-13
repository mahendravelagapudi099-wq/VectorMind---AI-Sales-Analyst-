"""
Alert Agent
Monitors sales data for anomalies and generates alerts
"""

import pandas as pd
import numpy as np
from typing import Dict, List
from sklearn.ensemble import IsolationForest
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class AlertAgent:
    """Automated monitoring and alerting agent"""
    
    def __init__(self, 
                 revenue_drop_threshold: float = 0.15,
                 anomaly_threshold: float = 0.8):
        """
        Initialize Alert Agent
        
        Args:
            revenue_drop_threshold: Percentage drop to trigger alert (0.15 = 15%)
            anomaly_threshold: Anomaly score threshold
        """
        self.revenue_drop_threshold = revenue_drop_threshold
        self.anomaly_threshold = anomaly_threshold
        self.alerts = []
        
    def check_revenue_drop(self, df: pd.DataFrame) -> List[Dict]:
        """
        Detect significant revenue drops
        
        Args:
            df: Sales DataFrame with date and revenue
            
        Returns:
            List of alert dictionaries
        """
        alerts = []
        
        if 'date' not in df.columns or 'revenue' not in df.columns:
            return alerts
        
        df = df.copy()
        df['date'] = pd.to_datetime(df['date'])
        
        # Daily revenue
        daily = df.groupby(df['date'].dt.date)['revenue'].sum()
        
        if len(daily) < 2:
            return alerts
        
        # Compare recent days
        recent_avg = daily.iloc[-7:].mean() if len(daily) >= 7 else daily.iloc[-3:].mean()
        previous_avg = daily.iloc[-14:-7].mean() if len(daily) >= 14 else daily.iloc[:-3].mean()
        
        if previous_avg > 0:
            change = (recent_avg - previous_avg) / previous_avg
            
            if change < -self.revenue_drop_threshold:
                alerts.append({
                    'type': 'revenue_drop',
                    'severity': 'high',
                    'message': f"Revenue dropped by {abs(change)*100:.1f}% in recent period",
                    'details': {
                        'recent_avg': round(recent_avg, 2),
                        'previous_avg': round(previous_avg, 2),
                        'change_pct': round(change * 100, 2)
                    }
                })
        
        return alerts
    
    def check_regional_performance(self, df: pd.DataFrame) -> List[Dict]:
        """
        Detect underperforming regions
        
        Args:
            df: Sales DataFrame
            
        Returns:
            List of alert dictionaries
        """
        alerts = []
        
        if 'region' not in df.columns or 'revenue' not in df.columns:
            return alerts
        
        regional = df.groupby('region')['revenue'].sum()
        avg_revenue = regional.mean()
        
        for region, revenue in regional.items():
            if revenue < avg_revenue * 0.5:  # 50% below average
                alerts.append({
                    'type': 'region_underperformance',
                    'severity': 'medium',
                    'message': f"Region '{region}' is significantly underperforming",
                    'details': {
                        'region': region,
                        'revenue': round(revenue, 2),
                        'avg_revenue': round(avg_revenue, 2)
                    }
                })
        
        return alerts
    
    def detect_anomalies(self, df: pd.DataFrame) -> List[Dict]:
        """
        Detect anomalies using Isolation Forest
        
        Args:
            df: Sales DataFrame
            
        Returns:
            List of alert dictionaries
        """
        alerts = []
        
        if 'revenue' not in df.columns or len(df) < 10:
            return alerts
        
        # Prepare features
        features = df[['revenue']].copy()
        if 'units' in df.columns:
            features['units'] = df['units']
        
        # Train Isolation Forest
        iso_forest = IsolationForest(
            contamination=0.1,
            random_state=42
        )
        
        predictions = iso_forest.fit_predict(features)
        scores = iso_forest.score_samples(features)
        
        # Find anomalies
        anomaly_indices = np.where(predictions == -1)[0]
        
        if len(anomaly_indices) > 0:
            for idx in anomaly_indices[:5]:  # Top 5 anomalies
                score = abs(scores[idx])
                
                if score > self.anomaly_threshold:
                    alerts.append({
                        'type': 'anomaly',
                        'severity': 'medium',
                        'message': f"Unusual transaction detected (anomaly score: {score:.2f})",
                        'details': {
                            'index': int(idx),
                            'revenue': float(df.iloc[idx]['revenue']),
                            'anomaly_score': round(score, 3)
                        }
                    })
        
        return alerts
    
    def check_low_stock_indicators(self, df: pd.DataFrame) -> List[Dict]:
        """
        Detect potential low stock based on declining units
        
        Args:
            df: Sales DataFrame
            
        Returns:
            List of alert dictionaries
        """
        alerts = []
        
        if 'product' not in df.columns or 'units' not in df.columns:
            return alerts
        
        # Recent vs previous units by product
        df = df.copy()
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'])
            df = df.sort_values('date')
            
            midpoint = len(df) // 2
            recent = df.iloc[midpoint:]
            previous = df.iloc[:midpoint]
            
            recent_units = recent.groupby('product')['units'].sum()
            previous_units = previous.groupby('product')['units'].sum()
            
            for product in recent_units.index:
                if product in previous_units.index:
                    change = (recent_units[product] - previous_units[product]) / previous_units[product]
                    
                    if change < -0.3:  # 30% drop
                        alerts.append({
                            'type': 'potential_low_stock',
                            'severity': 'low',
                            'message': f"Product '{product}' shows declining unit sales",
                            'details': {
                                'product': product,
                                'recent_units': int(recent_units[product]),
                                'previous_units': int(previous_units[product]),
                                'change_pct': round(change * 100, 2)
                            }
                        })
        
        return alerts
    
    def run_all_checks(self, df: pd.DataFrame) -> Dict:
        """
        Run all monitoring checks
        
        Args:
            df: Sales DataFrame
            
        Returns:
            Dictionary with all alerts and summary
        """
        all_alerts = []
        
        # Run all checks
        all_alerts.extend(self.check_revenue_drop(df))
        all_alerts.extend(self.check_regional_performance(df))
        all_alerts.extend(self.detect_anomalies(df))
        all_alerts.extend(self.check_low_stock_indicators(df))
        
        # Categorize by severity
        high_severity = [a for a in all_alerts if a['severity'] == 'high']
        medium_severity = [a for a in all_alerts if a['severity'] == 'medium']
        low_severity = [a for a in all_alerts if a['severity'] == 'low']
        
        self.alerts = all_alerts
        
        summary = {
            'total_alerts': len(all_alerts),
            'high_severity': len(high_severity),
            'medium_severity': len(medium_severity),
            'low_severity': len(low_severity),
            'alerts': all_alerts,
            'timestamp': datetime.now().isoformat()
        }
        
        logger.info(f"Alert check complete: {len(all_alerts)} alerts found")
        
        return summary
    
    def get_recommendations(self, alerts: List[Dict]) -> List[str]:
        """
        Generate recommendations based on alerts
        
        Args:
            alerts: List of alert dictionaries
            
        Returns:
            List of recommendation strings
        """
        recommendations = []
        
        for alert in alerts:
            if alert['type'] == 'revenue_drop':
                recommendations.append("Investigate recent revenue decline. Review marketing campaigns and competitive landscape.")
            elif alert['type'] == 'region_underperformance':
                region = alert['details'].get('region', 'Unknown')
                recommendations.append(f"Focus on improving performance in {region} region. Consider targeted promotions.")
            elif alert['type'] == 'anomaly':
                recommendations.append("Review unusual transactions for data quality or fraud detection.")
            elif alert['type'] == 'potential_low_stock':
                product = alert['details'].get('product', 'Unknown')
                recommendations.append(f"Check inventory levels for {product}. Consider restocking.")
        
        return list(set(recommendations))  # Remove duplicates


# Example usage
if __name__ == "__main__":
    # Sample data with anomaly
    sample_data = pd.DataFrame({
        'date': pd.date_range('2024-01-01', periods=50),
        'revenue': np.concatenate([
            np.random.uniform(1000, 2000, 40),
            np.random.uniform(500, 800, 10)  # Revenue drop
        ]),
        'units': np.random.randint(10, 30, 50),
        'region': np.random.choice(['North', 'South', 'East', 'West'], 50),
        'product': np.random.choice(['Product A', 'Product B', 'Product C'], 50),
    })
    
    agent = AlertAgent()
    results = agent.run_all_checks(sample_data)
    
    print(f"Total alerts: {results['total_alerts']}")
    for alert in results['alerts']:
        print(f"- [{alert['severity'].upper()}] {alert['message']}")
    
    recommendations = agent.get_recommendations(results['alerts'])
    print(f"\nRecommendations:")
    for rec in recommendations:
        print(f"• {rec}")
