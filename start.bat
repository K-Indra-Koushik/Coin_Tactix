@echo off
REM Bitcoin Investment Agent - Windows Startup Script
echo 🚀 Starting Bitcoin Investment Agent...

REM Check if Docker is running
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker is not running. Please start Docker and try again.
    pause
    exit /b 1
)

REM Check if .env file exists
if not exist .env (
    echo ⚠️  .env file not found. Creating from template...
    (
        echo # API Keys ^(Get these from respective providers^)
        echo COINGECKO_API_KEY=YOUR_API_KEY_HERE
        echo GLASSNODE_API_KEY=YOUR_API_KEY_HERE
        echo.
        echo # Database Configuration
        echo DB_HOST=postgres
        echo DB_PORT=5432
        echo DB_NAME=bitcoin_analyzer
        echo DB_USER=postgres
        echo DB_PASSWORD=your_secure_password
        echo.
        echo # Flask Configuration
        echo SECRET_KEY=your_secret_key_here
        echo DEBUG=False
        echo.
        echo # Optional: Redis Configuration
        echo REDIS_URL=redis://redis:6379
    ) > .env
    echo 📝 Please edit .env file with your API keys and configuration.
    echo    Then run this script again.
    pause
    exit /b 1
)

REM Create necessary directories
if not exist models mkdir models
if not exist logs mkdir logs

REM Start the application
echo 🐳 Starting Docker containers...
docker-compose up --build -d

REM Wait for services to be ready
echo ⏳ Waiting for services to start...
timeout /t 30 /nobreak >nul

REM Check if services are running
echo 🔍 Checking service health...
docker-compose ps | findstr "Up" >nul
if %errorlevel% equ 0 (
    echo ✅ Services are running!
    echo.
    echo 🌐 Access the application:
    echo    Frontend: http://localhost:3000
    echo    Backend API: http://localhost:5000
    echo    Health Check: http://localhost:5000/api/health
    echo.
    echo 📊 To populate with data, run:
    echo    docker-compose run --rm data_ingestion
    echo.
    echo 🧠 To train models, run:
    echo    docker-compose run --rm model_training
    echo.
    echo 📋 To view logs:
    echo    docker-compose logs -f
    echo.
    echo 🛑 To stop the application:
    echo    docker-compose down
) else (
    echo ❌ Some services failed to start. Check logs with:
    echo    docker-compose logs
)

pause
