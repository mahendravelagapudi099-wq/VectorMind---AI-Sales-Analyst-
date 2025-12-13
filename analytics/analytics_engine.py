"""
Analytics Engine
Core statistics and KPI calculations
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
import logging

logger = logging.getLogger(__name__)


class AnalyticsEngine:
    """Compute sales KPIs, regional analysis, product analysis, and time-series metrics"""
    
    def __init__(self, data: pd.DataFrame):
        self.data = data
        self.kpis = {}
        self.regional_analysis = {}
        self.product_analysis = {}
        self.time_series = {}
        
    def compute_all(self) -> Dict:
        """Run all analytics and return comprehensive results"""
        self.compute_kpis()
        self.compute_regional_analysis()
        self.compute_product_analysis()
        self.compute_time_series()
        
        return {
            'kpis': self.kpis,
            'regional': self.regional_analysis,
            'products': self.product_analysis,
            'time_series': self.time_series,
        }
    
    def compute_kpis(self) -> Dict:
        """Calculate core sales KPIs"""
        df = self.data
        
        total_revenue = df['revenue'].sum() if 'revenue' in df.columns else 0
        total_units = df['units'].sum() if 'units' in df.columns else 0
        total_orders = len(df)
        avg_order_value = total_revenue / total_orders if total_orders > 0 else 0
        
        self.kpis = {
            'total_revenue': round(total_revenue, 2),
            'total_units': int(total_units),
            'total_orders': total_orders,
            'avg_order_value': round(avg_order_value, 2),
        }
        
        logger.info(f"KPIs computed: {self.kpis}")
        return self.kpis
    
    def compute_regional_analysis(self) -> Dict:
        """Analyze sales by region"""
        if 'region' not in self.data.columns:
            logger.warning("No region column found")
            return {}
        
        df = self.data
        
        regional = df.groupby('region').agg({
            'revenue': 'sum',
            'units': 'sum',
        }).reset_index()
        
        regional['revenue_share'] = (regional['revenue'] / regional['revenue'].sum() * 100).round(2)
        regional = regional.sort_values('revenue', ascending=False)
        
        self.regional_analysis = {
            'by_region': regional.to_dict('records'),
            'top_region': regional.iloc[0]['region'] if len(regional) > 0 else None,
            'top_revenue': regional.iloc[0]['revenue'] if len(regional) > 0 else 0,
        }
        
        return self.regional_analysis
    
    def compute_product_analysis(self) -> Dict:
        """Analyze product performance"""
        if 'product' not in self.data.columns:
            logger.warning("No product column found")
            return {}
        
        df = self.data
        
        products = df.groupby('product').agg({
            'revenue': 'sum',
            'units': 'sum',
        }).reset_index()
        
        products['avg_price'] = (products['revenue'] / products['units']).round(2)
        products = products.sort_values('revenue', ascending=False)
        
        self.product_analysis = {
            'by_product': products.head(10).to_dict('records'),
            'best_seller': products.iloc[0]['product'] if len(products) > 0 else None,
            'best_seller_revenue': products.iloc[0]['revenue'] if len(products) > 0 else 0,
            'total_products': len(products),
        }
        
        return self.product_analysis
    
    def compute_time_series(self) -> Dict:
        """Compute time-series metrics"""
        if 'date' not in self.data.columns:
            logger.warning("No date column found")
            return {}
        
        df = self.data.copy()
        df['date'] = pd.to_datetime(df['date'])
        
        # Daily revenue
        daily = df.groupby(df['date'].dt.date)['revenue'].sum().reset_index()
        daily.columns = ['date', 'revenue']
        
        # Weekly trends
        df['week'] = df['date'].dt.isocalendar().week
        weekly = df.groupby('week')['revenue'].sum().reset_index()
        
        # Month-over-month change
        df['month'] = df['date'].dt.to_period('M')
        monthly = df.groupby('month')['revenue'].sum()
        mom_change = monthly.pct_change().iloc[-1] * 100 if len(monthly) > 1 else 0
        
        self.time_series = {
            'daily_revenue': daily.tail(30).to_dict('records'),
            'weekly_revenue': weekly.to_dict('records'),
            'mom_change': round(mom_change, 2),
            'latest_month_revenue': monthly.iloc[-1] if len(monthly) > 0 else 0,
        }
        
        return self.time_series
    
    def get_insights(self) -> List[str]:
        """Generate text insights from analytics"""
        insights = []
        
        if self.kpis:
            insights.append(f"Total revenue: ${self.kpis['total_revenue']:,.2f}")
            insights.append(f"Average order value: ${self.kpis['avg_order_value']:.2f}")
        
        if self.regional_analysis and 'top_region' in self.regional_analysis:
            insights.append(f"Top performing region: {self.regional_analysis['top_region']}")
        
        if self.product_analysis and 'best_seller' in self.product_analysis:
            insights.append(f"Best selling product: {self.product_analysis['best_seller']}")
        
        if self.time_series and 'mom_change' in self.time_series:
            change = self.time_series['mom_change']
            direction = "increased" if change > 0 else "decreased"
            insights.append(f"Revenue {direction} by {abs(change):.1f}% month-over-month")
        
        return insights


# Example usage
if __name__ == "__main__":
    # Sample data
    sample_data = pd.DataFrame({
        'date': pd.date_range('2024-01-01', periods=100),
        'revenue': np.random.uniform(100, 1000, 100),
        'units': np.random.randint(1, 20, 100),
        'region': np.random.choice(['North', 'South', 'East', 'West'], 100),
        'product': np.random.choice(['Product A', 'Product B', 'Product C'], 100),
    })
    
    engine = AnalyticsEngine(sample_data)
    results = engine.compute_all()
    print(engine.get_insights())
