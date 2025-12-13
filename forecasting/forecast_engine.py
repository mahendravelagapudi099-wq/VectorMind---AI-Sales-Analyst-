"""
Forecasting Engine
Time-series forecasting using statsmodels and scikit-learn
"""

import pandas as pd
import numpy as np
from typing import Dict, Tuple
import logging
from sklearn.linear_model import LinearRegression
from statsmodels.tsa.holtwinters import ExponentialSmoothing
import warnings

warnings.filterwarnings('ignore')
logger = logging.getLogger(__name__)


class ForecastEngine:
    """Generate sales forecasts using multiple methods"""
    
    def __init__(self, data: pd.DataFrame):
        self.data = data
        self.forecasts = {}
        
    def prepare_time_series(self) -> pd.Series:
        """Prepare daily time series for forecasting"""
        if 'date' not in self.data.columns or 'revenue' not in self.data.columns:
            raise ValueError("Data must contain 'date' and 'revenue' columns")
        
        df = self.data.copy()
        df['date'] = pd.to_datetime(df['date'])
        
        # Aggregate to daily level
        daily = df.groupby(df['date'].dt.date)['revenue'].sum()
        daily.index = pd.to_datetime(daily.index)
        
        return daily
    
    def forecast_linear(self, days: int = 7) -> pd.DataFrame:
        """Simple linear regression forecast"""
        ts = self.prepare_time_series()
        
        # Prepare features
        X = np.arange(len(ts)).reshape(-1, 1)
        y = ts.values
        
        # Train model
        model = LinearRegression()
        model.fit(X, y)
        
        # Forecast
        future_X = np.arange(len(ts), len(ts) + days).reshape(-1, 1)
        predictions = model.predict(future_X)
        
        # Create forecast dataframe
        last_date = ts.index[-1]
        future_dates = pd.date_range(start=last_date + pd.Timedelta(days=1), periods=days)
        
        forecast_df = pd.DataFrame({
            'date': future_dates,
            'forecast': predictions,
            'method': 'linear'
        })
        
        return forecast_df
    
    def forecast_exponential_smoothing(self, days: int = 7) -> pd.DataFrame:
        """Exponential smoothing forecast (Holt-Winters)"""
        try:
            ts = self.prepare_time_series()
            
            # Need at least 2 seasonal periods
            if len(ts) < 14:
                logger.warning("Not enough data for exponential smoothing, using linear instead")
                return self.forecast_linear(days)
            
            # Fit model
            model = ExponentialSmoothing(
                ts,
                seasonal_periods=7,  # Weekly seasonality
                trend='add',
                seasonal='add',
                initialization_method='estimated'
            )
            fitted = model.fit()
            
            # Forecast
            predictions = fitted.forecast(steps=days)
            
            forecast_df = pd.DataFrame({
                'date': predictions.index,
                'forecast': predictions.values,
                'method': 'exponential_smoothing'
            })
            
            return forecast_df
            
        except Exception as e:
            logger.error(f"Exponential smoothing failed: {e}, falling back to linear")
            return self.forecast_linear(days)
    
    def forecast_all(self, days_list: list = [7, 30]) -> Dict:
        """Generate forecasts for multiple horizons"""
        forecasts = {}
        
        for days in days_list:
            try:
                # Use exponential smoothing as primary method
                forecast_df = self.forecast_exponential_smoothing(days)
                forecasts[f'{days}_day'] = forecast_df.to_dict('records')
                
                logger.info(f"Generated {days}-day forecast")
                
            except Exception as e:
                logger.error(f"Forecast failed for {days} days: {e}")
                forecasts[f'{days}_day'] = []
        
        self.forecasts = forecasts
        return forecasts
    
    def get_trend(self) -> str:
        """Determine overall trend direction"""
        ts = self.prepare_time_series()
        
        if len(ts) < 2:
            return "insufficient_data"
        
        # Compare first and last quarter
        quarter_size = max(len(ts) // 4, 1)
        first_quarter = ts.iloc[:quarter_size].mean()
        last_quarter = ts.iloc[-quarter_size:].mean()
        
        change = (last_quarter - first_quarter) / first_quarter * 100
        
        if change > 10:
            return "strong_upward"
        elif change > 2:
            return "upward"
        elif change < -10:
            return "strong_downward"
        elif change < -2:
            return "downward"
        else:
            return "stable"
    
    def detect_seasonality(self) -> Dict:
        """Detect weekly seasonality patterns"""
        if 'date' not in self.data.columns:
            return {}
        
        df = self.data.copy()
        df['date'] = pd.to_datetime(df['date'])
        df['day_of_week'] = df['date'].dt.day_name()
        
        daily_avg = df.groupby('day_of_week')['revenue'].mean()
        
        # Order by weekday
        day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        daily_avg = daily_avg.reindex([d for d in day_order if d in daily_avg.index])
        
        return {
            'by_day': daily_avg.to_dict(),
            'peak_day': daily_avg.idxmax() if len(daily_avg) > 0 else None,
            'low_day': daily_avg.idxmin() if len(daily_avg) > 0 else None,
        }


# Example usage
if __name__ == "__main__":
    # Sample data
    dates = pd.date_range('2024-01-01', periods=90)
    revenue = 1000 + np.cumsum(np.random.randn(90) * 50) + 200 * np.sin(np.arange(90) * 2 * np.pi / 7)
    
    sample_data = pd.DataFrame({
        'date': dates,
        'revenue': revenue,
    })
    
    engine = ForecastEngine(sample_data)
    forecasts = engine.forecast_all([7, 30])
    print(f"Trend: {engine.get_trend()}")
    print(f"Seasonality: {engine.detect_seasonality()}")
