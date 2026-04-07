"""Price checking service using ML model and real-time scraping."""
import logging
from typing import Dict, Any, List, Optional
from pathlib import Path
import joblib
import numpy as np
from sqlalchemy.orm import Session
from sqlalchemy import and_
from models.listing_cache import ListingCache
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

# Lazy load model
_price_model = None
_label_encoders = None


def _load_model():
    """Lazy load XGBoost price model."""
    global _price_model, _label_encoders
    if _price_model is None:
        try:
            model_path = Path(settings.PRICE_MODEL_PATH)
            if model_path.exists():
                model_data = joblib.load(model_path)
                _price_model = model_data['model']
                _label_encoders = model_data['encoders']
                logger.info("Loaded price prediction model")
            else:
                logger.warning("Price model not found - using fallback estimation")
        except Exception as e:
            logger.error(f"Error loading price model: {e}")
    return _price_model, _label_encoders


async def check_price(
    db: Session,
    make: str,
    model: str,
    year: int,
    mileage: int,
    fuel_type: str,
    city: str,
    asking_price: Optional[int] = None
) -> Dict[str, Any]:
    """
    Check if price is fair using ML model and market comparisons.
    
    Args:
        db: Database session
        make: Car manufacturer
        model: Car model
        year: Manufacturing year
        mileage: Kilometers driven
        fuel_type: Fuel type (Petrol/Diesel/CNG/Electric)
        city: City location
        asking_price: Seller's asking price (optional)
        
    Returns:
        Dictionary containing price analysis
    """
    try:
        # Get ML prediction
        fair_price = await _predict_price(make, model, year, mileage, fuel_type, city)
        
        # Get similar listings from database
        similar_listings = _get_similar_listings(db, make, model, year, mileage, fuel_type, city)
        
        # Calculate market percentile
        if similar_listings:
            prices = [listing['asking_price'] for listing in similar_listings]
            market_percentile = _calculate_percentile(fair_price, prices)
        else:
            market_percentile = 50  # Default to median
        
        # Determine verdict
        verdict = "fair"
        asking_vs_market_pct = None
        
        if asking_price:
            diff_pct = ((asking_price - fair_price) / fair_price) * 100
            asking_vs_market_pct = round(diff_pct, 1)
            
            if diff_pct > 15:
                verdict = "overpriced"
            elif diff_pct < -10:
                verdict = "underpriced"
            else:
                verdict = "fair"
        
        # Get price trend (mock for now - would need historical data)
        price_trend = _get_price_trend(make, model, year)
        
        return {
            'fair_price_inr': int(fair_price),
            'asking_price_inr': asking_price,
            'asking_vs_market_pct': asking_vs_market_pct,
            'market_percentile': market_percentile,
            'similar_listings': similar_listings[:10],  # Top 10
            'price_trend_6m': price_trend,
            'verdict': verdict,
            'confidence': 'high' if len(similar_listings) >= 5 else 'medium' if len(similar_listings) >= 2 else 'low'
        }
        
    except Exception as e:
        logger.error(f"Error checking price: {e}")
        # Return fallback estimation
        return _get_fallback_price_estimate(make, model, year, mileage, asking_price)


async def _predict_price(
    make: str,
    model: str,
    year: int,
    mileage: int,
    fuel_type: str,
    city: str
) -> float:
    """Predict fair price using ML model."""
    price_model, encoders = _load_model()
    
    if price_model is None:
        # Fallback: simple depreciation model
        return _simple_price_estimation(make, model, year, mileage, fuel_type)
    
    try:
        # Prepare features
        car_age = 2025 - year
        
        # Encode categorical features
        make_enc = encoders['make'].transform([make])[0] if 'make' in encoders else 0
        model_enc = encoders['model'].transform([model])[0] if 'model' in encoders else 0
        fuel_enc = encoders['fuel'].transform([fuel_type])[0] if 'fuel' in encoders else 0
        city_enc = encoders['city'].transform([city])[0] if 'city' in encoders else 0
        
        # Create feature vector
        features = np.array([[
            make_enc,
            model_enc,
            car_age,
            mileage,
            fuel_enc,
            city_enc
        ]])
        
        # Predict
        predicted_price = price_model.predict(features)[0]
        return max(50000, predicted_price)  # Minimum 50k INR
        
    except Exception as e:
        logger.error(f"Error in ML prediction: {e}")
        return _simple_price_estimation(make, model, year, mileage, fuel_type)


def _simple_price_estimation(make: str, model: str, year: int, mileage: int, fuel_type: str) -> float:
    """
    Simple depreciation-based price estimation as fallback.
    Uses industry-standard depreciation rates.
    """
    # Base prices by segment (in INR)
    segment_base_prices = {
        'Maruti Suzuki': {'Alto': 400000, 'Swift': 700000, 'Baleno': 900000, 'Vitara Brezza': 1200000},
        'Hyundai': {'i10': 500000, 'i20': 800000, 'Creta': 1500000, 'Venue': 1100000},
        'Honda': {'City': 1200000, 'Amaze': 800000, 'Jazz': 900000},
        'Toyota': {'Innova': 2000000, 'Fortuner': 3500000},
        'Tata': {'Tiago': 600000, 'Nexon': 1000000, 'Harrier': 1800000},
        'Mahindra': {'Scorpio': 1500000, 'XUV500': 1800000, 'Thar': 1400000}
    }
    
    # Get base price
    base_price = 800000  # Default
    if make in segment_base_prices and model in segment_base_prices[make]:
        base_price = segment_base_prices[make][model]
    
    # Apply depreciation (15% first year, 10% subsequent years)
    car_age = 2025 - year
    if car_age == 0:
        depreciation = 0
    elif car_age == 1:
        depreciation = 0.15
    else:
        depreciation = 0.15 + (0.10 * (car_age - 1))
    
    depreciation = min(depreciation, 0.70)  # Max 70% depreciation
    
    # Apply mileage adjustment (every 10k km reduces value by 1%)
    mileage_factor = 1 - (mileage / 1000000)  # 1% per 10k km
    mileage_factor = max(0.5, mileage_factor)  # Min 50% of value
    
    # Diesel premium
    fuel_multiplier = 1.15 if fuel_type.lower() == 'diesel' else 1.0
    
    estimated_price = base_price * (1 - depreciation) * mileage_factor * fuel_multiplier
    
    return max(50000, estimated_price)


def _get_similar_listings(
    db: Session,
    make: str,
    model: str,
    year: int,
    mileage: int,
    fuel_type: str,
    city: str,
    limit: int = 20
) -> List[Dict[str, Any]]:
    """Query database for similar car listings."""
    try:
        # Query with flexible matching
        query = db.query(ListingCache).filter(
            and_(
                ListingCache.make == make,
                ListingCache.model == model,
                ListingCache.year.between(year - 1, year + 1),
                ListingCache.mileage.between(mileage - 20000, mileage + 20000),
                ListingCache.fuel_type == fuel_type
            )
        ).order_by(ListingCache.scraped_at.desc()).limit(limit)
        
        listings = query.all()
        
        return [
            {
                'make': listing.make,
                'model': listing.model,
                'year': listing.year,
                'mileage': listing.mileage,
                'asking_price': listing.asking_price,
                'city': listing.city,
                'platform': listing.platform,
                'listing_url': listing.listing_url
            }
            for listing in listings
        ]
    except Exception as e:
        logger.error(f"Error querying similar listings: {e}")
        return []


def _calculate_percentile(value: float, values: List[float]) -> int:
    """Calculate percentile of value in list."""
    if not values:
        return 50
    sorted_values = sorted(values)
    position = sum(1 for v in sorted_values if v <= value)
    percentile = (position / len(sorted_values)) * 100
    return int(percentile)


def _get_price_trend(make: str, model: str, year: int) -> List[Dict[str, Any]]:
    """Get 6-month price trend (mock data - would need historical tracking)."""
    # This would ideally query historical price data
    # For now, return mock trend showing typical depreciation
    base_price = 800000
    trend = []
    
    for i in range(6, 0, -1):
        month_ago = datetime.now() - timedelta(days=30 * i)
        # Simulate 1% monthly depreciation
        price = base_price * (1 + (0.01 * i))
        trend.append({
            'month': month_ago.strftime('%b %Y'),
            'avg_price': int(price)
        })
    
    return trend


def _get_fallback_price_estimate(
    make: str,
    model: str,
    year: int,
    mileage: int,
    asking_price: Optional[int]
) -> Dict[str, Any]:
    """Fallback price estimate when model fails."""
    fair_price = int(_simple_price_estimation(make, model, year, mileage, 'Petrol'))
    
    verdict = "fair"
    asking_vs_market_pct = None
    
    if asking_price:
        diff_pct = ((asking_price - fair_price) / fair_price) * 100
        asking_vs_market_pct = round(diff_pct, 1)
        
        if diff_pct > 15:
            verdict = "overpriced"
        elif diff_pct < -10:
            verdict = "underpriced"
    
    return {
        'fair_price_inr': fair_price,
        'asking_price_inr': asking_price,
        'asking_vs_market_pct': asking_vs_market_pct,
        'market_percentile': 50,
        'similar_listings': [],
        'price_trend_6m': [],
        'verdict': verdict,
        'confidence': 'low'
    }


# Import settings at the end to avoid circular import
from config import settings
