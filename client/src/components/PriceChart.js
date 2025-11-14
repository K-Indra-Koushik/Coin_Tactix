import React, { useEffect, useState } from 'react';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  ReferenceLine
} from 'recharts';
import { useDispatch, useSelector } from 'react-redux';
import { fetchChartData } from '../store/slices/bitcoinSlice';

const PriceChart = () => {
  const dispatch = useDispatch();
  const { chartData, chartDataLoading, chartDataError } = useSelector(state => state.bitcoin);
  const [showIndicators, setShowIndicators] = useState({
    sma50: true,
    sma200: true,
    bb: false,
    volume: false
  });

  useEffect(() => {
    dispatch(fetchChartData());
  }, [dispatch]);

  const formatPrice = (value) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 2,
      maximumFractionDigits: 2
    }).format(value);
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric'
    });
  };

  const CustomTooltip = ({ active, payload, label }) => {
    if (active && payload && payload.length) {
      return (
        <div className="bg-white p-3 border border-gray-300 rounded shadow-lg">
          <p className="font-semibold">{formatDate(label)}</p>
          {payload.map((entry, index) => (
            <p key={index} style={{ color: entry.color }}>
              {`${entry.dataKey}: ${formatPrice(entry.value)}`}
            </p>
          ))}
        </div>
      );
    }
    return null;
  };

  if (chartDataLoading) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  if (chartDataError) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="text-red-600 text-center">
          <p className="text-lg font-semibold">Error loading chart data</p>
          <p className="text-sm">{chartDataError}</p>
        </div>
      </div>
    );
  }

  if (!chartData || chartData.length === 0) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="text-gray-600 text-center">
          <p className="text-lg font-semibold">No chart data available</p>
        </div>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-lg shadow-lg p-6">
      <div className="flex justify-between items-center mb-6">
        <h2 className="text-2xl font-bold text-gray-800">Bitcoin Price Chart</h2>
        <div className="flex space-x-4">
          <label className="flex items-center">
            <input
              type="checkbox"
              checked={showIndicators.sma50}
              onChange={(e) => setShowIndicators({...showIndicators, sma50: e.target.checked})}
              className="mr-2"
            />
            <span className="text-sm">SMA 50</span>
          </label>
          <label className="flex items-center">
            <input
              type="checkbox"
              checked={showIndicators.sma200}
              onChange={(e) => setShowIndicators({...showIndicators, sma200: e.target.checked})}
              className="mr-2"
            />
            <span className="text-sm">SMA 200</span>
          </label>
          <label className="flex items-center">
            <input
              type="checkbox"
              checked={showIndicators.bb}
              onChange={(e) => setShowIndicators({...showIndicators, bb: e.target.checked})}
              className="mr-2"
            />
            <span className="text-sm">Bollinger Bands</span>
          </label>
          <label className="flex items-center">
            <input
              type="checkbox"
              checked={showIndicators.volume}
              onChange={(e) => setShowIndicators({...showIndicators, volume: e.target.checked})}
              className="mr-2"
            />
            <span className="text-sm">Volume</span>
          </label>
        </div>
      </div>

      <div className="h-96">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={chartData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
            <XAxis 
              dataKey="timestamp" 
              tickFormatter={formatDate}
              stroke="#666"
            />
            <YAxis 
              domain={['dataMin * 0.95', 'dataMax * 1.05']}
              tickFormatter={(value) => formatPrice(value)}
              stroke="#666"
            />
            <Tooltip content={<CustomTooltip />} />
            <Legend />
            
            {/* Price line */}
            <Line
              type="monotone"
              dataKey="close"
              stroke="#f7931a"
              strokeWidth={2}
              dot={false}
              name="Bitcoin Price"
            />
            
            {/* SMA 50 */}
            {showIndicators.sma50 && (
              <Line
                type="monotone"
                dataKey="sma_50"
                stroke="#3b82f6"
                strokeWidth={1}
                dot={false}
                name="SMA 50"
              />
            )}
            
            {/* SMA 200 */}
            {showIndicators.sma200 && (
              <Line
                type="monotone"
                dataKey="sma_200"
                stroke="#ef4444"
                strokeWidth={1}
                dot={false}
                name="SMA 200"
              />
            )}
            
            {/* Bollinger Bands */}
            {showIndicators.bb && (
              <>
                <Line
                  type="monotone"
                  dataKey="bb_upper"
                  stroke="#10b981"
                  strokeWidth={1}
                  strokeDasharray="5 5"
                  dot={false}
                  name="BB Upper"
                />
                <Line
                  type="monotone"
                  dataKey="bb_middle"
                  stroke="#10b981"
                  strokeWidth={1}
                  strokeDasharray="5 5"
                  dot={false}
                  name="BB Middle"
                />
                <Line
                  type="monotone"
                  dataKey="bb_lower"
                  stroke="#10b981"
                  strokeWidth={1}
                  strokeDasharray="5 5"
                  dot={false}
                  name="BB Lower"
                />
              </>
            )}
          </LineChart>
        </ResponsiveContainer>
      </div>

      {/* Volume chart */}
      {showIndicators.volume && (
        <div className="mt-6 h-32">
          <h3 className="text-lg font-semibold mb-2">Volume</h3>
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
              <XAxis 
                dataKey="timestamp" 
                tickFormatter={formatDate}
                stroke="#666"
              />
              <YAxis stroke="#666" />
              <Tooltip 
                formatter={(value) => [new Intl.NumberFormat().format(value), 'Volume']}
                labelFormatter={(label) => formatDate(label)}
              />
              <Line
                type="monotone"
                dataKey="volume"
                stroke="#8b5cf6"
                strokeWidth={1}
                dot={false}
                name="Volume"
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
      )}
    </div>
  );
};

export default PriceChart;
