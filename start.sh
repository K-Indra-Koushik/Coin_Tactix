#!/bin/bash

# Bitcoin Investment Agent - Startup Script
echo "🚀 Starting Bitcoin Investment Agent..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker and try again."
    exit 1
fi

# Check if .env file exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found. Creating from template..."
    cat > .env << EOF
# API Keys (Get these from respective providers)
COINGECKO_API_KEY=YOUR_API_KEY_HERE
GLASSNODE_API_KEY=YOUR_API_KEY_HERE

# Database Configuration
DB_HOST=postgres
DB_PORT=5432
DB_NAME=bitcoin_analyzer
DB_USER=postgres
DB_PASSWORD=your_secure_password

# Flask Configuration
SECRET_KEY=your_secret_key_here
DEBUG=False

# Optional: Redis Configuration
REDIS_URL=redis://redis:6379
EOF
    echo "📝 Please edit .env file with your API keys and configuration."
    echo "   Then run this script again."
    exit 1
fi

# Create necessary directories
mkdir -p models logs

# Start the application
echo "🐳 Starting Docker containers..."
docker-compose up --build -d

# Wait for services to be ready
echo "⏳ Waiting for services to start..."
sleep 30

# Check if services are running
echo "🔍 Checking service health..."
if docker-compose ps | grep -q "Up"; then
    echo "✅ Services are running!"
    echo ""
    echo "🌐 Access the application:"
    echo "   Frontend: http://localhost:3000"
    echo "   Backend API: http://localhost:5000"
    echo "   Health Check: http://localhost:5000/api/health"
    echo ""
    echo "📊 To populate with data, run:"
    echo "   docker-compose run --rm data_ingestion"
    echo ""
    echo "🧠 To train models, run:"
    echo "   docker-compose run --rm model_training"
    echo ""
    echo "📋 To view logs:"
    echo "   docker-compose logs -f"
    echo ""
    echo "🛑 To stop the application:"
    echo "   docker-compose down"
else
    echo "❌ Some services failed to start. Check logs with:"
    echo "   docker-compose logs"
fi
