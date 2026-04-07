# 🚗 ClearCar - AI-Powered Used Car Intelligence Platform

ClearCar is a comprehensive full-stack application that provides AI-powered insights for used car buyers in India. Get instant vehicle history, trust scores, price estimates, and negotiation strategies.

## ✨ Features

- **Vehicle History Reports**: Comprehensive RTO data including ownership, challans, and registration details
- **Trust Score**: AI-calculated trust score based on vehicle history
- **Price Estimation**: Market-based price recommendations using XGBoost
- **Damage Detection**: YOLOv8-powered visual damage assessment
- **Maintenance Costs**: Predicted maintenance expenses
- **Negotiation Scripts**: AI-generated negotiation strategies
- **Real-time Updates**: Live report generation status
- **Report Sharing**: Shareable vehicle reports

## 🛠️ Tech Stack

### Backend
- **Framework**: FastAPI (Python 3.9+)
- **Database**: SQLite with SQLAlchemy ORM
- **ML Models**: YOLOv8 (damage detection), XGBoost (price prediction)
- **Task Queue**: Celery with Redis (optional)
- **APIs**: RapidAPI integration for RTO data

### Frontend
- **Framework**: Next.js 14 with App Router
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **Animations**: Framer Motion
- **State Management**: TanStack Query (React Query)
- **UI Components**: Custom components with Radix UI primitives

## 📋 Prerequisites

- Python 3.9 or higher
- Node.js 18 or higher
- npm or yarn
- Git

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd clearcar
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Edit .env and add your API keys
# At minimum, set DATABASE_URL and other required variables

# Initialize database
python init_db.py

# Run backend server
cd ..
python run_backend.py
```

Backend will be available at: http://localhost:8000

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Copy environment file
cp .env.example .env.local

# Edit .env.local and set NEXT_PUBLIC_API_URL=http://localhost:8000

# Run frontend server
cd ..
python run_frontend.py
```

Frontend will be available at: http://localhost:3000

## 🔧 Configuration

### Backend Environment Variables

Create `backend/.env` file:

```env
# Database
DATABASE_URL=sqlite:///./clearcar.db
REDIS_URL=redis://localhost:6379/0

# API Keys
RAPIDAPI_KEY=your-rapidapi-key-here
OPENAI_API_KEY=your-openai-key-here

# Application Settings
USE_CELERY=false
USE_MOCK_RTO=false
MAX_PHOTOS_PER_REPORT=6

# Security
SECRET_KEY=your-secret-key-here
CORS_ORIGINS=http://localhost:3000
```

### Frontend Environment Variables

Create `frontend/.env.local` file:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## 📚 API Documentation

Once the backend is running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 🗂️ Project Structure

```
clearcar/
├── backend/
│   ├── models/          # Database models
│   ├── routers/         # API endpoints
│   ├── services/        # Business logic
│   ├── schemas/         # Pydantic schemas
│   ├── tasks/           # Background tasks
│   ├── ml/              # ML models
│   └── main.py          # FastAPI application
├── frontend/
│   ├── app/             # Next.js app router pages
│   ├── components/      # React components
│   ├── lib/             # Utilities and API client
│   └── types/           # TypeScript types
├── docker-compose.yml   # Docker configuration
└── README.md
```

## 🔑 Getting API Keys

### RapidAPI (for RTO Data)
1. Sign up at [RapidAPI](https://rapidapi.com/)
2. Subscribe to a Vehicle Information API
3. Copy your API key to `backend/.env`

See `FREE_RTO_API_OPTIONS.txt` for detailed instructions.

## 🐳 Docker Deployment

```bash
# Build and run with Docker Compose
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## 🧪 Testing

### Backend Tests
```bash
cd backend
pytest
```

### Frontend Tests
```bash
cd frontend
npm test
```

## 📖 Usage

1. Open http://localhost:3000
2. Enter a vehicle registration number (e.g., DL01AB1234)
3. Click "Generate Report"
4. Wait for the report to be generated (~8 seconds)
5. View comprehensive vehicle insights

## 🎯 Features in Detail

### Trust Score Calculation
- Based on ownership history
- Challan records
- Insurance status
- Hypothecation status
- Vehicle age and condition

### Price Estimation
- Market data analysis
- Vehicle condition assessment
- Location-based pricing
- Depreciation calculation

### Damage Detection
- YOLOv8-based image analysis
- Multiple damage categories
- Severity assessment
- Repair cost estimation

## 🔒 Security

- Environment variables for sensitive data
- CORS configuration
- Input validation
- SQL injection prevention
- XSS protection

## 🚧 Development Mode

The application uses mock data by default for development:
- Set `USE_MOCK_RTO=true` in backend/.env
- Mock data varies per vehicle number
- Perfect for testing and demos

## 📝 License

This project is private and proprietary.

## 👥 Contributing

This is a private project. For questions or issues, contact the project owner.

## 🐛 Troubleshooting

### Backend won't start
- Check Python version (3.9+)
- Verify all dependencies installed
- Check .env file configuration
- Ensure database is initialized

### Frontend won't start
- Check Node.js version (18+)
- Delete node_modules and reinstall
- Check .env.local configuration
- Verify backend is running

### Reports not generating
- Check backend logs
- Verify API keys in .env
- Check database connection
- Ensure background tasks are running

## 📞 Support

For detailed setup instructions, see:
- `SETUP_GUIDE.txt` - Complete setup guide
- `PRODUCTION_SETUP.txt` - Production deployment
- `FREE_RTO_API_OPTIONS.txt` - API configuration
- `WHATS_WORKING_NOW.txt` - Current status

## 🎉 Acknowledgments

- FastAPI for the amazing backend framework
- Next.js for the powerful frontend framework
- YOLOv8 for damage detection
- RapidAPI for vehicle data access

---

Made with ❤️ for used car buyers in India
