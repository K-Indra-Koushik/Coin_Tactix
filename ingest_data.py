#!/usr/bin/env python3
"""
Data Ingestion Pipeline for Bitcoin Investment Agent
This script orchestrates the data fetching and database population process.
"""

import sys
import os
import logging
from datetime import datetime
import pandas as pd

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from data_fetcher import DataFetcher
from database.db_manager import DatabaseManager
from config import Config

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('data_ingestion.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class DataIngestionPipeline:
    """Main data ingestion pipeline class"""
    
    def __init__(self):
        self.data_fetcher = DataFetcher()
        self.db_manager = DatabaseManager()
        self.config = Config()
        
    def run_full_ingestion(self):
        """Run complete data ingestion process"""
        logger.info("Starting full data ingestion pipeline...")
        
        try:
            # Test database connection
            if not self.db_manager.test_connection():
                logger.error("Database connection failed. Aborting ingestion.")
                return False
            
            # Create tables if they don't exist
            logger.info("Setting up database tables...")
            if not self.db_manager.create_tables():
                logger.error("Failed to create database tables. Aborting ingestion.")
                return False
            
            # Fetch and ingest OHLCV data
            logger.info("Fetching and ingesting Bitcoin OHLCV data...")
            if not self.ingest_ohlcv_data():
                logger.warning("OHLCV data ingestion had issues, but continuing...")
            
            # Fetch and ingest on-chain data
            logger.info("Fetching and ingesting on-chain metrics...")
            if not self.ingest_onchain_data():
                logger.warning("On-chain data ingestion had issues, but continuing...")
            
            # Fetch and ingest macro data
            logger.info("Fetching and ingesting macroeconomic data...")
            if not self.ingest_macro_data():
                logger.warning("Macro data ingestion had issues, but continuing...")
            
            logger.info("Data ingestion pipeline completed successfully!")
            return True
            
        except Exception as e:
            logger.error(f"Data ingestion pipeline failed: {e}")
            return False
    
    def ingest_ohlcv_data(self, days='max'):
        """Fetch and ingest Bitcoin OHLCV data"""
        try:
            # Fetch data
            ohlc_data = self.data_fetcher.get_bitcoin_ohlc(days=days)
            
            if ohlc_data is None or ohlc_data.empty:
                logger.error("No OHLCV data received from fetcher")
                return False
            
            # Clean and validate data
            ohlc_data = self._clean_ohlcv_data(ohlc_data)
            
            # Insert into database
            success = self.db_manager.insert_ohlcv_data(ohlc_data)
            
            if success:
                logger.info(f"Successfully ingested {len(ohlc_data)} OHLCV records")
            else:
                logger.error("Failed to insert OHLCV data into database")
            
            return success
            
        except Exception as e:
            logger.error(f"Error ingesting OHLCV data: {e}")
            return False
    
    def ingest_onchain_data(self):
        """Fetch and ingest on-chain metrics data"""
        try:
            # Fetch data
            onchain_data = self.data_fetcher.get_on_chain_data()
            
            if onchain_data is None or onchain_data.empty:
                logger.error("No on-chain data received from fetcher")
                return False
            
            # Clean and validate data
            onchain_data = self._clean_onchain_data(onchain_data)
            
            # Insert into database
            success = self.db_manager.insert_onchain_data(onchain_data)
            
            if success:
                logger.info(f"Successfully ingested {len(onchain_data)} on-chain records")
            else:
                logger.error("Failed to insert on-chain data into database")
            
            return success
            
        except Exception as e:
            logger.error(f"Error ingesting on-chain data: {e}")
            return False
    
    def ingest_macro_data(self):
        """Fetch and ingest macroeconomic data"""
        try:
            # Fetch data
            macro_data = self.data_fetcher.get_macro_data()
            
            if macro_data is None or macro_data.empty:
                logger.error("No macro data received from fetcher")
                return False
            
            # Clean and validate data
            macro_data = self._clean_macro_data(macro_data)
            
            # Insert into database
            success = self.db_manager.insert_macro_data(macro_data)
            
            if success:
                logger.info(f"Successfully ingested {len(macro_data)} macro records")
            else:
                logger.error("Failed to insert macro data into database")
            
            return success
            
        except Exception as e:
            logger.error(f"Error ingesting macro data: {e}")
            return False
    
    def _clean_ohlcv_data(self, df):
        """Clean and validate OHLCV data"""
        try:
            # Remove duplicates
            df = df.drop_duplicates(subset=['timestamp'])
            
            # Sort by timestamp
            df = df.sort_values('timestamp')
            
            # Validate price data
            df = df[df['open'] > 0]
            df = df[df['high'] > 0]
            df = df[df['low'] > 0]
            df = df[df['close'] > 0]
            df = df[df['volume'] >= 0]
            
            # Ensure high >= low
            df = df[df['high'] >= df['low']]
            
            # Reset index
            df = df.reset_index(drop=True)
            
            logger.info(f"Cleaned OHLCV data: {len(df)} records remaining")
            return df
            
        except Exception as e:
            logger.error(f"Error cleaning OHLCV data: {e}")
            return df
    
    def _clean_onchain_data(self, df):
        """Clean and validate on-chain data"""
        try:
            # Remove duplicates
            df = df.drop_duplicates(subset=['time'])
            
            # Sort by time
            df = df.sort_values('time')
            
            # Validate metrics
            df = df[df['mvrv_ratio'] > 0]
            df = df[df['puell_multiple'] > 0]
            df = df[df['sopr'] > 0]
            
            # Reset index
            df = df.reset_index(drop=True)
            
            logger.info(f"Cleaned on-chain data: {len(df)} records remaining")
            return df
            
        except Exception as e:
            logger.error(f"Error cleaning on-chain data: {e}")
            return df
    
    def _clean_macro_data(self, df):
        """Clean and validate macro data"""
        try:
            # Remove duplicates
            df = df.drop_duplicates(subset=['time', 'indicator_name'])
            
            # Sort by time
            df = df.sort_values('time')
            
            # Validate values
            df = df[df['value'] > 0]
            
            # Reset index
            df = df.reset_index(drop=True)
            
            logger.info(f"Cleaned macro data: {len(df)} records remaining")
            return df
            
        except Exception as e:
            logger.error(f"Error cleaning macro data: {e}")
            return df
    
    def get_data_summary(self):
        """Get summary of ingested data"""
        try:
            summary = {
                'ohlcv_count': 0,
                'onchain_count': 0,
                'macro_count': 0,
                'latest_ohlcv_date': None,
                'latest_onchain_date': None,
                'latest_macro_date': None
            }
            
            # Get OHLCV data count
            ohlcv_data = self.db_manager.get_latest_ohlcv_data(limit=1)
            if ohlcv_data is not None and not ohlcv_data.empty:
                summary['ohlcv_count'] = len(ohlcv_data)
                summary['latest_ohlcv_date'] = ohlcv_data['timestamp'].iloc[0]
            
            # Get on-chain data count
            onchain_data = self.db_manager.get_latest_onchain_data(limit=1)
            if onchain_data is not None and not onchain_data.empty:
                summary['onchain_count'] = len(onchain_data)
                summary['latest_onchain_date'] = onchain_data['time'].iloc[0]
            
            # Get macro data count
            macro_data = self.db_manager.get_latest_macro_data(limit=1)
            if macro_data is not None and not macro_data.empty:
                summary['macro_count'] = len(macro_data)
                summary['latest_macro_date'] = macro_data['time'].iloc[0]
            
            return summary
            
        except Exception as e:
            logger.error(f"Error getting data summary: {e}")
            return None

def main():
    """Main function to run the data ingestion pipeline"""
    print("Bitcoin Investment Agent - Data Ingestion Pipeline")
    print("=" * 50)
    
    # Initialize pipeline
    pipeline = DataIngestionPipeline()
    
    # Run full ingestion
    success = pipeline.run_full_ingestion()
    
    if success:
        print("\n✓ Data ingestion completed successfully!")
        
        # Show data summary
        summary = pipeline.get_data_summary()
        if summary:
            print("\nData Summary:")
            print(f"  OHLCV records: {summary['ohlcv_count']}")
            print(f"  On-chain records: {summary['onchain_count']}")
            print(f"  Macro records: {summary['macro_count']}")
            if summary['latest_ohlcv_date']:
                print(f"  Latest OHLCV date: {summary['latest_ohlcv_date']}")
            if summary['latest_onchain_date']:
                print(f"  Latest on-chain date: {summary['latest_onchain_date']}")
            if summary['latest_macro_date']:
                print(f"  Latest macro date: {summary['latest_macro_date']}")
    else:
        print("\n✗ Data ingestion failed. Check logs for details.")
        sys.exit(1)

if __name__ == "__main__":
    main()
