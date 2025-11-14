#!/usr/bin/env python3
"""
Bitcoin Investment Agent - Flask API Application
Main application file with API endpoints and WebSocket support
"""

import sys
import os
import json
import logging
from datetime import datetime, timedelta
from flask import Flask, request, jsonify, render_template
from flask_socketio import SocketIO, emit
from flask_cors import CORS
import pandas as pd
import numpy as np

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from prediction_service import PredictionService
from feature_engine import FeatureEngine
from database.db_manager import DatabaseManager
from config import Config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = Config.SECRET_KEY

# Enable CORS for frontend communication
CORS(app, origins=["http://localhost:3000", "http://127.0.0.1:3000"])

# Initialize SocketIO
socketio = SocketIO(app, cors_allowed_origins=["http://localhost:3000", "http://127.0.0.1:3000"])

# Initialize services
prediction_service = PredictionService()
feature_engine = FeatureEngine()
db_manager = DatabaseManager()

@app.route('/')
def index():
    """Serve the main dashboard page"""
    return render_template('index.html')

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
        
        # Get feature data
        features_df = feature_engine.create_features_from_db()
        if features_df is None or features_df.empty:
            return jsonify({'error': 'No data available'}), 404
        
        # Prepare chart data
        chart_data = []
        for _, row in features_df.iterrows():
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
        latest = features_df.iloc[-1]
        summary = {
            'current_price': float(latest['close']),
            'price_change_24h': float(latest.get('price_change_1d', 0) * 100),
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
        
        # Get prediction
        prediction = prediction_service.get_prediction(
            days_ahead=days_ahead,
            investment_amount=investment_amount
        )
        
        if not prediction.get('success', False):
            return jsonify({'error': prediction.get('error', 'Prediction failed')}), 500
        
        return jsonify(prediction)
        
    except ValueError as e:
        return jsonify({'error': f'Invalid input: {str(e)}'}), 400
    except Exception as e:
        logger.error(f"Error in prediction endpoint: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/bitcoin/market_summary')
def get_market_summary():
    """Get current market summary"""
    try:
        summary = prediction_service.get_market_summary()
        if not summary.get('success', False):
            return jsonify({'error': summary.get('error', 'Market summary failed')}), 500
        
        return jsonify(summary)
        
    except Exception as e:
        logger.error(f"Error getting market summary: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/bitcoin/technical_indicators')
def get_technical_indicators():
    """Get latest technical indicators"""
    try:
        features_df = feature_engine.create_features_from_db()
        if features_df is None or features_df.empty:
            return jsonify({'error': 'No data available'}), 404
        
        latest = features_df.iloc[-1]
        
        indicators = {
            'rsi_14': float(latest.get('rsi_14', 50)),
            'rsi_21': float(latest.get('rsi_21', 50)),
            'macd': float(latest.get('macd', 0)),
            'macd_signal': float(latest.get('macd_signal', 0)),
            'macd_histogram': float(latest.get('macd_histogram', 0)),
            'sma_50': float(latest.get('sma_50', latest['close'])),
            'sma_200': float(latest.get('sma_200', latest['close'])),
            'bb_upper': float(latest.get('bb_upper', latest['close'])),
            'bb_lower': float(latest.get('bb_lower', latest['close'])),
            'bb_middle': float(latest.get('bb_middle', latest['close'])),
            'bb_width': float(latest.get('bb_width', 0)),
            'bb_position': float(latest.get('bb_position', 0.5)),
            'stoch_k': float(latest.get('stoch_k', 50)),
            'stoch_d': float(latest.get('stoch_d', 50)),
            'williams_r': float(latest.get('williams_r', -50)),
            'atr': float(latest.get('atr', 0)),
            'cci': float(latest.get('cci', 0)),
            'volume_ratio': float(latest.get('volume_ratio', 1)),
            'volatility_7d': float(latest.get('volatility_7d', 0)),
            'volatility_30d': float(latest.get('volatility_30d', 0))
        }
        
        # Add pattern indicators
        patterns = {
            'golden_cross': bool(latest.get('golden_cross', False)),
            'death_cross': bool(latest.get('death_cross', False)),
            'rsi_oversold': bool(latest.get('rsi_oversold', False)),
            'rsi_overbought': bool(latest.get('rsi_overbought', False)),
            'macd_bullish': bool(latest.get('macd_bullish', False)),
            'macd_bearish': bool(latest.get('macd_bearish', False)),
            'bb_squeeze': bool(latest.get('bb_squeeze', False)),
            'bb_breakout_upper': bool(latest.get('bb_breakout_upper', False)),
            'bb_breakout_lower': bool(latest.get('bb_breakout_lower', False)),
            'high_volume': bool(latest.get('high_volume', False)),
            'momentum_positive': bool(latest.get('momentum_positive', False))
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
        onchain_data = db_manager.get_latest_onchain_data(limit=100)
        if onchain_data is None or onchain_data.empty:
            return jsonify({'error': 'No on-chain data available'}), 404
        
        # Prepare metrics data
        metrics_data = []
        for _, row in onchain_data.iterrows():
            metrics_data.append({
                'time': row['time'].isoformat(),
                'mvrv_ratio': float(row.get('mvrv_ratio', 0)),
                'puell_multiple': float(row.get('puell_multiple', 0)),
                'sopr': float(row.get('sopr', 0))
            })
        
        latest = onchain_data.iloc[-1]
        summary = {
            'mvrv_ratio': float(latest.get('mvrv_ratio', 0)),
            'puell_multiple': float(latest.get('puell_multiple', 0)),
            'sopr': float(latest.get('sopr', 0)),
            'timestamp': latest['time'].isoformat()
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
        macro_data = db_manager.get_latest_macro_data(limit=100)
        if macro_data is None or macro_data.empty:
            return jsonify({'error': 'No macro data available'}), 404
        
        # Group by indicator
        indicators = {}
        for _, row in macro_data.iterrows():
            indicator_name = row['indicator_name']
            if indicator_name not in indicators:
                indicators[indicator_name] = []
            
            indicators[indicator_name].append({
                'time': row['time'].isoformat(),
                'value': float(row['value'])
            })
        
        return jsonify({
            'success': True,
            'indicators': indicators,
            'count': len(macro_data)
        })
        
    except Exception as e:
        logger.error(f"Error getting macro indicators: {e}")
        return jsonify({'error': str(e)}), 500

# WebSocket events
@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    logger.info(f"Client connected: {request.sid}")
    emit('status', {'message': 'Connected to Bitcoin Investment Agent'})

@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    logger.info(f"Client disconnected: {request.sid}")

@socketio.on('request_price_update')
def handle_price_update():
    """Handle real-time price update request"""
    try:
        # Get latest market summary
        summary = prediction_service.get_market_summary()
        if summary.get('success', False):
            emit('price_update', summary)
        else:
            emit('error', {'message': 'Failed to get price update'})
    except Exception as e:
        logger.error(f"Error in price update: {e}")
        emit('error', {'message': str(e)})

@socketio.on('request_prediction_update')
def handle_prediction_update(data):
    """Handle prediction update request"""
    try:
        investment_amount = float(data.get('investment_amount', 1000))
        days_ahead = int(data.get('days_ahead', 30))
        
        prediction = prediction_service.get_prediction(
            days_ahead=days_ahead,
            investment_amount=investment_amount
        )
        
        if prediction.get('success', False):
            emit('prediction_update', prediction)
        else:
            emit('error', {'message': prediction.get('error', 'Prediction failed')})
            
    except Exception as e:
        logger.error(f"Error in prediction update: {e}")
        emit('error', {'message': str(e)})

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

# Background tasks
def background_price_updates():
    """Background task for periodic price updates"""
    while True:
        try:
            socketio.sleep(30)  # Update every 30 seconds
            summary = prediction_service.get_market_summary()
            if summary.get('success', False):
                socketio.emit('price_update', summary, broadcast=True)
        except Exception as e:
            logger.error(f"Error in background price updates: {e}")

if __name__ == '__main__':
    # Start background task
    socketio.start_background_task(background_price_updates)
    
    # Run the application
    logger.info("Starting Bitcoin Investment Agent API...")
    socketio.run(
        app, 
        debug=Config.DEBUG, 
        host='0.0.0.0', 
        port=5000,
        allow_unsafe_werkzeug=True
    )
