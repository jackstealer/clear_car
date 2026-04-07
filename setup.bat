@echo off
echo Setting up ClearCar...

REM Backend setup
echo Setting up backend...
cd backend

REM Create virtual environment
python -m venv venv
call venv\Scripts\activate

REM Install dependencies
pip install -r requirements.txt

REM Create uploads directory
if not exist uploads mkdir uploads

REM Run database migrations
alembic upgrade head

echo Backend setup complete!

REM Frontend setup
echo Setting up frontend...
cd ..\frontend

REM Install dependencies
call npm install

echo Frontend setup complete!

echo.
echo Setup complete!
echo.
echo To start the application:
echo.
echo 1. Start PostgreSQL and Redis (or use docker-compose)
echo 2. Backend:
echo    cd backend
echo    venv\Scripts\activate
echo    uvicorn main:app --reload
echo.
echo 3. Celery worker (in another terminal):
echo    cd backend
echo    venv\Scripts\activate
echo    celery -A tasks.celery_app worker --loglevel=info
echo.
echo 4. Frontend (in another terminal):
echo    cd frontend
echo    npm run dev
echo.
echo Visit http://localhost:3000
echo.

pause
