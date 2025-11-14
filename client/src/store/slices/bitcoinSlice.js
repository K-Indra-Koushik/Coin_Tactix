import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import axios from 'axios';

const API_BASE_URL = 'http://localhost:5000/api';

// Async thunks for API calls
export const fetchChartData = createAsyncThunk(
  'bitcoin/fetchChartData',
  async (_, { rejectWithValue }) => {
    try {
      const response = await axios.get(`${API_BASE_URL}/bitcoin/chart_data`);
      return response.data;
    } catch (error) {
      return rejectWithValue(error.response?.data?.error || 'Failed to fetch chart data');
    }
  }
);

export const fetchMarketSummary = createAsyncThunk(
  'bitcoin/fetchMarketSummary',
  async (_, { rejectWithValue }) => {
    try {
      const response = await axios.get(`${API_BASE_URL}/bitcoin/market_summary`);
      return response.data;
    } catch (error) {
      return rejectWithValue(error.response?.data?.error || 'Failed to fetch market summary');
    }
  }
);

export const fetchTechnicalIndicators = createAsyncThunk(
  'bitcoin/fetchTechnicalIndicators',
  async (_, { rejectWithValue }) => {
    try {
      const response = await axios.get(`${API_BASE_URL}/bitcoin/technical_indicators`);
      return response.data;
    } catch (error) {
      return rejectWithValue(error.response?.data?.error || 'Failed to fetch technical indicators');
    }
  }
);

export const fetchOnchainMetrics = createAsyncThunk(
  'bitcoin/fetchOnchainMetrics',
  async (_, { rejectWithValue }) => {
    try {
      const response = await axios.get(`${API_BASE_URL}/bitcoin/onchain_metrics`);
      return response.data;
    } catch (error) {
      return rejectWithValue(error.response?.data?.error || 'Failed to fetch on-chain metrics');
    }
  }
);

export const fetchMacroIndicators = createAsyncThunk(
  'bitcoin/fetchMacroIndicators',
  async (_, { rejectWithValue }) => {
    try {
      const response = await axios.get(`${API_BASE_URL}/bitcoin/macro_indicators`);
      return response.data;
    } catch (error) {
      return rejectWithValue(error.response?.data?.error || 'Failed to fetch macro indicators');
    }
  }
);

export const generatePrediction = createAsyncThunk(
  'bitcoin/generatePrediction',
  async ({ investmentAmount, daysAhead }, { rejectWithValue }) => {
    try {
      const response = await axios.post(`${API_BASE_URL}/bitcoin/predict`, {
        investment_amount: investmentAmount,
        days_ahead: daysAhead
      });
      return response.data;
    } catch (error) {
      return rejectWithValue(error.response?.data?.error || 'Failed to generate prediction');
    }
  }
);

const initialState = {
  // Chart data
  chartData: [],
  chartDataLoading: false,
  chartDataError: null,
  
  // Market summary
  marketSummary: null,
  marketSummaryLoading: false,
  marketSummaryError: null,
  
  // Technical indicators
  technicalIndicators: null,
  technicalIndicatorsLoading: false,
  technicalIndicatorsError: null,
  
  // On-chain metrics
  onchainMetrics: null,
  onchainMetricsLoading: false,
  onchainMetricsError: null,
  
  // Macro indicators
  macroIndicators: null,
  macroIndicatorsLoading: false,
  macroIndicatorsError: null,
  
  // Predictions
  prediction: null,
  predictionLoading: false,
  predictionError: null,
  
  // UI state
  selectedTimeframe: '30d',
  selectedInvestmentAmount: 1000,
  selectedDaysAhead: 30,
};

const bitcoinSlice = createSlice({
  name: 'bitcoin',
  initialState,
  reducers: {
    setSelectedTimeframe: (state, action) => {
      state.selectedTimeframe = action.payload;
    },
    setSelectedInvestmentAmount: (state, action) => {
      state.selectedInvestmentAmount = action.payload;
    },
    setSelectedDaysAhead: (state, action) => {
      state.selectedDaysAhead = action.payload;
    },
    clearPrediction: (state) => {
      state.prediction = null;
      state.predictionError = null;
    },
    clearErrors: (state) => {
      state.chartDataError = null;
      state.marketSummaryError = null;
      state.technicalIndicatorsError = null;
      state.onchainMetricsError = null;
      state.macroIndicatorsError = null;
      state.predictionError = null;
    }
  },
  extraReducers: (builder) => {
    // Chart data
    builder
      .addCase(fetchChartData.pending, (state) => {
        state.chartDataLoading = true;
        state.chartDataError = null;
      })
      .addCase(fetchChartData.fulfilled, (state, action) => {
        state.chartDataLoading = false;
        state.chartData = action.payload.data || [];
      })
      .addCase(fetchChartData.rejected, (state, action) => {
        state.chartDataLoading = false;
        state.chartDataError = action.payload;
      });
    
    // Market summary
    builder
      .addCase(fetchMarketSummary.pending, (state) => {
        state.marketSummaryLoading = true;
        state.marketSummaryError = null;
      })
      .addCase(fetchMarketSummary.fulfilled, (state, action) => {
        state.marketSummaryLoading = false;
        state.marketSummary = action.payload;
      })
      .addCase(fetchMarketSummary.rejected, (state, action) => {
        state.marketSummaryLoading = false;
        state.marketSummaryError = action.payload;
      });
    
    // Technical indicators
    builder
      .addCase(fetchTechnicalIndicators.pending, (state) => {
        state.technicalIndicatorsLoading = true;
        state.technicalIndicatorsError = null;
      })
      .addCase(fetchTechnicalIndicators.fulfilled, (state, action) => {
        state.technicalIndicatorsLoading = false;
        state.technicalIndicators = action.payload;
      })
      .addCase(fetchTechnicalIndicators.rejected, (state, action) => {
        state.technicalIndicatorsLoading = false;
        state.technicalIndicatorsError = action.payload;
      });
    
    // On-chain metrics
    builder
      .addCase(fetchOnchainMetrics.pending, (state) => {
        state.onchainMetricsLoading = true;
        state.onchainMetricsError = null;
      })
      .addCase(fetchOnchainMetrics.fulfilled, (state, action) => {
        state.onchainMetricsLoading = false;
        state.onchainMetrics = action.payload;
      })
      .addCase(fetchOnchainMetrics.rejected, (state, action) => {
        state.onchainMetricsLoading = false;
        state.onchainMetricsError = action.payload;
      });
    
    // Macro indicators
    builder
      .addCase(fetchMacroIndicators.pending, (state) => {
        state.macroIndicatorsLoading = true;
        state.macroIndicatorsError = null;
      })
      .addCase(fetchMacroIndicators.fulfilled, (state, action) => {
        state.macroIndicatorsLoading = false;
        state.macroIndicators = action.payload;
      })
      .addCase(fetchMacroIndicators.rejected, (state, action) => {
        state.macroIndicatorsLoading = false;
        state.macroIndicatorsError = action.payload;
      });
    
    // Predictions
    builder
      .addCase(generatePrediction.pending, (state) => {
        state.predictionLoading = true;
        state.predictionError = null;
      })
      .addCase(generatePrediction.fulfilled, (state, action) => {
        state.predictionLoading = false;
        state.prediction = action.payload;
      })
      .addCase(generatePrediction.rejected, (state, action) => {
        state.predictionLoading = false;
        state.predictionError = action.payload;
      });
  }
});

export const {
  setSelectedTimeframe,
  setSelectedInvestmentAmount,
  setSelectedDaysAhead,
  clearPrediction,
  clearErrors
} = bitcoinSlice.actions;

export default bitcoinSlice.reducer;
