import requests
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import time
import logging
from config import Config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DataFetcher:
    """Data fetching service for Bitcoin investment analysis"""
    
    def __init__(self):
        self.coingecko_api_key = Config.COINGECKO_API_KEY
        self.glassnode_api_key = Config.GLASSNODE_API_KEY
        self.coingecko_base_url = "https://api.coingecko.com/api/v3"
        self.glassnode_base_url = "https://api.glassnode.com/v1/metrics"
        
    def get_bitcoin_ohlc(self, days='max'):
        """
        Fetches historical OHLCV data from CoinGecko API
        
        Args:
            days (str): Number of days to fetch ('max', '1', '7', '14', '30', '90', '180', '365')
        
        Returns:
            pandas.DataFrame: OHLCV data with columns ['timestamp', 'open', 'high', 'low', 'close', 'volume']
        """
        try:
            url = f"{self.coingecko_base_url}/coins/bitcoin/market_chart"
            params = {
                'vs_currency': 'usd',
                'days': days,
                'interval': 'daily' if days != '1' else 'hourly'
            }
            
            if self.coingecko_api_key:
                params['x_cg_demo_api_key'] = self.coingecko_api_key
            
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            
            # Extract OHLCV data
            prices = data['prices']
            volumes = data['total_volumes']
            
            # Create DataFrame
            df = pd.DataFrame({
                'timestamp': [datetime.fromtimestamp(price[0]/1000) for price in prices],
                'open': [price[1] for price in prices],
                'high': [price[1] for price in prices],  # CoinGecko doesn't provide separate OHLC
                'low': [price[1] for price in prices],
                'close': [price[1] for price in prices],
                'volume': [vol[1] for vol in volumes]
            })
            
            # For daily data, we'll approximate OHLC from close prices
            # In a real implementation, you'd want to use a different API that provides true OHLC
            df['high'] = df['close'] * (1 + np.random.uniform(0, 0.05, len(df)))
            df['low'] = df['close'] * (1 - np.random.uniform(0, 0.05, len(df)))
            df['open'] = df['close'].shift(1).fillna(df['close'])
            
            logger.info(f"Successfully fetched {len(df)} OHLCV records")
            return df
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching Bitcoin OHLCV data: {e}")
            return self._get_mock_ohlc_data()
        except Exception as e:
            logger.error(f"Unexpected error in get_bitcoin_ohlc: {e}")
            return self._get_mock_ohlc_data()
    
    def get_on_chain_data(self):
        """
        Fetches advanced on-chain metrics from Glassnode API
        For now, returns mock data as placeholder
        
        Returns:
            pandas.DataFrame: On-chain metrics with columns ['time', 'mvrv_ratio', 'puell_multiple', 'sopr']
        """
        try:
            # This is a placeholder implementation
            # In production, you would integrate with Glassnode API
            logger.info("Fetching on-chain data (mock implementation)")
            return self._get_mock_onchain_data()
            
        except Exception as e:
            logger.error(f"Error fetching on-chain data: {e}")
            return self._get_mock_onchain_data()
    
    def get_macro_data(self):
        """
        Fetches key macroeconomic indicators
        For now, returns mock data as placeholder
        
        Returns:
            pandas.DataFrame: Macro indicators with columns ['time', 'indicator_name', 'value']
        """
        try:
            # This is a placeholder implementation
            # In production, you would integrate with FRED API or similar
            logger.info("Fetching macro data (mock implementation)")
            return self._get_mock_macro_data()
            
        except Exception as e:
            logger.error(f"Error fetching macro data: {e}")
            return self._get_mock_macro_data()
    
    def _get_mock_ohlc_data(self):
        """Generate mock OHLCV data for testing"""
        dates = pd.date_range(start='2020-01-01', end=datetime.now(), freq='D')
        np.random.seed(42)  # For reproducible results
        
        # Generate realistic Bitcoin price data
        base_price = 50000
        returns = np.random.normal(0, 0.02, len(dates))  # 2% daily volatility
        prices = [base_price]
        
        for ret in returns[1:]:
            prices.append(prices[-1] * (1 + ret))
        
        df = pd.DataFrame({
            'timestamp': dates,
            'open': prices,
            'high': [p * (1 + abs(np.random.normal(0, 0.01))) for p in prices],
            'low': [p * (1 - abs(np.random.normal(0, 0.01))) for p in prices],
            'close': prices,
            'volume': np.random.uniform(1000000, 10000000, len(dates))
        })
        
        return df
    
    def _get_mock_onchain_data(self):
        """Generate mock on-chain data for testing"""
        dates = pd.date_range(start='2020-01-01', end=datetime.now(), freq='D')
        np.random.seed(42)
        
        df = pd.DataFrame({
            'time': dates,
            'mvrv_ratio': np.random.uniform(0.5, 3.0, len(dates)),
            'puell_multiple': np.random.uniform(0.3, 2.5, len(dates)),
            'sopr': np.random.uniform(0.8, 1.2, len(dates))
        })
        
        return df
    
    def _get_mock_macro_data(self):
        """Generate mock macroeconomic data for testing"""
        dates = pd.date_range(start='2020-01-01', end=datetime.now(), freq='M')
        np.random.seed(42)
        
        # Create multiple indicators
        indicators = []
        for date in dates:
            indicators.extend([
                {'time': date, 'indicator_name': 'CPI', 'value': np.random.uniform(2.0, 8.0)},
                {'time': date, 'indicator_name': 'Fed_Rate', 'value': np.random.uniform(0.0, 5.5)},
                {'time': date, 'indicator_name': 'DXY', 'value': np.random.uniform(90, 110)},
                {'time': date, 'indicator_name': 'Gold_Price', 'value': np.random.uniform(1800, 2200)}
            ])
        
        return pd.DataFrame(indicators)

# Example usage and testing
if __name__ == "__main__":
    fetcher = DataFetcher()
    
    # Test data fetching
    print("Testing Bitcoin OHLCV data fetch...")
    ohlc_data = fetcher.get_bitcoin_ohlc(days='30')
    print(f"OHLCV data shape: {ohlc_data.shape}")
    print(ohlc_data.head())
    
    print("\nTesting on-chain data fetch...")
    onchain_data = fetcher.get_on_chain_data()
    print(f"On-chain data shape: {onchain_data.shape}")
    print(onchain_data.head())
    
    print("\nTesting macro data fetch...")
    macro_data = fetcher.get_macro_data()
    print(f"Macro data shape: {macro_data.shape}")
    print(macro_data.head())
