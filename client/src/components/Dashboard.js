import React, { useEffect, useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { 
  fetchMarketSummary, 
  fetchTechnicalIndicators, 
  fetchOnchainMetrics,
  fetchMacroIndicators 
} from '../store/slices/bitcoinSlice';
import PriceChart from './PriceChart';
import StrategyEngine from './StrategyEngine';
import io from 'socket.io-client';

const Dashboard = () => {
  const dispatch = useDispatch();
  const [socket, setSocket] = useState(null);
  const [isConnected, setIsConnected] = useState(false);
  
  const {
    marketSummary,
    marketSummaryLoading,
    technicalIndicators,
    technicalIndicatorsLoading,
    onchainMetrics,
    onchainMetricsLoading,
    macroIndicators,
    macroIndicatorsLoading
  } = useSelector(state => state.bitcoin);

  // Initialize WebSocket connection
  useEffect(() => {
    const newSocket = io('http://localhost:5000');
    setSocket(newSocket);

    newSocket.on('connect', () => {
      setIsConnected(true);
      console.log('Connected to server');
    });

    newSocket.on('disconnect', () => {
      setIsConnected(false);
      console.log('Disconnected from server');
    });

    newSocket.on('price_update', (data) => {
      console.log('Received price update:', data);
      // Handle real-time price updates here
    });

    newSocket.on('prediction_update', (data) => {
      console.log('Received prediction update:', data);
      // Handle real-time prediction updates here
    });

    newSocket.on('error', (error) => {
      console.error('Socket error:', error);
    });

    return () => {
      newSocket.close();
    };
  }, []);

  // Fetch initial data
  useEffect(() => {
    dispatch(fetchMarketSummary());
    dispatch(fetchTechnicalIndicators());
    dispatch(fetchOnchainMetrics());
    dispatch(fetchMacroIndicators());
  }, [dispatch]);

  const formatCurrency = (value) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 2,
      maximumFractionDigits: 2
    }).format(value);
  };

  const formatPercentage = (value) => {
    return `${value >= 0 ? '+' : ''}${value.toFixed(2)}%`;
  };

  const getRSIColor = (rsi) => {
    if (rsi < 30) return 'text-green-600';
    if (rsi > 70) return 'text-red-600';
    return 'text-yellow-600';
  };

  const getRSILabel = (rsi) => {
    if (rsi < 30) return 'Oversold';
    if (rsi > 70) return 'Overbought';
    return 'Neutral';
  };

  return (
    <div className="min-h-screen bg-gray-100">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-4">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">Bitcoin Investment Agent</h1>
              <p className="text-gray-600">AI-Powered Bitcoin Investment Analysis & Strategy</p>
            </div>
            <div className="flex items-center space-x-4">
              <div className={`flex items-center space-x-2 ${
                isConnected ? 'text-green-600' : 'text-red-600'
              }`}>
                <div className={`w-2 h-2 rounded-full ${
                  isConnected ? 'bg-green-500' : 'bg-red-500'
                }`}></div>
                <span className="text-sm font-medium">
                  {isConnected ? 'Connected' : 'Disconnected'}
                </span>
              </div>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Market Summary */}
        {marketSummary && marketSummary.success && (
          <div className="bg-white rounded-lg shadow-lg p-6 mb-8">
            <h2 className="text-2xl font-bold text-gray-800 mb-4">Market Summary</h2>
            <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
              <div className="text-center">
                <p className="text-sm text-gray-600">Current Price</p>
                <p className="text-2xl font-bold text-gray-800">
                  {formatCurrency(marketSummary.current_price)}
                </p>
              </div>
              <div className="text-center">
                <p className="text-sm text-gray-600">24h Change</p>
                <p className={`text-2xl font-bold ${
                  marketSummary.price_change_24h >= 0 ? 'text-green-600' : 'text-red-600'
                }`}>
                  {formatPercentage(marketSummary.price_change_24h)}
                </p>
              </div>
              <div className="text-center">
                <p className="text-sm text-gray-600">24h Volume</p>
                <p className="text-2xl font-bold text-gray-800">
                  {new Intl.NumberFormat().format(marketSummary.volume_24h)}
                </p>
              </div>
              <div className="text-center">
                <p className="text-sm text-gray-600">Market Cap (Est.)</p>
                <p className="text-2xl font-bold text-gray-800">
                  {formatCurrency(marketSummary.market_cap_estimate)}
                </p>
              </div>
            </div>
          </div>
        )}

        {/* Technical Indicators */}
        {technicalIndicators && technicalIndicators.success && (
          <div className="bg-white rounded-lg shadow-lg p-6 mb-8">
            <h2 className="text-2xl font-bold text-gray-800 mb-4">Technical Indicators</h2>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <div>
                <h3 className="text-lg font-semibold text-gray-700 mb-2">Momentum</h3>
                <div className="space-y-2">
                  <div className="flex justify-between">
                    <span className="text-gray-600">RSI (14):</span>
                    <span className={`font-semibold ${getRSIColor(technicalIndicators.indicators.rsi_14)}`}>
                      {technicalIndicators.indicators.rsi_14.toFixed(2)} ({getRSILabel(technicalIndicators.indicators.rsi_14)})
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">MACD:</span>
                    <span className="font-semibold text-gray-800">
                      {technicalIndicators.indicators.macd.toFixed(4)}
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">MACD Signal:</span>
                    <span className="font-semibold text-gray-800">
                      {technicalIndicators.indicators.macd_signal.toFixed(4)}
                    </span>
                  </div>
                </div>
              </div>
              
              <div>
                <h3 className="text-lg font-semibold text-gray-700 mb-2">Moving Averages</h3>
                <div className="space-y-2">
                  <div className="flex justify-between">
                    <span className="text-gray-600">SMA 50:</span>
                    <span className="font-semibold text-gray-800">
                      {formatCurrency(technicalIndicators.indicators.sma_50)}
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">SMA 200:</span>
                    <span className="font-semibold text-gray-800">
                      {formatCurrency(technicalIndicators.indicators.sma_200)}
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Golden Cross:</span>
                    <span className={`font-semibold ${
                      technicalIndicators.patterns.golden_cross ? 'text-green-600' : 'text-gray-600'
                    }`}>
                      {technicalIndicators.patterns.golden_cross ? 'Yes' : 'No'}
                    </span>
                  </div>
                </div>
              </div>
              
              <div>
                <h3 className="text-lg font-semibold text-gray-700 mb-2">Bollinger Bands</h3>
                <div className="space-y-2">
                  <div className="flex justify-between">
                    <span className="text-gray-600">Upper:</span>
                    <span className="font-semibold text-gray-800">
                      {formatCurrency(technicalIndicators.indicators.bb_upper)}
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Lower:</span>
                    <span className="font-semibold text-gray-800">
                      {formatCurrency(technicalIndicators.indicators.bb_lower)}
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Position:</span>
                    <span className="font-semibold text-gray-800">
                      {(technicalIndicators.indicators.bb_position * 100).toFixed(1)}%
                    </span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* On-chain Metrics */}
        {onchainMetrics && onchainMetrics.success && (
          <div className="bg-white rounded-lg shadow-lg p-6 mb-8">
            <h2 className="text-2xl font-bold text-gray-800 mb-4">On-chain Metrics</h2>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="text-center">
                <p className="text-sm text-gray-600">MVRV Ratio</p>
                <p className="text-2xl font-bold text-gray-800">
                  {onchainMetrics.summary.mvrv_ratio.toFixed(2)}
                </p>
                <p className="text-xs text-gray-500">
                  {onchainMetrics.summary.mvrv_ratio < 1 ? 'Undervalued' : 
                   onchainMetrics.summary.mvrv_ratio > 3 ? 'Overvalued' : 'Fair Value'}
                </p>
              </div>
              <div className="text-center">
                <p className="text-sm text-gray-600">Puell Multiple</p>
                <p className="text-2xl font-bold text-gray-800">
                  {onchainMetrics.summary.puell_multiple.toFixed(2)}
                </p>
              </div>
              <div className="text-center">
                <p className="text-sm text-gray-600">SOPR</p>
                <p className="text-2xl font-bold text-gray-800">
                  {onchainMetrics.summary.sopr.toFixed(3)}
                </p>
                <p className="text-xs text-gray-500">
                  {onchainMetrics.summary.sopr > 1 ? 'Profitable Selling' : 'Unprofitable Selling'}
                </p>
              </div>
            </div>
          </div>
        )}

        {/* Main Content Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Price Chart */}
          <div className="lg:col-span-1">
            <PriceChart />
          </div>
          
          {/* Strategy Engine */}
          <div className="lg:col-span-1">
            <StrategyEngine />
          </div>
        </div>

        {/* Macro Indicators */}
        {macroIndicators && macroIndicators.success && (
          <div className="bg-white rounded-lg shadow-lg p-6 mt-8">
            <h2 className="text-2xl font-bold text-gray-800 mb-4">Macroeconomic Indicators</h2>
            <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
              {Object.entries(macroIndicators.indicators).map(([indicator, data]) => (
                <div key={indicator} className="text-center">
                  <p className="text-sm text-gray-600">{indicator.replace('macro_', '').toUpperCase()}</p>
                  <p className="text-xl font-bold text-gray-800">
                    {data.length > 0 ? data[data.length - 1].value.toFixed(2) : 'N/A'}
                  </p>
                  <p className="text-xs text-gray-500">
                    {data.length > 0 ? new Date(data[data.length - 1].time).toLocaleDateString() : ''}
                  </p>
                </div>
              ))}
            </div>
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="bg-white border-t mt-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="text-center text-gray-600">
            <p>&copy; 2024 Bitcoin Investment Agent. AI-Powered Investment Analysis.</p>
            <p className="text-sm mt-2">
              This tool is for educational purposes only. Not financial advice.
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
};

export default Dashboard;
