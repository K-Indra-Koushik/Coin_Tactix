import psycopg2
import psycopg2.extras
import pandas as pd
from sqlalchemy import create_engine, text
import logging
from config import Config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseManager:
    """Database manager for Bitcoin Investment Agent"""
    
    def __init__(self):
        self.config = Config()
        self.connection_params = {
            'host': self.config.DB_HOST,
            'port': self.config.DB_PORT,
            'database': self.config.DB_NAME,
            'user': self.config.DB_USER,
            'password': self.config.DB_PASSWORD
        }
        self.engine = None
        self._create_engine()
    
    def _create_engine(self):
        """Create SQLAlchemy engine"""
        try:
            self.engine = create_engine(self.config.DATABASE_URL)
            logger.info("SQLAlchemy engine created successfully")
        except Exception as e:
            logger.error(f"Error creating SQLAlchemy engine: {e}")
            self.engine = None
    
    def get_connection(self):
        """Get a direct psycopg2 connection"""
        try:
            conn = psycopg2.connect(**self.connection_params)
            return conn
        except psycopg2.Error as e:
            logger.error(f"Error connecting to database: {e}")
            return None
    
    def test_connection(self):
        """Test database connection"""
        try:
            conn = self.get_connection()
            if conn:
                cursor = conn.cursor()
                cursor.execute("SELECT version();")
                version = cursor.fetchone()
                logger.info(f"Database connection successful. PostgreSQL version: {version[0]}")
                cursor.close()
                conn.close()
                return True
            return False
        except Exception as e:
            logger.error(f"Database connection test failed: {e}")
            return False
    
    def execute_sql_from_file(self, filepath):
        """Execute SQL commands from a file"""
        try:
            conn = self.get_connection()
            if not conn:
                logger.error("No database connection available")
                return False
            
            cursor = conn.cursor()
            
            with open(filepath, 'r') as file:
                sql_commands = file.read()
            
            # Split commands by semicolon and execute each
            commands = [cmd.strip() for cmd in sql_commands.split(';') if cmd.strip()]
            
            for command in commands:
                if command:
                    cursor.execute(command)
            
            conn.commit()
            cursor.close()
            conn.close()
            
            logger.info(f"Successfully executed SQL commands from {filepath}")
            return True
            
        except psycopg2.Error as e:
            logger.error(f"Error executing SQL from file: {e}")
            return False
        except FileNotFoundError:
            logger.error(f"SQL file not found: {filepath}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error executing SQL: {e}")
            return False
    
    def create_tables(self):
        """Create database tables using schema.sql"""
        schema_path = "database/schema.sql"
        return self.execute_sql_from_file(schema_path)
    
    def insert_ohlcv_data(self, df):
        """Insert OHLCV data into database"""
        try:
            if self.engine is None:
                logger.error("No database engine available")
                return False
            
            # Prepare data for insertion
            df_to_insert = df.copy()
            df_to_insert['timestamp'] = pd.to_datetime(df_to_insert['timestamp'])
            
            # Insert data
            df_to_insert.to_sql(
                'btc_ohlcv', 
                self.engine, 
                if_exists='append', 
                index=False,
                method='multi'
            )
            
            logger.info(f"Successfully inserted {len(df_to_insert)} OHLCV records")
            return True
            
        except Exception as e:
            logger.error(f"Error inserting OHLCV data: {e}")
            return False
    
    def insert_onchain_data(self, df):
        """Insert on-chain metrics data into database"""
        try:
            if self.engine is None:
                logger.error("No database engine available")
                return False
            
            # Prepare data for insertion
            df_to_insert = df.copy()
            df_to_insert['time'] = pd.to_datetime(df_to_insert['time'])
            
            # Insert data
            df_to_insert.to_sql(
                'btc_onchain_metrics', 
                self.engine, 
                if_exists='append', 
                index=False,
                method='multi'
            )
            
            logger.info(f"Successfully inserted {len(df_to_insert)} on-chain records")
            return True
            
        except Exception as e:
            logger.error(f"Error inserting on-chain data: {e}")
            return False
    
    def insert_macro_data(self, df):
        """Insert macroeconomic data into database"""
        try:
            if self.engine is None:
                logger.error("No database engine available")
                return False
            
            # Prepare data for insertion
            df_to_insert = df.copy()
            df_to_insert['time'] = pd.to_datetime(df_to_insert['time'])
            
            # Insert data
            df_to_insert.to_sql(
                'macro_indicators', 
                self.engine, 
                if_exists='append', 
                index=False,
                method='multi'
            )
            
            logger.info(f"Successfully inserted {len(df_to_insert)} macro records")
            return True
            
        except Exception as e:
            logger.error(f"Error inserting macro data: {e}")
            return False
    
    def insert_technical_indicators(self, df):
        """Insert technical indicators data into database"""
        try:
            if self.engine is None:
                logger.error("No database engine available")
                return False
            
            # Prepare data for insertion
            df_to_insert = df.copy()
            df_to_insert['timestamp'] = pd.to_datetime(df_to_insert['timestamp'])
            
            # Insert data
            df_to_insert.to_sql(
                'technical_indicators', 
                self.engine, 
                if_exists='append', 
                index=False,
                method='multi'
            )
            
            logger.info(f"Successfully inserted {len(df_to_insert)} technical indicator records")
            return True
            
        except Exception as e:
            logger.error(f"Error inserting technical indicators: {e}")
            return False
    
    def get_latest_ohlcv_data(self, limit=1000):
        """Get latest OHLCV data from database"""
        try:
            if self.engine is None:
                logger.error("No database engine available")
                return None
            
            query = f"""
            SELECT timestamp, open, high, low, close, volume
            FROM btc_ohlcv
            ORDER BY timestamp DESC
            LIMIT {limit}
            """
            
            df = pd.read_sql(query, self.engine)
            return df
            
        except Exception as e:
            logger.error(f"Error fetching OHLCV data: {e}")
            return None
    
    def get_latest_onchain_data(self, limit=1000):
        """Get latest on-chain data from database"""
        try:
            if self.engine is None:
                logger.error("No database engine available")
                return None
            
            query = f"""
            SELECT time, mvrv_ratio, puell_multiple, sopr
            FROM btc_onchain_metrics
            ORDER BY time DESC
            LIMIT {limit}
            """
            
            df = pd.read_sql(query, self.engine)
            return df
            
        except Exception as e:
            logger.error(f"Error fetching on-chain data: {e}")
            return None
    
    def get_latest_macro_data(self, limit=1000):
        """Get latest macro data from database"""
        try:
            if self.engine is None:
                logger.error("No database engine available")
                return None
            
            query = f"""
            SELECT time, indicator_name, value
            FROM macro_indicators
            ORDER BY time DESC
            LIMIT {limit}
            """
            
            df = pd.read_sql(query, self.engine)
            return df
            
        except Exception as e:
            logger.error(f"Error fetching macro data: {e}")
            return None
    
    def cleanup_old_data(self, days_to_keep=365):
        """Clean up old data to manage database size"""
        try:
            conn = self.get_connection()
            if not conn:
                return False
            
            cursor = conn.cursor()
            
            # Delete old OHLCV data
            cursor.execute("""
                DELETE FROM btc_ohlcv 
                WHERE timestamp < NOW() - INTERVAL '%s days'
            """, (days_to_keep,))
            
            # Delete old on-chain data
            cursor.execute("""
                DELETE FROM btc_onchain_metrics 
                WHERE time < NOW() - INTERVAL '%s days'
            """, (days_to_keep,))
            
            # Delete old macro data
            cursor.execute("""
                DELETE FROM macro_indicators 
                WHERE time < NOW() - INTERVAL '%s days'
            """, (days_to_keep,))
            
            conn.commit()
            cursor.close()
            conn.close()
            
            logger.info(f"Cleaned up data older than {days_to_keep} days")
            return True
            
        except Exception as e:
            logger.error(f"Error cleaning up old data: {e}")
            return False

# Example usage and testing
if __name__ == "__main__":
    db_manager = DatabaseManager()
    
    # Test connection
    print("Testing database connection...")
    if db_manager.test_connection():
        print("✓ Database connection successful")
    else:
        print("✗ Database connection failed")
    
    # Create tables
    print("\nCreating database tables...")
    if db_manager.create_tables():
        print("✓ Tables created successfully")
    else:
        print("✗ Failed to create tables")
