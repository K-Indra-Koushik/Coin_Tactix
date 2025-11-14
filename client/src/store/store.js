import { configureStore } from '@reduxjs/toolkit';
import bitcoinReducer from './slices/bitcoinSlice';

export const store = configureStore({
  reducer: {
    bitcoin: bitcoinReducer,
  },
});

export default store;
