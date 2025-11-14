import numpy as np
import pandas as pd
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import joblib
import os

from model_trainer import ModelTrainer
from feature_engine import FeatureEngine
from database.db_manager import DatabaseManager
from config import Config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PredictionService:
    """Prediction service for Bitcoin investment analysis"""
    
    def __init__(self):
        self.model_trainer = ModelTrainer()
        self.feature_engine = FeatureEngine()
        self.db_manager = DatabaseManager()
        self.config = Config()
        self.models_loaded = False
        
        # Load pre-trained models
        self._load_models()
    
    def _load_models(self):
        """Load pre-trained models"""
        try:
            self.models_loaded = self.model_trainer.load_models()
            if self.models_loaded:
                logger.info("All models loaded successfully")
            else:
                logger.warning("Some models failed to load")
        except Exception as e:
            logger.error(f"Error loading models: {e}")
            self.models_loaded = False
    
    def get_prediction(self, days_ahead: int = 30, investment_amount: float = 1000.0) -> Dict:
        """
        Generate Bitcoin price prediction and investment analysis
        
        Args:
            days_ahead: Number of days to predict ahead
            investment_amount: Investment amount in USD
        
        Returns:
            dict: Prediction results with price range, confidence, and rationale
        """
        try:
            if not self.models_loaded:
                logger.error("Models not loaded. Cannot make predictions.")
                return self._create_error_response("Models not available")
            
            logger.info(f"Generating prediction for {days_ahead} days ahead with ${investment_amount} investment")
            
            # Get latest data
            features_df = self.feature_engine.create_features_from_db()
            if features_df is None or features_df.empty:
                return self._create_error_response("No data available for prediction")
            
            # Get current price
            current_price = features_df['close'].iloc[-1]
            
            # Generate predictions
            predictions = self._generate_price_predictions(features_df, days_ahead)
            
            if predictions is None:
                return self._create_error_response("Failed to generate predictions")
            
            # Calculate investment analysis
            investment_analysis = self._calculate_investment_analysis(
                current_price, predictions, investment_amount, days_ahead
            )
            
            # Generate rationale
            rationale = self._generate_rationale(features_df, predictions, current_price)
            
            # Calculate confidence score
            confidence_score = self._calculate_confidence_score(features_df, predictions)
            
            # Compile results
            result = {
                'success': True,
                'timestamp': datetime.now().isoformat(),
                'current_price': float(current_price),
                'prediction_date': (datetime.now() + timedelta(days=days_ahead)).isoformat(),
                'days_ahead': days_ahead,
                'investment_amount': investment_amount,
                'predictions': predictions,
                'investment_analysis': investment_analysis,
                'confidence_score': confidence_score,
                'rationale': rationale,
                'model_info': {
                    'lstm_available': self.model_trainer.lstm_model is not None,
                    'xgboost_available': self.model_trainer.xgb_model is not None,
                    'models_loaded': self.models_loaded
                }
            }
            
            logger.info(f"Prediction completed successfully. Confidence: {confidence_score:.2f}")
            return result
            
        except Exception as e:
            logger.error(f"Error generating prediction: {e}")
            return self._create_error_response(f"Prediction failed: {str(e)}")
    
    def _generate_price_predictions(self, features_df: pd.DataFrame, days_ahead: int) -> Optional[Dict]:
        """Generate price predictions using the hybrid model"""
        try:
            # Prepare data for prediction
            X_seq, X_non_seq, _, feature_names = self.feature_engine.prepare_ml_data(
                features_df, sequence_length=60
            )
            
            if X_seq is None or len(X_seq) == 0:
                return None
            
            # Get the latest sequence for prediction
            latest_sequence = X_seq[-1:].reshape(1, X_seq.shape[1], X_seq.shape[2])
            latest_non_seq = X_non_seq[-1:].reshape(1, -1)
            
            # Scale the sequence
            n_timesteps, n_features = latest_sequence.shape[1], latest_sequence.shape[2]
            latest_sequence_scaled = latest_sequence.reshape(-1, n_features)
            latest_sequence_scaled = self.model_trainer.scaler.transform(latest_sequence_scaled)
            latest_sequence_scaled = latest_sequence_scaled.reshape(1, n_timesteps, n_features)
            
            # Generate predictions for each day
            predictions = []
            current_sequence = latest_sequence_scaled.copy()
            current_non_seq = latest_non_seq.copy()
            
            for day in range(days_ahead):
                # LSTM prediction
                lstm_pred_scaled = self.model_trainer.lstm_model.predict(current_sequence, verbose=0)
                lstm_pred = self.model_trainer.y_scaler.inverse_transform(lstm_pred_scaled)[0][0]
                
                # XGBoost prediction
                xgb_pred = self.model_trainer.xgb_model.predict(current_non_seq)[0]
                
                # Hybrid prediction (simple average for now)
                hybrid_pred = (lstm_pred + xgb_pred) / 2
                
                predictions.append({
                    'day': day + 1,
                    'predicted_price': float(hybrid_pred),
                    'lstm_prediction': float(lstm_pred),
                    'xgboost_prediction': float(xgb_pred)
                })
                
                # Update sequence for next prediction (simplified approach)
                # In a real implementation, you'd update the sequence with the new prediction
                current_sequence = np.roll(current_sequence, -1, axis=1)
                current_sequence[0, -1, 0] = lstm_pred_scaled[0][0]  # Update close price
            
            # Calculate price ranges
            predicted_prices = [p['predicted_price'] for p in predictions]
            min_price = min(predicted_prices)
            max_price = max(predicted_prices)
            avg_price = np.mean(predicted_prices)
            
            return {
                'daily_predictions': predictions,
                'price_range': {
                    'min': float(min_price),
                    'max': float(max_price),
                    'average': float(avg_price)
                },
                'final_prediction': float(predicted_prices[-1]),
                'price_change_percent': float((predicted_prices[-1] - features_df['close'].iloc[-1]) / features_df['close'].iloc[-1] * 100)
            }
            
        except Exception as e:
            logger.error(f"Error generating price predictions: {e}")
            return None
    
    def _calculate_investment_analysis(self, current_price: float, predictions: Dict, 
                                     investment_amount: float, days_ahead: int) -> Dict:
        """Calculate investment analysis and profit estimation"""
        try:
            final_price = predictions['final_prediction']
            price_change = final_price - current_price
            price_change_percent = (price_change / current_price) * 100
            
            # Calculate potential profits/losses
            shares_purchased = investment_amount / current_price
            final_value = shares_purchased * final_price
            profit_loss = final_value - investment_amount
            profit_loss_percent = (profit_loss / investment_amount) * 100
            
            # Calculate risk metrics
            daily_returns = []
            for i in range(1, len(predictions['daily_predictions'])):
                prev_price = predictions['daily_predictions'][i-1]['predicted_price']
                curr_price = predictions['daily_predictions'][i]['predicted_price']
                daily_return = (curr_price - prev_price) / prev_price
                daily_returns.append(daily_return)
            
            volatility = np.std(daily_returns) * np.sqrt(252) if daily_returns else 0  # Annualized volatility
            
            # Risk assessment
            if volatility < 0.2:
                risk_level = "Low"
            elif volatility < 0.4:
                risk_level = "Medium"
            else:
                risk_level = "High"
            
            return {
                'current_value': float(investment_amount),
                'predicted_value': float(final_value),
                'profit_loss': float(profit_loss),
                'profit_loss_percent': float(profit_loss_percent),
                'shares_purchased': float(shares_purchased),
                'price_change': float(price_change),
                'price_change_percent': float(price_change_percent),
                'volatility': float(volatility),
                'risk_level': risk_level,
                'expected_return_annual': float(price_change_percent * 365 / days_ahead)
            }
            
        except Exception as e:
            logger.error(f"Error calculating investment analysis: {e}")
            return {}
    
    def _generate_rationale(self, features_df: pd.DataFrame, predictions: Dict, current_price: float) -> str:
        """Generate investment rationale based on technical and fundamental analysis"""
        try:
            latest_features = features_df.iloc[-1]
            rationale_parts = []
            
            # Technical analysis rationale
            if 'sma_50' in latest_features and 'sma_200' in latest_features:
                if latest_features['sma_50'] > latest_features['sma_200']:
                    rationale_parts.append("Golden Cross pattern detected (50-day SMA > 200-day SMA)")
                else:
                    rationale_parts.append("Death Cross pattern detected (50-day SMA < 200-day SMA)")
            
            if 'rsi_14' in latest_features:
                rsi = latest_features['rsi_14']
                if rsi < 30:
                    rationale_parts.append("RSI indicates oversold conditions")
                elif rsi > 70:
                    rationale_parts.append("RSI indicates overbought conditions")
                else:
                    rationale_parts.append("RSI shows neutral momentum")
            
            if 'macd' in latest_features and 'macd_signal' in latest_features:
                if latest_features['macd'] > latest_features['macd_signal']:
                    rationale_parts.append("MACD shows bullish momentum")
                else:
                    rationale_parts.append("MACD shows bearish momentum")
            
            # On-chain analysis
            if 'onchain_mvrv' in latest_features:
                mvrv = latest_features['onchain_mvrv']
                if mvrv < 1:
                    rationale_parts.append("MVRV ratio suggests undervaluation")
                elif mvrv > 3:
                    rationale_parts.append("MVRV ratio suggests overvaluation")
            
            if 'onchain_sopr' in latest_features:
                sopr = latest_features['onchain_sopr']
                if sopr > 1:
                    rationale_parts.append("SOPR indicates profitable selling pressure")
                else:
                    rationale_parts.append("SOPR indicates unprofitable selling pressure")
            
            # Price prediction rationale
            price_change_percent = predictions['price_change_percent']
            if price_change_percent > 10:
                rationale_parts.append("Strong bullish price prediction (+{:.1f}%)".format(price_change_percent))
            elif price_change_percent > 0:
                rationale_parts.append("Moderate bullish price prediction (+{:.1f}%)".format(price_change_percent))
            elif price_change_percent > -10:
                rationale_parts.append("Moderate bearish price prediction ({:.1f}%)".format(price_change_percent))
            else:
                rationale_parts.append("Strong bearish price prediction ({:.1f}%)".format(price_change_percent))
            
            # Combine rationale
            if rationale_parts:
                rationale = "Investment Analysis: " + "; ".join(rationale_parts)
            else:
                rationale = "Investment Analysis: Mixed signals detected in technical and fundamental indicators"
            
            return rationale
            
        except Exception as e:
            logger.error(f"Error generating rationale: {e}")
            return "Investment Analysis: Unable to generate detailed rationale due to data limitations"
    
    def _calculate_confidence_score(self, features_df: pd.DataFrame, predictions: Dict) -> float:
        """Calculate confidence score for the prediction"""
        try:
            confidence_factors = []
            
            # Data quality factor
            data_completeness = features_df.notna().sum().sum() / (len(features_df) * len(features_df.columns))
            confidence_factors.append(data_completeness)
            
            # Model agreement factor
            daily_predictions = predictions['daily_predictions']
            lstm_predictions = [p['lstm_prediction'] for p in daily_predictions]
            xgb_predictions = [p['xgboost_prediction'] for p in daily_predictions]
            
            correlation = np.corrcoef(lstm_predictions, xgb_predictions)[0, 1]
            if not np.isnan(correlation):
                confidence_factors.append(abs(correlation))
            
            # Price stability factor
            price_changes = [abs(p['predicted_price'] - daily_predictions[i-1]['predicted_price']) 
                           for i, p in enumerate(daily_predictions[1:], 1)]
            if price_changes:
                stability = 1 - (np.std(price_changes) / np.mean(price_changes)) if np.mean(price_changes) > 0 else 0
                confidence_factors.append(max(0, min(1, stability)))
            
            # Calculate overall confidence
            if confidence_factors:
                confidence = np.mean(confidence_factors)
            else:
                confidence = 0.5  # Default moderate confidence
            
            return float(max(0, min(1, confidence)))
            
        except Exception as e:
            logger.error(f"Error calculating confidence score: {e}")
            return 0.5
    
    def _create_error_response(self, error_message: str) -> Dict:
        """Create error response"""
        return {
            'success': False,
            'error': error_message,
            'timestamp': datetime.now().isoformat()
        }
    
    def get_market_summary(self) -> Dict:
        """Get current market summary"""
        try:
            features_df = self.feature_engine.create_features_from_db()
            if features_df is None or features_df.empty:
                return self._create_error_response("No market data available")
            
            latest = features_df.iloc[-1]
            
            summary = {
                'current_price': float(latest['close']),
                'price_change_24h': float(latest.get('price_change_1d', 0) * 100),
                'volume_24h': float(latest['volume']),
                'rsi_14': float(latest.get('rsi_14', 50)),
                'sma_50': float(latest.get('sma_50', latest['close'])),
                'sma_200': float(latest.get('sma_200', latest['close'])),
                'market_cap_estimate': float(latest['close'] * latest['volume'] * 1000),  # Rough estimate
                'timestamp': latest['timestamp'].isoformat()
            }
            
            return summary
            
        except Exception as e:
            logger.error(f"Error getting market summary: {e}")
            return self._create_error_response(f"Market summary failed: {str(e)}")

# Example usage and testing
if __name__ == "__main__":
    prediction_service = PredictionService()
    
    print("Testing prediction service...")
    
    # Test market summary
    print("\nMarket Summary:")
    summary = prediction_service.get_market_summary()
    if summary.get('success', False):
        print(f"  Current Price: ${summary['current_price']:,.2f}")
        print(f"  24h Change: {summary['price_change_24h']:.2f}%")
        print(f"  RSI: {summary['rsi_14']:.2f}")
    else:
        print(f"  Error: {summary.get('error', 'Unknown error')}")
    
    # Test prediction
    print("\nPrediction Test:")
    prediction = prediction_service.get_prediction(days_ahead=30, investment_amount=1000)
    
    if prediction.get('success', False):
        print(f"  Current Price: ${prediction['current_price']:,.2f}")
        print(f"  Predicted Price: ${prediction['predictions']['final_prediction']:,.2f}")
        print(f"  Price Change: {prediction['predictions']['price_change_percent']:.2f}%")
        print(f"  Expected Profit: ${prediction['investment_analysis']['profit_loss']:,.2f}")
        print(f"  Confidence: {prediction['confidence_score']:.2f}")
        print(f"  Rationale: {prediction['rationale']}")
    else:
        print(f"  Error: {prediction.get('error', 'Unknown error')}")
