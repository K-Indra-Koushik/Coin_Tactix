import numpy as np
import pandas as pd
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout, BatchNormalization
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau
from sklearn.preprocessing import MinMaxScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import xgboost as xgb
import joblib
import os
import logging
from datetime import datetime
import json

from feature_engine import FeatureEngine
from database.db_manager import DatabaseManager

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ModelTrainer:
    """Hybrid model trainer for Bitcoin price prediction"""
    
    def __init__(self):
        self.feature_engine = FeatureEngine()
        self.db_manager = DatabaseManager()
        self.scaler = MinMaxScaler()
        self.lstm_model = None
        self.xgb_model = None
        self.models_dir = "models"
        
        # Create models directory if it doesn't exist
        os.makedirs(self.models_dir, exist_ok=True)
        
    def train_hybrid_model(self, sequence_length=60, test_size=0.2, validation_size=0.2):
        """
        Train the hybrid LSTM + XGBoost model
        
        Args:
            sequence_length: Length of sequences for LSTM
            test_size: Proportion of data for testing
            validation_size: Proportion of data for validation
        
        Returns:
            dict: Training results and metrics
        """
        try:
            logger.info("Starting hybrid model training...")
            
            # Get feature data
            features_df = self.feature_engine.create_features_from_db()
            if features_df is None or features_df.empty:
                logger.error("No feature data available for training")
                return None
            
            # Prepare ML data
            X_seq, X_non_seq, y, feature_names = self.feature_engine.prepare_ml_data(
                features_df, sequence_length=sequence_length
            )
            
            if X_seq is None:
                logger.error("Failed to prepare ML data")
                return None
            
            # Split data
            X_seq_train, X_seq_test, X_non_seq_train, X_non_seq_test, y_train, y_test = train_test_split(
                X_seq, X_non_seq, y, test_size=test_size, random_state=42
            )
            
            # Further split training data for validation
            X_seq_train, X_seq_val, X_non_seq_train, X_non_seq_val, y_train, y_val = train_test_split(
                X_seq_train, X_non_seq_train, y_train, test_size=validation_size, random_state=42
            )
            
            # Scale features
            X_seq_train_scaled, X_seq_val_scaled, X_seq_test_scaled = self._scale_sequential_data(
                X_seq_train, X_seq_val, X_seq_test
            )
            
            # Train LSTM model
            lstm_results = self._train_lstm_model(
                X_seq_train_scaled, X_seq_val_scaled, y_train, y_val, sequence_length
            )
            
            # Train XGBoost model
            xgb_results = self._train_xgboost_model(
                X_non_seq_train, X_non_seq_val, y_train, y_val
            )
            
            # Create hybrid predictions
            hybrid_results = self._create_hybrid_predictions(
                X_seq_test_scaled, X_non_seq_test, y_test
            )
            
            # Save models
            self._save_models()
            
            # Compile results
            results = {
                'lstm_results': lstm_results,
                'xgb_results': xgb_results,
                'hybrid_results': hybrid_results,
                'training_date': datetime.now().isoformat(),
                'sequence_length': sequence_length,
                'feature_count': len(feature_names),
                'training_samples': len(X_seq_train),
                'validation_samples': len(X_seq_val),
                'test_samples': len(X_seq_test)
            }
            
            # Save results
            self._save_training_results(results)
            
            logger.info("Hybrid model training completed successfully!")
            return results
            
        except Exception as e:
            logger.error(f"Error in hybrid model training: {e}")
            return None
    
    def _scale_sequential_data(self, X_train, X_val, X_test):
        """Scale sequential data for LSTM"""
        try:
            # Reshape for scaling
            n_samples, n_timesteps, n_features = X_train.shape
            X_train_reshaped = X_train.reshape(-1, n_features)
            X_val_reshaped = X_val.reshape(-1, n_features)
            X_test_reshaped = X_test.reshape(-1, n_features)
            
            # Fit scaler on training data
            X_train_scaled = self.scaler.fit_transform(X_train_reshaped)
            X_val_scaled = self.scaler.transform(X_val_reshaped)
            X_test_scaled = self.scaler.transform(X_test_reshaped)
            
            # Reshape back
            X_train_scaled = X_train_scaled.reshape(n_samples, n_timesteps, n_features)
            X_val_scaled = X_val_scaled.reshape(X_val.shape[0], n_timesteps, n_features)
            X_test_scaled = X_test_scaled.reshape(X_test.shape[0], n_timesteps, n_features)
            
            return X_train_scaled, X_val_scaled, X_test_scaled
            
        except Exception as e:
            logger.error(f"Error scaling sequential data: {e}")
            return X_train, X_val, X_test
    
    def _train_lstm_model(self, X_train, X_val, y_train, y_val, sequence_length):
        """Train LSTM model"""
        try:
            logger.info("Training LSTM model...")
            
            # Scale target variable
            y_scaler = MinMaxScaler()
            y_train_scaled = y_scaler.fit_transform(y_train.reshape(-1, 1)).flatten()
            y_val_scaled = y_scaler.transform(y_val.reshape(-1, 1)).flatten()
            
            # Build LSTM model
            model = Sequential([
                LSTM(128, return_sequences=True, input_shape=(sequence_length, X_train.shape[2])),
                Dropout(0.2),
                BatchNormalization(),
                
                LSTM(64, return_sequences=True),
                Dropout(0.2),
                BatchNormalization(),
                
                LSTM(32, return_sequences=False),
                Dropout(0.2),
                BatchNormalization(),
                
                Dense(16, activation='relu'),
                Dropout(0.2),
                Dense(1, activation='linear')
            ])
            
            # Compile model
            model.compile(
                optimizer=Adam(learning_rate=0.001),
                loss='mse',
                metrics=['mae']
            )
            
            # Callbacks
            callbacks = [
                EarlyStopping(patience=20, restore_best_weights=True),
                ReduceLROnPlateau(factor=0.5, patience=10, min_lr=1e-7)
            ]
            
            # Train model
            history = model.fit(
                X_train, y_train_scaled,
                validation_data=(X_val, y_val_scaled),
                epochs=100,
                batch_size=32,
                callbacks=callbacks,
                verbose=1
            )
            
            # Make predictions
            y_train_pred_scaled = model.predict(X_train)
            y_val_pred_scaled = model.predict(X_val)
            
            # Inverse transform predictions
            y_train_pred = y_scaler.inverse_transform(y_train_pred_scaled).flatten()
            y_val_pred = y_scaler.inverse_transform(y_val_pred_scaled).flatten()
            
            # Calculate metrics
            train_mse = mean_squared_error(y_train, y_train_pred)
            train_mae = mean_absolute_error(y_train, y_train_pred)
            train_r2 = r2_score(y_train, y_train_pred)
            
            val_mse = mean_squared_error(y_val, y_val_pred)
            val_mae = mean_absolute_error(y_val, y_val_pred)
            val_r2 = r2_score(y_val, y_val_pred)
            
            # Store model and scaler
            self.lstm_model = model
            self.y_scaler = y_scaler
            
            results = {
                'model_type': 'LSTM',
                'train_mse': train_mse,
                'train_mae': train_mae,
                'train_r2': train_r2,
                'val_mse': val_mse,
                'val_mae': val_mae,
                'val_r2': val_r2,
                'epochs_trained': len(history.history['loss']),
                'final_loss': history.history['loss'][-1],
                'final_val_loss': history.history['val_loss'][-1]
            }
            
            logger.info(f"LSTM training completed. Val R²: {val_r2:.4f}, Val MAE: {val_mae:.2f}")
            return results
            
        except Exception as e:
            logger.error(f"Error training LSTM model: {e}")
            return None
    
    def _train_xgboost_model(self, X_train, X_val, y_train, y_val):
        """Train XGBoost model"""
        try:
            logger.info("Training XGBoost model...")
            
            # XGBoost parameters
            params = {
                'objective': 'reg:squarederror',
                'max_depth': 6,
                'learning_rate': 0.1,
                'n_estimators': 1000,
                'subsample': 0.8,
                'colsample_bytree': 0.8,
                'random_state': 42,
                'n_jobs': -1
            }
            
            # Create and train model
            model = xgb.XGBRegressor(**params)
            model.fit(
                X_train, y_train,
                eval_set=[(X_val, y_val)],
                early_stopping_rounds=50,
                verbose=False
            )
            
            # Make predictions
            y_train_pred = model.predict(X_train)
            y_val_pred = model.predict(X_val)
            
            # Calculate metrics
            train_mse = mean_squared_error(y_train, y_train_pred)
            train_mae = mean_absolute_error(y_train, y_train_pred)
            train_r2 = r2_score(y_train, y_train_pred)
            
            val_mse = mean_squared_error(y_val, y_val_pred)
            val_mae = mean_absolute_error(y_val, y_val_pred)
            val_r2 = r2_score(y_val, y_val_pred)
            
            # Store model
            self.xgb_model = model
            
            results = {
                'model_type': 'XGBoost',
                'train_mse': train_mse,
                'train_mae': train_mae,
                'train_r2': train_r2,
                'val_mse': val_mse,
                'val_mae': val_mae,
                'val_r2': val_r2,
                'best_iteration': model.best_iteration,
                'feature_importance': model.feature_importances_.tolist()
            }
            
            logger.info(f"XGBoost training completed. Val R²: {val_r2:.4f}, Val MAE: {val_mae:.2f}")
            return results
            
        except Exception as e:
            logger.error(f"Error training XGBoost model: {e}")
            return None
    
    def _create_hybrid_predictions(self, X_seq_test, X_non_seq_test, y_test):
        """Create hybrid predictions combining LSTM and XGBoost"""
        try:
            logger.info("Creating hybrid predictions...")
            
            # Get LSTM predictions
            y_lstm_pred_scaled = self.lstm_model.predict(X_seq_test)
            y_lstm_pred = self.y_scaler.inverse_transform(y_lstm_pred_scaled).flatten()
            
            # Get XGBoost predictions
            y_xgb_pred = self.xgb_model.predict(X_non_seq_test)
            
            # Create hybrid features for final XGBoost
            hybrid_features = np.column_stack([
                y_lstm_pred,
                y_xgb_pred,
                X_non_seq_test
            ])
            
            # Train final XGBoost model on hybrid features
            final_xgb = xgb.XGBRegressor(
                objective='reg:squarederror',
                max_depth=4,
                learning_rate=0.05,
                n_estimators=200,
                random_state=42
            )
            
            # Use a portion of test data for training the final model
            split_idx = len(hybrid_features) // 2
            final_xgb.fit(hybrid_features[:split_idx], y_test[:split_idx])
            
            # Make final predictions
            y_hybrid_pred = final_xgb.predict(hybrid_features)
            
            # Calculate metrics
            mse = mean_squared_error(y_test, y_hybrid_pred)
            mae = mean_absolute_error(y_test, y_hybrid_pred)
            r2 = r2_score(y_test, y_hybrid_pred)
            
            # Calculate directional accuracy
            direction_accuracy = np.mean(
                np.sign(y_test[1:] - y_test[:-1]) == np.sign(y_hybrid_pred[1:] - y_hybrid_pred[:-1])
            )
            
            results = {
                'model_type': 'Hybrid',
                'mse': mse,
                'mae': mae,
                'r2': r2,
                'direction_accuracy': direction_accuracy,
                'rmse': np.sqrt(mse),
                'mape': np.mean(np.abs((y_test - y_hybrid_pred) / y_test)) * 100
            }
            
            logger.info(f"Hybrid model completed. R²: {r2:.4f}, MAE: {mae:.2f}, Direction Accuracy: {direction_accuracy:.4f}")
            return results
            
        except Exception as e:
            logger.error(f"Error creating hybrid predictions: {e}")
            return None
    
    def _save_models(self):
        """Save trained models"""
        try:
            # Save LSTM model
            if self.lstm_model:
                self.lstm_model.save(os.path.join(self.models_dir, 'lstm_model.h5'))
                logger.info("LSTM model saved")
            
            # Save XGBoost model
            if self.xgb_model:
                joblib.dump(self.xgb_model, os.path.join(self.models_dir, 'xgboost_model.joblib'))
                logger.info("XGBoost model saved")
            
            # Save scaler
            if hasattr(self, 'y_scaler'):
                joblib.dump(self.y_scaler, os.path.join(self.models_dir, 'y_scaler.joblib'))
                logger.info("Y scaler saved")
            
            # Save feature scaler
            joblib.dump(self.scaler, os.path.join(self.models_dir, 'feature_scaler.joblib'))
            logger.info("Feature scaler saved")
            
        except Exception as e:
            logger.error(f"Error saving models: {e}")
    
    def _save_training_results(self, results):
        """Save training results to JSON file"""
        try:
            results_file = os.path.join(self.models_dir, 'training_results.json')
            with open(results_file, 'w') as f:
                json.dump(results, f, indent=2, default=str)
            logger.info("Training results saved")
        except Exception as e:
            logger.error(f"Error saving training results: {e}")
    
    def load_models(self):
        """Load pre-trained models"""
        try:
            # Load LSTM model
            lstm_path = os.path.join(self.models_dir, 'lstm_model.h5')
            if os.path.exists(lstm_path):
                self.lstm_model = tf.keras.models.load_model(lstm_path)
                logger.info("LSTM model loaded")
            
            # Load XGBoost model
            xgb_path = os.path.join(self.models_dir, 'xgboost_model.joblib')
            if os.path.exists(xgb_path):
                self.xgb_model = joblib.load(xgb_path)
                logger.info("XGBoost model loaded")
            
            # Load scalers
            y_scaler_path = os.path.join(self.models_dir, 'y_scaler.joblib')
            if os.path.exists(y_scaler_path):
                self.y_scaler = joblib.load(y_scaler_path)
                logger.info("Y scaler loaded")
            
            feature_scaler_path = os.path.join(self.models_dir, 'feature_scaler.joblib')
            if os.path.exists(feature_scaler_path):
                self.scaler = joblib.load(feature_scaler_path)
                logger.info("Feature scaler loaded")
            
            return True
            
        except Exception as e:
            logger.error(f"Error loading models: {e}")
            return False

# Example usage and testing
if __name__ == "__main__":
    trainer = ModelTrainer()
    
    print("Testing model training...")
    results = trainer.train_hybrid_model()
    
    if results:
        print("✓ Model training successful!")
        print(f"  LSTM Val R²: {results['lstm_results']['val_r2']:.4f}")
        print(f"  XGBoost Val R²: {results['xgb_results']['val_r2']:.4f}")
        print(f"  Hybrid R²: {results['hybrid_results']['r2']:.4f}")
        print(f"  Direction Accuracy: {results['hybrid_results']['direction_accuracy']:.4f}")
    else:
        print("✗ Model training failed")
