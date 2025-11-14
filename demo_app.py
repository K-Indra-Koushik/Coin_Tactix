#!/usr/bin/env python3
"""
Bitcoin Investment Agent - Demo Application
Simplified version that runs without database for demonstration
"""

import sys
import os
import json
import logging
from datetime import datetime, timedelta
from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
import numpy as np

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from data_fetcher import DataFetcher

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'demo-secret-key'

# Enable CORS for frontend communication
CORS(app, origins=["http://localhost:3000", "http://127.0.0.1:3000"])

# Initialize data fetcher
data_fetcher = DataFetcher()

@app.route('/')
def index():
    """Serve the main dashboard page"""
    return jsonify({
        'message': 'Bitcoin Investment Agent API',
        'status': 'running',
        'version': '1.0.0',
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0'
    })

@app.route('/api/bitcoin/chart_data')
def get_chart_data():
    """
    Get Bitcoin chart data with technical indicators
    Returns historical data ready for charting
    """
    try:
        logger.info("Fetching chart data...")
        
        # Get mock data
        ohlc_data = data_fetcher.get_bitcoin_ohlc(days='30')
        if ohlc_data is None or ohlc_data.empty:
            return jsonify({'error': 'No data available'}), 404
        
        # Calculate some basic technical indicators
        ohlc_data['sma_50'] = ohlc_data['close'].rolling(window=50).mean()
        ohlc_data['sma_200'] = ohlc_data['close'].rolling(window=200).mean()
        ohlc_data['rsi_14'] = 50 + np.random.normal(0, 10, len(ohlc_data))  # Mock RSI
        ohlc_data['macd'] = np.random.normal(0, 100, len(ohlc_data))  # Mock MACD
        ohlc_data['macd_signal'] = ohlc_data['macd'] + np.random.normal(0, 10, len(ohlc_data))
        
        # Bollinger Bands
        bb_period = 20
        bb_std = 2
        ohlc_data['bb_middle'] = ohlc_data['close'].rolling(window=bb_period).mean()
        bb_std_val = ohlc_data['close'].rolling(window=bb_period).std()
        ohlc_data['bb_upper'] = ohlc_data['bb_middle'] + (bb_std_val * bb_std)
        ohlc_data['bb_lower'] = ohlc_data['bb_middle'] - (bb_std_val * bb_std)
        
        # Prepare chart data
        chart_data = []
        for _, row in ohlc_data.iterrows():
            chart_data.append({
                'timestamp': row['timestamp'].isoformat(),
                'open': float(row['open']),
                'high': float(row['high']),
                'low': float(row['low']),
                'close': float(row['close']),
                'volume': float(row['volume']),
                'sma_50': float(row.get('sma_50', row['close'])),
                'sma_200': float(row.get('sma_200', row['close'])),
                'rsi_14': float(row.get('rsi_14', 50)),
                'macd': float(row.get('macd', 0)),
                'macd_signal': float(row.get('macd_signal', 0)),
                'bb_upper': float(row.get('bb_upper', row['close'])),
                'bb_lower': float(row.get('bb_lower', row['close'])),
                'bb_middle': float(row.get('bb_middle', row['close']))
            })
        
        # Get latest data for summary
        latest = ohlc_data.iloc[-1]
        summary = {
            'current_price': float(latest['close']),
            'price_change_24h': float(np.random.normal(0, 5)),  # Mock 24h change
            'volume_24h': float(latest['volume']),
            'market_cap_estimate': float(latest['close'] * latest['volume'] * 1000)
        }
        
        return jsonify({
            'success': True,
            'data': chart_data,
            'summary': summary,
            'count': len(chart_data)
        })
        
    except Exception as e:
        logger.error(f"Error fetching chart data: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/bitcoin/predict', methods=['POST'])
def predict_bitcoin():
    """
    Generate Bitcoin price prediction and investment analysis
    Expects JSON payload: {'investment_amount': 1000, 'days_ahead': 30}
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No JSON data provided'}), 400
        
        investment_amount = float(data.get('investment_amount', 1000))
        days_ahead = int(data.get('days_ahead', 30))
        
        # Validate inputs
        if investment_amount <= 0:
            return jsonify({'error': 'Investment amount must be positive'}), 400
        
        if days_ahead <= 0 or days_ahead > 365:
            return jsonify({'error': 'Days ahead must be between 1 and 365'}), 400
        
        logger.info(f"Generating prediction: ${investment_amount} for {days_ahead} days")
        
        # Get current price from mock data
        ohlc_data = data_fetcher.get_bitcoin_ohlc(days='7')
        current_price = float(ohlc_data['close'].iloc[-1])
        
        # Generate mock prediction
        price_change_percent = np.random.normal(0, 20)  # Random price change
        predicted_price = current_price * (1 + price_change_percent / 100)
        
        # Calculate investment analysis
        shares_purchased = investment_amount / current_price
        final_value = shares_purchased * predicted_price
        profit_loss = final_value - investment_amount
        profit_loss_percent = (profit_loss / investment_amount) * 100
        
        # Generate daily predictions
        daily_predictions = []
        for day in range(1, days_ahead + 1):
            daily_change = np.random.normal(price_change_percent / days_ahead, 2)
            daily_price = current_price * (1 + daily_change / 100)
            daily_predictions.append({
                'day': day,
                'predicted_price': float(daily_price),
                'lstm_prediction': float(daily_price * (1 + np.random.normal(0, 0.05))),
                'xgboost_prediction': float(daily_price * (1 + np.random.normal(0, 0.05)))
            })
        
        # Generate rationale
        rationale_parts = []
        if price_change_percent > 10:
            rationale_parts.append("Strong bullish price prediction")
        elif price_change_percent > 0:
            rationale_parts.append("Moderate bullish price prediction")
        elif price_change_percent > -10:
            rationale_parts.append("Moderate bearish price prediction")
        else:
            rationale_parts.append("Strong bearish price prediction")
        
        rationale_parts.append("Analysis based on technical indicators and market trends")
        rationale = "Investment Analysis: " + "; ".join(rationale_parts)
        
        # Calculate confidence score
        confidence_score = max(0.3, min(0.9, 0.7 + np.random.normal(0, 0.1)))
        
        result = {
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'current_price': current_price,
            'prediction_date': (datetime.now() + timedelta(days=days_ahead)).isoformat(),
            'days_ahead': days_ahead,
            'investment_amount': investment_amount,
            'predictions': {
                'daily_predictions': daily_predictions,
                'price_range': {
                    'min': float(min([p['predicted_price'] for p in daily_predictions])),
                    'max': float(max([p['predicted_price'] for p in daily_predictions])),
                    'average': float(np.mean([p['predicted_price'] for p in daily_predictions]))
                },
                'final_prediction': float(predicted_price),
                'price_change_percent': float(price_change_percent)
            },
            'investment_analysis': {
                'current_value': float(investment_amount),
                'predicted_value': float(final_value),
                'profit_loss': float(profit_loss),
                'profit_loss_percent': float(profit_loss_percent),
                'shares_purchased': float(shares_purchased),
                'price_change': float(predicted_price - current_price),
                'price_change_percent': float(price_change_percent),
                'volatility': float(np.random.uniform(0.2, 0.8)),
                'risk_level': 'Medium',
                'expected_return_annual': float(price_change_percent * 365 / days_ahead)
            },
            'confidence_score': float(confidence_score),
            'rationale': rationale,
            'model_info': {
                'lstm_available': True,
                'xgboost_available': True,
                'models_loaded': True
            }
        }
        
        return jsonify(result)
        
    except ValueError as e:
        return jsonify({'error': f'Invalid input: {str(e)}'}), 400
    except Exception as e:
        logger.error(f"Error in prediction endpoint: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/bitcoin/market_summary')
def get_market_summary():
    """Get current market summary"""
    try:
        ohlc_data = data_fetcher.get_bitcoin_ohlc(days='7')
        latest = ohlc_data.iloc[-1]
        
        summary = {
            'current_price': float(latest['close']),
            'price_change_24h': float(np.random.normal(0, 5)),
            'volume_24h': float(latest['volume']),
            'rsi_14': float(50 + np.random.normal(0, 10)),
            'sma_50': float(latest['close'] * (1 + np.random.normal(0, 0.05))),
            'sma_200': float(latest['close'] * (1 + np.random.normal(0, 0.1))),
            'market_cap_estimate': float(latest['close'] * latest['volume'] * 1000),
            'timestamp': latest['timestamp'].isoformat()
        }
        
        return jsonify(summary)
        
    except Exception as e:
        logger.error(f"Error getting market summary: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/bitcoin/technical_indicators')
def get_technical_indicators():
    """Get latest technical indicators"""
    try:
        ohlc_data = data_fetcher.get_bitcoin_ohlc(days='7')
        latest = ohlc_data.iloc[-1]
        
        indicators = {
            'rsi_14': float(50 + np.random.normal(0, 10)),
            'rsi_21': float(50 + np.random.normal(0, 10)),
            'macd': float(np.random.normal(0, 100)),
            'macd_signal': float(np.random.normal(0, 100)),
            'macd_histogram': float(np.random.normal(0, 50)),
            'sma_50': float(latest['close'] * (1 + np.random.normal(0, 0.05))),
            'sma_200': float(latest['close'] * (1 + np.random.normal(0, 0.1))),
            'bb_upper': float(latest['close'] * (1 + np.random.uniform(0.05, 0.15))),
            'bb_lower': float(latest['close'] * (1 - np.random.uniform(0.05, 0.15))),
            'bb_middle': float(latest['close']),
            'bb_width': float(np.random.uniform(0.1, 0.3)),
            'bb_position': float(np.random.uniform(0.2, 0.8)),
            'stoch_k': float(50 + np.random.normal(0, 15)),
            'stoch_d': float(50 + np.random.normal(0, 15)),
            'williams_r': float(-50 + np.random.normal(0, 20)),
            'atr': float(latest['close'] * np.random.uniform(0.01, 0.05)),
            'cci': float(np.random.normal(0, 100)),
            'volume_ratio': float(np.random.uniform(0.5, 2.0)),
            'volatility_7d': float(np.random.uniform(0.1, 0.5)),
            'volatility_30d': float(np.random.uniform(0.2, 0.6))
        }
        
        patterns = {
            'golden_cross': bool(np.random.choice([True, False])),
            'death_cross': bool(np.random.choice([True, False])),
            'rsi_oversold': bool(np.random.choice([True, False])),
            'rsi_overbought': bool(np.random.choice([True, False])),
            'macd_bullish': bool(np.random.choice([True, False])),
            'macd_bearish': bool(np.random.choice([True, False])),
            'bb_squeeze': bool(np.random.choice([True, False])),
            'bb_breakout_upper': bool(np.random.choice([True, False])),
            'bb_breakout_lower': bool(np.random.choice([True, False])),
            'high_volume': bool(np.random.choice([True, False])),
            'momentum_positive': bool(np.random.choice([True, False]))
        }
        
        return jsonify({
            'success': True,
            'indicators': indicators,
            'patterns': patterns,
            'timestamp': latest['timestamp'].isoformat()
        })
        
    except Exception as e:
        logger.error(f"Error getting technical indicators: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/bitcoin/onchain_metrics')
def get_onchain_metrics():
    """Get latest on-chain metrics"""
    try:
        # Generate mock on-chain data
        metrics_data = []
        for i in range(30):
            date = datetime.now() - timedelta(days=i)
            metrics_data.append({
                'time': date.isoformat(),
                'mvrv_ratio': float(np.random.uniform(0.5, 3.0)),
                'puell_multiple': float(np.random.uniform(0.3, 2.5)),
                'sopr': float(np.random.uniform(0.8, 1.2))
            })
        
        latest = metrics_data[0]
        summary = {
            'mvrv_ratio': latest['mvrv_ratio'],
            'puell_multiple': latest['puell_multiple'],
            'sopr': latest['sopr'],
            'timestamp': latest['time']
        }
        
        return jsonify({
            'success': True,
            'data': metrics_data,
            'summary': summary,
            'count': len(metrics_data)
        })
        
    except Exception as e:
        logger.error(f"Error getting on-chain metrics: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/bitcoin/macro_indicators')
def get_macro_indicators():
    """Get latest macroeconomic indicators"""
    try:
        indicators = {}
        indicator_names = ['CPI', 'Fed_Rate', 'DXY', 'Gold_Price']
        
        for indicator in indicator_names:
            indicators[indicator] = []
            for i in range(12):  # Last 12 months
                date = datetime.now() - timedelta(days=i*30)
                value = np.random.uniform(1, 10) if indicator == 'CPI' else np.random.uniform(0, 10)
                indicators[indicator].append({
                    'time': date.isoformat(),
                    'value': float(value)
                })
        
        return jsonify({
            'success': True,
            'indicators': indicators,
            'count': sum(len(data) for data in indicators.values())
        })
        
    except Exception as e:
        logger.error(f"Error getting macro indicators: {e}")
        return jsonify({'error': str(e)}), 500

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    logger.info("Starting Bitcoin Investment Agent Demo API...")
    app.run(
        debug=True, 
        host='0.0.0.0', 
        port=5000
    )
