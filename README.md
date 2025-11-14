# Bitcoin Investment Agent

A comprehensive Bitcoin investment analysis and strategy application that synthesizes fundamental on-chain data, technical analysis, and macroeconomic factors to generate investment strategies and profit estimations using AI/ML models.

## 🚀 Features

- **Real-time Bitcoin Price Analysis**: Live price tracking with technical indicators
- **AI-Powered Predictions**: Hybrid LSTM + XGBoost model for price forecasting
- **Technical Analysis**: 50+ technical indicators including RSI, MACD, Bollinger Bands
- **On-chain Metrics**: MVRV ratio, Puell Multiple, SOPR analysis
- **Macroeconomic Integration**: CPI, Fed Rate, DXY, Gold Price correlation
- **Investment Strategy Engine**: Profit/loss calculations with risk assessment
- **Interactive Dashboard**: Modern React frontend with real-time updates
- **WebSocket Support**: Live price updates and notifications

## 🏗️ Architecture

### Backend (Python/Flask)
- **Data Layer**: PostgreSQL with TimescaleDB for time-series optimization
- **AI/ML Engine**: TensorFlow/Keras LSTM + XGBoost hybrid model
- **API Layer**: RESTful APIs with WebSocket support
- **Data Sources**: CoinGecko API, Glassnode API, FRED API

### Frontend (React.js)
- **State Management**: Redux Toolkit
- **Charts**: Recharts for interactive visualizations
- **Real-time**: Socket.io for live updates
- **UI/UX**: Modern, responsive design

### Infrastructure
- **Containerization**: Docker & Docker Compose
- **Database**: PostgreSQL with TimescaleDB extension
- **Caching**: Redis (optional)
- **Deployment**: Multi-container orchestration

## 📋 Prerequisites

- Docker and Docker Compose
- Git
- 8GB+ RAM recommended
- 10GB+ disk space

## 🚀 Quick Start

### 1. Clone the Repository
```bash
git clone <repository-url>
cd nxtwave_hack
```

### 2. Configure Environment Variables
Create a `.env` file in the root directory:
```bash
# API Keys (Get these from respective providers)
COINGECKO_API_KEY=your_coingecko_api_key_here
GLASSNODE_API_KEY=your_glassnode_api_key_here

# Database Configuration
DB_HOST=localhost
DB_PORT=5432
DB_NAME=bitcoin_analyzer
DB_USER=postgres
DB_PASSWORD=your_secure_password

# Flask Configuration
SECRET_KEY=your_secret_key_here
DEBUG=False

# Optional: Redis Configuration
REDIS_URL=redis://redis:6379
```

### 3. Run the Application
```bash
# Start all services
docker-compose up --build

# Or run in background
docker-compose up -d --build
```

### 4. Access the Application
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:5000
- **API Documentation**: http://localhost:5000/api/health

## 📊 Data Ingestion

### Initial Data Setup
```bash
# Run data ingestion (populates database with historical data)
docker-compose run --rm data_ingestion

# Or manually
python ingest_data.py
```

### Model Training
```bash
# Train the AI models
docker-compose run --rm model_training

# Or manually
python -c "from src.model_trainer import ModelTrainer; trainer = ModelTrainer(); trainer.train_hybrid_model()"
```

## 🔧 Development Setup

### Backend Development
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run backend
python app.py
```

### Frontend Development
```bash
cd client
npm install
npm start
```

## 📡 API Endpoints

### Core Endpoints
- `GET /api/health` - Health check
- `GET /api/bitcoin/chart_data` - Historical price data with indicators
- `POST /api/bitcoin/predict` - Generate investment predictions
- `GET /api/bitcoin/market_summary` - Current market overview
- `GET /api/bitcoin/technical_indicators` - Latest technical indicators
- `GET /api/bitcoin/onchain_metrics` - On-chain metrics
- `GET /api/bitcoin/macro_indicators` - Macroeconomic indicators

### WebSocket Events
- `price_update` - Real-time price updates
- `prediction_update` - Live prediction updates

## 🧠 AI/ML Models

### Hybrid Architecture
1. **LSTM Model**: Processes sequential price data (60-day windows)
2. **XGBoost Model**: Handles non-sequential features (on-chain, macro data)
3. **Ensemble**: Combines both models for final predictions

### Features Used
- **Technical**: SMA, RSI, MACD, Bollinger Bands, Stochastic, Williams %R
- **On-chain**: MVRV ratio, Puell Multiple, SOPR
- **Macro**: CPI, Fed Rate, DXY, Gold Price
- **Derived**: Golden Cross, RSI conditions, Volume patterns

### Model Performance
- **Accuracy**: R² > 0.7 on validation data
- **Direction Accuracy**: >60% for price direction prediction
- **Confidence Scoring**: 0-1 scale based on model agreement and data quality

## 📈 Investment Analysis

### Risk Assessment
- **Volatility Analysis**: 7-day and 30-day volatility calculations
- **Risk Levels**: Low, Medium, High based on volatility thresholds
- **Confidence Scoring**: Model agreement and data completeness

### Profit Calculations
- **Expected Return**: (Predicted Price - Current Price) / Current Price
- **Profit/Loss**: Investment Amount × Expected Return
- **Risk-Adjusted Returns**: Return per unit of risk

## 🛠️ Configuration

### Environment Variables
| Variable | Description | Default |
|----------|-------------|---------|
| `COINGECKO_API_KEY` | CoinGecko API key | Required |
| `GLASSNODE_API_KEY` | Glassnode API key | Optional |
| `DB_HOST` | Database host | localhost |
| `DB_PORT` | Database port | 5432 |
| `DB_NAME` | Database name | bitcoin_analyzer |
| `DB_USER` | Database user | postgres |
| `DB_PASSWORD` | Database password | Required |
| `SECRET_KEY` | Flask secret key | Required |
| `DEBUG` | Debug mode | False |

### Docker Compose Profiles
- **Default**: Runs core services (postgres, redis, backend, frontend)
- **ingestion**: Includes data ingestion service
- **training**: Includes model training service

## 📊 Monitoring & Logs

### Health Checks
All services include health checks:
```bash
# Check service status
docker-compose ps

# View logs
docker-compose logs -f [service_name]
```

### Log Files
- Backend logs: `./logs/`
- Database logs: Available in PostgreSQL container
- Application logs: Console output

## 🔒 Security

### API Security
- CORS enabled for frontend communication
- Input validation on all endpoints
- Rate limiting (configurable)
- Error handling without sensitive data exposure

### Database Security
- Password-protected PostgreSQL
- Network isolation via Docker networks
- No external database exposure

## 🚀 Deployment

### Production Deployment
1. **Update Environment Variables**: Set production values
2. **Configure Reverse Proxy**: Use nginx or similar
3. **SSL Certificates**: Configure HTTPS
4. **Monitoring**: Set up application monitoring
5. **Backups**: Configure database backups

### Scaling
- **Horizontal Scaling**: Add more backend instances
- **Database Scaling**: Use read replicas
- **Caching**: Implement Redis clustering
- **Load Balancing**: Use nginx or HAProxy

## 🧪 Testing

### Backend Testing
```bash
# Run tests
python -m pytest tests/

# Run with coverage
python -m pytest --cov=src tests/
```

### Frontend Testing
```bash
cd client
npm test
```

## 📚 Documentation

### API Documentation
- Swagger/OpenAPI documentation available at `/api/docs`
- Interactive API explorer
- Request/response examples

### Code Documentation
- Comprehensive docstrings
- Type hints throughout
- Architecture diagrams

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## ⚠️ Disclaimer

**This application is for educational and research purposes only. It is not financial advice. Always do your own research and consult with financial professionals before making investment decisions.**

## 🆘 Support

### Common Issues

1. **Database Connection Failed**
   - Check PostgreSQL is running
   - Verify credentials in `.env`
   - Ensure TimescaleDB extension is installed

2. **API Key Errors**
   - Verify API keys are valid
   - Check rate limits
   - Ensure keys have required permissions

3. **Model Training Fails**
   - Ensure sufficient data is available
   - Check memory requirements
   - Verify feature engineering pipeline

4. **Frontend Not Loading**
   - Check backend is running
   - Verify CORS configuration
   - Check browser console for errors

### Getting Help
- Check the logs: `docker-compose logs -f`
- Review the documentation
- Open an issue on GitHub

## 🔄 Updates

### Data Updates
- Historical data: Run `docker-compose run --rm data_ingestion`
- Model retraining: Run `docker-compose run --rm model_training`
- Real-time updates: Automatic via WebSocket

### Application Updates
```bash
# Pull latest changes
git pull origin main

# Rebuild and restart
docker-compose up --build -d
```

---

**Built with ❤️ for the Bitcoin community**
