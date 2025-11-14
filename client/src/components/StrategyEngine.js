import React, { useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { generatePrediction, setSelectedInvestmentAmount, setSelectedDaysAhead, clearPrediction } from '../store/slices/bitcoinSlice';

const StrategyEngine = () => {
  const dispatch = useDispatch();
  const { 
    prediction, 
    predictionLoading, 
    predictionError,
    selectedInvestmentAmount,
    selectedDaysAhead
  } = useSelector(state => state.bitcoin);

  const [investmentAmount, setInvestmentAmount] = useState(selectedInvestmentAmount);
  const [daysAhead, setDaysAhead] = useState(selectedDaysAhead);

  const handleSubmit = (e) => {
    e.preventDefault();
    dispatch(setSelectedInvestmentAmount(investmentAmount));
    dispatch(setSelectedDaysAhead(daysAhead));
    dispatch(generatePrediction({ 
      investmentAmount: parseFloat(investmentAmount), 
      daysAhead: parseInt(daysAhead) 
    }));
  };

  const handleClear = () => {
    dispatch(clearPrediction());
  };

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

  const getRiskColor = (riskLevel) => {
    switch (riskLevel) {
      case 'Low': return 'text-green-600';
      case 'Medium': return 'text-yellow-600';
      case 'High': return 'text-red-600';
      default: return 'text-gray-600';
    }
  };

  const getConfidenceColor = (confidence) => {
    if (confidence >= 0.8) return 'text-green-600';
    if (confidence >= 0.6) return 'text-yellow-600';
    return 'text-red-600';
  };

  return (
    <div className="bg-white rounded-lg shadow-lg p-6">
      <h2 className="text-2xl font-bold text-gray-800 mb-6">Investment Strategy Engine</h2>
      
      {/* Input Form */}
      <form onSubmit={handleSubmit} className="mb-6">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Investment Amount (USD)
            </label>
            <input
              type="number"
              value={investmentAmount}
              onChange={(e) => setInvestmentAmount(e.target.value)}
              min="1"
              step="0.01"
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="Enter investment amount"
              required
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Time Horizon (Days)
            </label>
            <select
              value={daysAhead}
              onChange={(e) => setDaysAhead(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              <option value="7">7 days</option>
              <option value="14">14 days</option>
              <option value="30">30 days</option>
              <option value="60">60 days</option>
              <option value="90">90 days</option>
              <option value="180">180 days</option>
              <option value="365">365 days</option>
            </select>
          </div>
        </div>
        
        <div className="flex space-x-4">
          <button
            type="submit"
            disabled={predictionLoading}
            className="bg-blue-600 text-white px-6 py-2 rounded-md hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {predictionLoading ? 'Analyzing...' : 'Generate Strategy'}
          </button>
          <button
            type="button"
            onClick={handleClear}
            className="bg-gray-500 text-white px-6 py-2 rounded-md hover:bg-gray-600"
          >
            Clear
          </button>
        </div>
      </form>

      {/* Error Display */}
      {predictionError && (
        <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded mb-6">
          <strong>Error:</strong> {predictionError}
        </div>
      )}

      {/* Loading State */}
      {predictionLoading && (
        <div className="flex items-center justify-center py-8">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
          <span className="ml-2 text-gray-600">Generating prediction...</span>
        </div>
      )}

      {/* Prediction Results */}
      {prediction && prediction.success && (
        <div className="space-y-6">
          {/* Price Prediction */}
          <div className="bg-gray-50 rounded-lg p-4">
            <h3 className="text-lg font-semibold text-gray-800 mb-3">Price Prediction</h3>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="text-center">
                <p className="text-sm text-gray-600">Current Price</p>
                <p className="text-xl font-bold text-gray-800">
                  {formatCurrency(prediction.current_price)}
                </p>
              </div>
              <div className="text-center">
                <p className="text-sm text-gray-600">Predicted Price</p>
                <p className="text-xl font-bold text-blue-600">
                  {formatCurrency(prediction.predictions.final_prediction)}
                </p>
              </div>
              <div className="text-center">
                <p className="text-sm text-gray-600">Price Change</p>
                <p className={`text-xl font-bold ${
                  prediction.predictions.price_change_percent >= 0 ? 'text-green-600' : 'text-red-600'
                }`}>
                  {formatPercentage(prediction.predictions.price_change_percent)}
                </p>
              </div>
            </div>
          </div>

          {/* Investment Analysis */}
          <div className="bg-gray-50 rounded-lg p-4">
            <h3 className="text-lg font-semibold text-gray-800 mb-3">Investment Analysis</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <p className="text-sm text-gray-600">Investment Amount</p>
                <p className="text-lg font-semibold text-gray-800">
                  {formatCurrency(prediction.investment_analysis.current_value)}
                </p>
              </div>
              <div>
                <p className="text-sm text-gray-600">Predicted Value</p>
                <p className="text-lg font-semibold text-gray-800">
                  {formatCurrency(prediction.investment_analysis.predicted_value)}
                </p>
              </div>
              <div>
                <p className="text-sm text-gray-600">Profit/Loss</p>
                <p className={`text-lg font-semibold ${
                  prediction.investment_analysis.profit_loss >= 0 ? 'text-green-600' : 'text-red-600'
                }`}>
                  {formatCurrency(prediction.investment_analysis.profit_loss)}
                </p>
              </div>
              <div>
                <p className="text-sm text-gray-600">Return Percentage</p>
                <p className={`text-lg font-semibold ${
                  prediction.investment_analysis.profit_loss_percent >= 0 ? 'text-green-600' : 'text-red-600'
                }`}>
                  {formatPercentage(prediction.investment_analysis.profit_loss_percent)}
                </p>
              </div>
            </div>
          </div>

          {/* Risk and Confidence */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="bg-gray-50 rounded-lg p-4 text-center">
              <p className="text-sm text-gray-600">Confidence Score</p>
              <p className={`text-2xl font-bold ${getConfidenceColor(prediction.confidence_score)}`}>
                {(prediction.confidence_score * 100).toFixed(1)}%
              </p>
            </div>
            <div className="bg-gray-50 rounded-lg p-4 text-center">
              <p className="text-sm text-gray-600">Risk Level</p>
              <p className={`text-2xl font-bold ${getRiskColor(prediction.investment_analysis.risk_level)}`}>
                {prediction.investment_analysis.risk_level}
              </p>
            </div>
            <div className="bg-gray-50 rounded-lg p-4 text-center">
              <p className="text-sm text-gray-600">Volatility</p>
              <p className="text-2xl font-bold text-gray-800">
                {(prediction.investment_analysis.volatility * 100).toFixed(1)}%
              </p>
            </div>
          </div>

          {/* Rationale */}
          <div className="bg-blue-50 rounded-lg p-4">
            <h3 className="text-lg font-semibold text-gray-800 mb-2">Analysis Rationale</h3>
            <p className="text-gray-700">{prediction.rationale}</p>
          </div>

          {/* Daily Predictions */}
          <div className="bg-gray-50 rounded-lg p-4">
            <h3 className="text-lg font-semibold text-gray-800 mb-3">Daily Price Predictions</h3>
            <div className="overflow-x-auto">
              <table className="min-w-full table-auto">
                <thead>
                  <tr className="bg-gray-200">
                    <th className="px-4 py-2 text-left">Day</th>
                    <th className="px-4 py-2 text-left">Predicted Price</th>
                    <th className="px-4 py-2 text-left">Change from Current</th>
                  </tr>
                </thead>
                <tbody>
                  {prediction.predictions.daily_predictions.slice(0, 10).map((dayPred, index) => (
                    <tr key={index} className="border-b">
                      <td className="px-4 py-2">Day {dayPred.day}</td>
                      <td className="px-4 py-2 font-semibold">
                        {formatCurrency(dayPred.predicted_price)}
                      </td>
                      <td className={`px-4 py-2 ${
                        ((dayPred.predicted_price - prediction.current_price) / prediction.current_price * 100) >= 0 
                          ? 'text-green-600' : 'text-red-600'
                      }`}>
                        {formatPercentage(
                          (dayPred.predicted_price - prediction.current_price) / prediction.current_price * 100
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default StrategyEngine;
