#!/bin/bash

echo "🚀 Setting up ClearCar..."

# Backend setup
echo "📦 Setting up backend..."
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create uploads directory
mkdir -p uploads

# Run database migrations
alembic upgrade head

echo "✅ Backend setup complete!"

# Frontend setup
echo "📦 Setting up frontend..."
cd ../frontend

# Install dependencies
npm install

echo "✅ Frontend setup complete!"

echo "
🎉 Setup complete!

To start the application:

1. Start PostgreSQL and Redis (or use docker-compose)
2. Backend:
   cd backend
   source venv/bin/activate
   uvicorn main:app --reload

3. Celery worker (in another terminal):
   cd backend
   source venv/bin/activate
   celery -A tasks.celery_app worker --loglevel=info

4. Frontend (in another terminal):
   cd frontend
   npm run dev

Visit http://localhost:3000
"
