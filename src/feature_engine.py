import pandas as pd
import numpy as np
import ta
from datetime import datetime, timedelta
import logging
from database.db_manager import DatabaseManager

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FeatureEngine:
    """Feature engineering engine for Bitcoin investment analysis"""
    
    def __init__(self):
        self.db_manager = DatabaseManager()
        
    def create_features_from_db(self, db_connection=None):
        """
        Create comprehensive features from database data
        
        Args:
            db_connection: Optional database connection (uses default if None)
        
        Returns:
            pandas.DataFrame: Feature-rich dataset with technical indicators
        """
        try:
            logger.info("Starting feature engineering process...")
            
            # Get OHLCV data
            ohlc_data = self.db_manager.get_latest_ohlcv_data(limit=1000)
            if ohlc_data is None or ohlc_data.empty:
                logger.error("No OHLCV data available for feature engineering")
                return None
            
            # Sort by timestamp
            ohlc_data = ohlc_data.sort_values('timestamp').reset_index(drop=True)
            
            # Create technical indicators
            features_df = self._calculate_technical_indicators(ohlc_data)
            
            # Add on-chain features
            features_df = self._add_onchain_features(features_df)
            
            # Add macro features
            features_df = self._add_macro_features(features_df)
            
            # Add derived features
            features_df = self._add_derived_features(features_df)
            
            # Clean and validate features
            features_df = self._clean_features(features_df)
            
            logger.info(f"Feature engineering completed. Created {len(features_df.columns)} features for {len(features_df)} records")
            return features_df
            
        except Exception as e:
            logger.error(f"Error in feature engineering: {e}")
            return None
    
    def _calculate_technical_indicators(self, df):
        """Calculate technical indicators using the ta library"""
        try:
            features_df = df.copy()
            
            # Ensure we have enough data for calculations
            if len(features_df) < 200:
                logger.warning("Insufficient data for some technical indicators")
            
            # Simple Moving Averages
            features_df['sma_50'] = ta.trend.sma_indicator(features_df['close'], window=50)
            features_df['sma_200'] = ta.trend.sma_indicator(features_df['close'], window=200)
            
            # Exponential Moving Averages
            features_df['ema_12'] = ta.trend.ema_indicator(features_df['close'], window=12)
            features_df['ema_26'] = ta.trend.ema_indicator(features_df['close'], window=26)
            
            # RSI (Relative Strength Index)
            features_df['rsi_14'] = ta.momentum.rsi(features_df['close'], window=14)
            features_df['rsi_21'] = ta.momentum.rsi(features_df['close'], window=21)
            
            # MACD (Moving Average Convergence Divergence)
            macd = ta.trend.MACD(features_df['close'])
            features_df['macd'] = macd.macd()
            features_df['macd_signal'] = macd.macd_signal()
            features_df['macd_histogram'] = macd.macd_diff()
            
            # Bollinger Bands
            bb = ta.volatility.BollingerBands(features_df['close'], window=20, window_dev=2)
            features_df['bb_upper'] = bb.bollinger_hband()
            features_df['bb_middle'] = bb.bollinger_mavg()
            features_df['bb_lower'] = bb.bollinger_lband()
            features_df['bb_width'] = (features_df['bb_upper'] - features_df['bb_lower']) / features_df['bb_middle']
            features_df['bb_position'] = (features_df['close'] - features_df['bb_lower']) / (features_df['bb_upper'] - features_df['bb_lower'])
            
            # Stochastic Oscillator
            stoch = ta.momentum.StochasticOscillator(features_df['high'], features_df['low'], features_df['close'])
            features_df['stoch_k'] = stoch.stoch()
            features_df['stoch_d'] = stoch.stoch_signal()
            
            # Williams %R
            features_df['williams_r'] = ta.momentum.williams_r(features_df['high'], features_df['low'], features_df['close'])
            
            # Average True Range (ATR)
            features_df['atr'] = ta.volatility.average_true_range(features_df['high'], features_df['low'], features_df['close'])
            
            # Commodity Channel Index (CCI)
            features_df['cci'] = ta.trend.cci(features_df['high'], features_df['low'], features_df['close'])
            
            # Volume indicators
            features_df['volume_sma'] = ta.volume.volume_sma(features_df['close'], features_df['volume'])
            features_df['volume_ratio'] = features_df['volume'] / features_df['volume_sma']
            
            # Price change indicators
            features_df['price_change_1d'] = features_df['close'].pct_change(1)
            features_df['price_change_7d'] = features_df['close'].pct_change(7)
            features_df['price_change_30d'] = features_df['close'].pct_change(30)
            
            # Volatility indicators
            features_df['volatility_7d'] = features_df['price_change_1d'].rolling(window=7).std()
            features_df['volatility_30d'] = features_df['price_change_1d'].rolling(window=30).std()
            
            logger.info("Technical indicators calculated successfully")
            return features_df
            
        except Exception as e:
            logger.error(f"Error calculating technical indicators: {e}")
            return df
    
    def _add_onchain_features(self, df):
        """Add on-chain metrics as features"""
        try:
            # Get on-chain data
            onchain_data = self.db_manager.get_latest_onchain_data(limit=1000)
            if onchain_data is None or onchain_data.empty:
                logger.warning("No on-chain data available")
                return df
            
            # Merge on-chain data with main dataframe
            onchain_data = onchain_data.sort_values('time').reset_index(drop=True)
            
            # Merge based on closest timestamp
            df['onchain_mvrv'] = np.nan
            df['onchain_puell'] = np.nan
            df['onchain_sopr'] = np.nan
            
            for idx, row in df.iterrows():
                # Find closest on-chain data point
                time_diff = abs((onchain_data['time'] - row['timestamp']).dt.total_seconds())
                closest_idx = time_diff.idxmin()
                
                if time_diff.iloc[closest_idx] < 86400:  # Within 24 hours
                    df.at[idx, 'onchain_mvrv'] = onchain_data.iloc[closest_idx]['mvrv_ratio']
                    df.at[idx, 'onchain_puell'] = onchain_data.iloc[closest_idx]['puell_multiple']
                    df.at[idx, 'onchain_sopr'] = onchain_data.iloc[closest_idx]['sopr']
            
            logger.info("On-chain features added successfully")
            return df
            
        except Exception as e:
            logger.error(f"Error adding on-chain features: {e}")
            return df
    
    def _add_macro_features(self, df):
        """Add macroeconomic indicators as features"""
        try:
            # Get macro data
            macro_data = self.db_manager.get_latest_macro_data(limit=1000)
            if macro_data is None or macro_data.empty:
                logger.warning("No macro data available")
                return df
            
            # Pivot macro data to have indicators as columns
            macro_pivot = macro_data.pivot(index='time', columns='indicator_name', values='value')
            macro_pivot.columns = [f'macro_{col.lower()}' for col in macro_pivot.columns]
            
            # Merge macro data with main dataframe
            df['macro_cpi'] = np.nan
            df['macro_fed_rate'] = np.nan
            df['macro_dxy'] = np.nan
            df['macro_gold'] = np.nan
            
            for idx, row in df.iterrows():
                # Find closest macro data point
                time_diff = abs((macro_pivot.index - row['timestamp']).total_seconds())
                closest_idx = time_diff.argmin()
                
                if time_diff.iloc[closest_idx] < 2592000:  # Within 30 days
                    closest_data = macro_pivot.iloc[closest_idx]
                    df.at[idx, 'macro_cpi'] = closest_data.get('macro_cpi', np.nan)
                    df.at[idx, 'macro_fed_rate'] = closest_data.get('macro_fed_rate', np.nan)
                    df.at[idx, 'macro_dxy'] = closest_data.get('macro_dxy', np.nan)
                    df.at[idx, 'macro_gold'] = closest_data.get('macro_gold', np.nan)
            
            logger.info("Macro features added successfully")
            return df
            
        except Exception as e:
            logger.error(f"Error adding macro features: {e}")
            return df
    
    def _add_derived_features(self, df):
        """Add derived features and patterns"""
        try:
            # Golden Cross and Death Cross
            df['golden_cross'] = (df['sma_50'] > df['sma_200']).astype(int)
            df['death_cross'] = (df['sma_50'] < df['sma_200']).astype(int)
            
            # RSI conditions
            df['rsi_oversold'] = (df['rsi_14'] < 30).astype(int)
            df['rsi_overbought'] = (df['rsi_14'] > 70).astype(int)
            
            # MACD signals
            df['macd_bullish'] = (df['macd'] > df['macd_signal']).astype(int)
            df['macd_bearish'] = (df['macd'] < df['macd_signal']).astype(int)
            
            # Bollinger Band positions
            df['bb_squeeze'] = (df['bb_width'] < df['bb_width'].rolling(20).mean() * 0.5).astype(int)
            df['bb_breakout_upper'] = (df['close'] > df['bb_upper']).astype(int)
            df['bb_breakout_lower'] = (df['close'] < df['bb_lower']).astype(int)
            
            # Volume patterns
            df['high_volume'] = (df['volume_ratio'] > 1.5).astype(int)
            df['low_volume'] = (df['volume_ratio'] < 0.5).astype(int)
            
            # Price momentum
            df['momentum_positive'] = (df['price_change_7d'] > 0).astype(int)
            df['momentum_strong'] = (df['price_change_7d'] > 0.1).astype(int)
            
            # Volatility regimes
            df['high_volatility'] = (df['volatility_7d'] > df['volatility_30d']).astype(int)
            df['low_volatility'] = (df['volatility_7d'] < df['volatility_30d'] * 0.5).astype(int)
            
            # On-chain signals
            df['mvrv_undervalued'] = (df['onchain_mvrv'] < 1).astype(int)
            df['mvrv_overvalued'] = (df['onchain_mvrv'] > 3).astype(int)
            df['sopr_profitable'] = (df['onchain_sopr'] > 1).astype(int)
            
            # Time-based features
            df['day_of_week'] = df['timestamp'].dt.dayofweek
            df['month'] = df['timestamp'].dt.month
            df['quarter'] = df['timestamp'].dt.quarter
            
            # Lagged features
            for lag in [1, 3, 7, 14]:
                df[f'close_lag_{lag}'] = df['close'].shift(lag)
                df[f'volume_lag_{lag}'] = df['volume'].shift(lag)
                df[f'rsi_lag_{lag}'] = df['rsi_14'].shift(lag)
            
            logger.info("Derived features added successfully")
            return df
            
        except Exception as e:
            logger.error(f"Error adding derived features: {e}")
            return df
    
    def _clean_features(self, df):
        """Clean and validate features"""
        try:
            # Remove rows with too many NaN values
            threshold = len(df.columns) * 0.3  # Allow up to 30% missing values
            df = df.dropna(thresh=threshold)
            
            # Fill remaining NaN values with forward fill, then backward fill
            df = df.fillna(method='ffill').fillna(method='bfill')
            
            # Remove infinite values
            df = df.replace([np.inf, -np.inf], np.nan)
            df = df.fillna(method='ffill').fillna(method='bfill')
            
            # Remove any remaining NaN values
            df = df.dropna()
            
            # Ensure numeric columns are properly typed
            numeric_columns = df.select_dtypes(include=[np.number]).columns
            df[numeric_columns] = df[numeric_columns].astype(np.float64)
            
            logger.info(f"Feature cleaning completed. Final dataset: {len(df)} records, {len(df.columns)} features")
            return df
            
        except Exception as e:
            logger.error(f"Error cleaning features: {e}")
            return df
    
    def get_feature_names(self, df):
        """Get list of feature names (excluding target and timestamp)"""
        exclude_columns = ['timestamp', 'open', 'high', 'low', 'close', 'volume']
        feature_columns = [col for col in df.columns if col not in exclude_columns]
        return feature_columns
    
    def prepare_ml_data(self, df, target_column='close', sequence_length=60):
        """
        Prepare data for machine learning models
        
        Args:
            df: DataFrame with features
            target_column: Name of target column
            sequence_length: Length of sequences for LSTM
        
        Returns:
            tuple: (X_sequential, X_non_sequential, y, feature_names)
        """
        try:
            # Get feature names
            feature_names = self.get_feature_names(df)
            
            # Prepare sequential data for LSTM
            sequential_features = ['close', 'volume', 'rsi_14', 'macd', 'bb_position']
            X_seq = df[sequential_features].values
            
            # Create sequences
            X_sequential = []
            y = []
            
            for i in range(sequence_length, len(X_seq)):
                X_sequential.append(X_seq[i-sequence_length:i])
                y.append(df[target_column].iloc[i])
            
            X_sequential = np.array(X_sequential)
            y = np.array(y)
            
            # Prepare non-sequential data for XGBoost
            non_sequential_features = [col for col in feature_names if col not in sequential_features]
            X_non_seq = df[non_sequential_features].values[sequence_length:]
            
            logger.info(f"ML data prepared: {X_sequential.shape[0]} sequences, {X_sequential.shape[2]} sequential features, {X_non_seq.shape[1]} non-sequential features")
            
            return X_sequential, X_non_seq, y, feature_names
            
        except Exception as e:
            logger.error(f"Error preparing ML data: {e}")
            return None, None, None, None

# Example usage and testing
if __name__ == "__main__":
    feature_engine = FeatureEngine()
    
    print("Testing feature engineering...")
    features_df = feature_engine.create_features_from_db()
    
    if features_df is not None:
        print(f"✓ Feature engineering successful!")
        print(f"  Dataset shape: {features_df.shape}")
        print(f"  Features: {len(feature_engine.get_feature_names(features_df))}")
        print(f"  Columns: {list(features_df.columns)}")
        
        # Test ML data preparation
        X_seq, X_non_seq, y, feature_names = feature_engine.prepare_ml_data(features_df)
        if X_seq is not None:
            print(f"  Sequential data shape: {X_seq.shape}")
            print(f"  Non-sequential data shape: {X_non_seq.shape}")
            print(f"  Target shape: {y.shape}")
    else:
        print("✗ Feature engineering failed")
