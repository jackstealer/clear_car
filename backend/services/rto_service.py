"""RTO data service using multiple providers."""
import httpx
import logging
from datetime import datetime, date
from typing import Dict, Any, Optional
from config import settings
import json

logger = logging.getLogger(__name__)

# Try to import redis, but make it optional
try:
    import redis
    redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)
    REDIS_AVAILABLE = True
except Exception as e:
    logger.warning(f"Redis not available: {e}")
    redis_client = None
    REDIS_AVAILABLE = False


async def fetch_vehicle_history(vehicle_number: str) -> Dict[str, Any]:
    """
    Fetch vehicle history from RTO API with caching.
    Supports multiple providers: RapidAPI, InvincibleOcean, or Mock data.
    
    Args:
        vehicle_number: Vehicle registration number (e.g., MH02AB1234)
        
    Returns:
        Dictionary containing vehicle history data
    """
    # Check cache first (if Redis is available)
    cache_key = f"rto:{vehicle_number}"
    if REDIS_AVAILABLE and redis_client:
        try:
            cached_data = redis_client.get(cache_key)
            if cached_data:
                logger.info(f"Cache hit for vehicle {vehicle_number}")
                return json.loads(cached_data)
        except Exception as e:
            logger.warning(f"Redis cache read failed: {e}")
    
    # Try RapidAPI first (if configured)
    rapidapi_key = settings.RAPIDAPI_KEY
    if rapidapi_key and rapidapi_key != 'your-rapidapi-key-here':
        try:
            logger.info(f"Attempting to fetch RTO data from RapidAPI for {vehicle_number}")
            data = await _fetch_from_rapidapi(vehicle_number, rapidapi_key)
            if data:
                _cache_data(cache_key, data)
                logger.info(f"Successfully using RapidAPI data for {vehicle_number}")
                return data
        except Exception as e:
            logger.warning(f"RapidAPI failed: {e}, trying next provider")
    
    # Try InvincibleOcean (if configured and not in mock mode)
    if not settings.USE_MOCK_RTO:
        try:
            data = await _fetch_from_invincible_ocean(vehicle_number)
            if data:
                _cache_data(cache_key, data)
                return data
        except Exception as e:
            logger.warning(f"InvincibleOcean failed: {e}, falling back to mock data")
    
    # Fallback to improved mock data
    logger.info(f"Using improved mock data for {vehicle_number}")
    mock_data = _get_mock_rto_data(vehicle_number)
    _cache_data(cache_key, mock_data)
    return mock_data


async def _fetch_from_rapidapi(vehicle_number: str, api_key: str) -> Optional[Dict[str, Any]]:
    """Fetch data from RapidAPI."""
    try:
        # Log the attempt
        logger.info(f"Calling RapidAPI for vehicle: {vehicle_number}")
        logger.info(f"API Key (first 10 chars): {api_key[:10]}...")
        
        async with httpx.AsyncClient(timeout=10.0) as client:
            # Try the first common endpoint format
            url = "https://vehicle-registration-details.p.rapidapi.com/regn"
            headers = {
                "X-RapidAPI-Key": api_key,
                "X-RapidAPI-Host": "vehicle-registration-details.p.rapidapi.com"
            }
            params = {"regn_no": vehicle_number}
            
            logger.info(f"Request URL: {url}")
            logger.info(f"Request params: {params}")
            
            response = await client.get(url, headers=headers, params=params)
            
            logger.info(f"Response status: {response.status_code}")
            logger.info(f"Response body: {response.text[:200]}")
            
            response.raise_for_status()
            data = response.json()
            
            # Normalize RapidAPI response
            normalized_data = _normalize_rapidapi_response(data, vehicle_number)
            logger.info(f"Successfully fetched RTO data from RapidAPI for {vehicle_number}")
            return normalized_data
            
    except httpx.HTTPStatusError as e:
        logger.error(f"RapidAPI HTTP error for {vehicle_number}: {e.response.status_code} - {e.response.text[:200]}")
        return None
    except Exception as e:
        logger.error(f"RapidAPI error for {vehicle_number}: {e}")
        return None


async def _fetch_from_invincible_ocean(vehicle_number: str) -> Optional[Dict[str, Any]]:
    """Fetch data from InvincibleOcean API."""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(
                "https://api.invincibleocean.com/invincible/rcVerification",
                headers={
                    "clientId": settings.INVINCIBLE_OCEAN_CLIENT_ID,
                    "secretKey": settings.INVINCIBLE_OCEAN_SECRET_KEY,
                    "Content-Type": "application/json"
                },
                json={"id_number": vehicle_number}
            )
            response.raise_for_status()
            data = response.json()
            
            # Normalize InvincibleOcean response
            normalized_data = _normalize_invincible_ocean_response(data, vehicle_number)
            logger.info(f"Successfully fetched RTO data from InvincibleOcean for {vehicle_number}")
            return normalized_data
            
    except Exception as e:
        logger.error(f"InvincibleOcean error for {vehicle_number}: {e}")
        return None


def _cache_data(cache_key: str, data: Dict[str, Any]) -> None:
    """Cache data in Redis if available."""
    if REDIS_AVAILABLE and redis_client:
        try:
            redis_client.setex(cache_key, 2592000, json.dumps(data, default=str))  # 30 days
            logger.info(f"Cached data for {cache_key}")
        except Exception as e:
            logger.warning(f"Redis cache write failed: {e}")


def _normalize_rapidapi_response(api_data: Dict[str, Any], vehicle_number: str) -> Dict[str, Any]:
    """Normalize RapidAPI response to our schema."""
    # RapidAPI response structure varies, adapt as needed
    result = api_data.get("data", api_data)
    
    return {
        "vehicle_number": vehicle_number,
        "make": result.get("maker", "Unknown"),
        "model": result.get("model", "Unknown"),
        "year": int(result.get("registration_year", 2020)),
        "fuel_type": result.get("fuel_type", "Unknown"),
        "color": result.get("color", "Unknown"),
        "owner_count": int(result.get("owner_count", 1)),
        "registration_date": result.get("registration_date", ""),
        "insurance_expiry": result.get("insurance_validity", ""),
        "hypothecation": result.get("financed", "No").lower() == "yes",
        "challan_count": int(result.get("challan_count", 0)),
        "challan_amount": int(result.get("challan_amount", 0)),
        "blacklist_status": result.get("blacklist", "No").lower() == "yes",
        "fitness_upto": result.get("fitness_upto", ""),
        "vehicle_class": result.get("vehicle_class", "Unknown"),
        "rto_location": result.get("rto", "Unknown"),
        "last_fetched_at": datetime.now().isoformat()
    }


def _normalize_invincible_ocean_response(api_data: Dict[str, Any], vehicle_number: str) -> Dict[str, Any]:
    """Normalize InvincibleOcean API response to our schema."""
    result = api_data.get("result", {})
    
    # Parse owner count from serial number
    owner_serial = result.get("owner_serial_number", "1")
    owner_count = int(owner_serial) if owner_serial.isdigit() else 1
    
    # Parse hypothecation
    hypothecation_details = result.get("hypothecation_details", "")
    has_hypothecation = bool(hypothecation_details and hypothecation_details.strip())
    
    # Parse challan details
    challan_details = result.get("challan_details", {})
    challan_count = challan_details.get("count", 0) if isinstance(challan_details, dict) else 0
    challan_amount = challan_details.get("total_amount", 0) if isinstance(challan_details, dict) else 0
    
    # Parse blacklist status
    blacklist_status = result.get("blacklist_status", "").lower() == "yes"
    
    return {
        "vehicle_number": vehicle_number,
        "make": result.get("maker_model", "").split()[0] if result.get("maker_model") else "Unknown",
        "model": " ".join(result.get("maker_model", "").split()[1:]) if result.get("maker_model") else "Unknown",
        "year": int(result.get("registration_date", "")[:4]) if result.get("registration_date") else None,
        "fuel_type": result.get("fuel_type", "Unknown"),
        "color": result.get("color", "Unknown"),
        "owner_count": owner_count,
        "registration_date": result.get("registration_date"),
        "insurance_expiry": result.get("vehicle_insurance_upto"),
        "hypothecation": has_hypothecation,
        "challan_count": challan_count,
        "challan_amount": challan_amount,
        "blacklist_status": blacklist_status,
        "fitness_upto": result.get("fitness_upto"),
        "vehicle_class": result.get("vehicle_class", "Unknown"),
        "rto_location": result.get("registered_at", "Unknown"),
        "last_fetched_at": datetime.now().isoformat()
    }


def _get_mock_rto_data(vehicle_number: str) -> Dict[str, Any]:
    """Generate realistic mock RTO data for development."""
    # Extract state code from vehicle number
    state_code = vehicle_number[:2] if len(vehicle_number) >= 2 else "MH"
    
    state_map = {
        "MH": "Maharashtra",
        "DL": "Delhi",
        "KA": "Karnataka",
        "TN": "Tamil Nadu",
        "GJ": "Gujarat",
        "UP": "Uttar Pradesh",
        "RJ": "Rajasthan",
        "WB": "West Bengal"
    }
    
    # Generate varied data based on vehicle number hash
    # This makes each vehicle number return consistent but different data
    import hashlib
    hash_val = int(hashlib.md5(vehicle_number.encode()).hexdigest(), 16)
    
    # Vehicle makes and models
    vehicles = [
        ("Maruti Suzuki", "Swift", "Petrol"),
        ("Hyundai", "i20", "Petrol"),
        ("Honda", "City", "Petrol"),
        ("Tata", "Nexon", "Diesel"),
        ("Mahindra", "XUV500", "Diesel"),
        ("Toyota", "Innova", "Diesel"),
        ("Maruti Suzuki", "Baleno", "Petrol"),
        ("Hyundai", "Creta", "Diesel"),
        ("Honda", "Amaze", "Petrol"),
        ("Volkswagen", "Polo", "Petrol"),
    ]
    
    colors = ["White", "Silver", "Black", "Red", "Blue", "Grey"]
    
    # Select vehicle based on hash
    vehicle_idx = hash_val % len(vehicles)
    make, model, fuel_type = vehicles[vehicle_idx]
    
    # Generate year (2015-2022)
    year = 2015 + (hash_val % 8)
    
    # Generate owner count (1-3)
    owner_count = 1 + (hash_val % 3)
    
    # Generate color
    color = colors[hash_val % len(colors)]
    
    # Generate challan count (0-3)
    challan_count = hash_val % 4
    challan_amount = challan_count * 1000 if challan_count > 0 else 0
    
    # Generate registration date
    month = 1 + (hash_val % 12)
    day = 1 + (hash_val % 28)
    registration_date = f"{year}-{month:02d}-{day:02d}"
    
    # Calculate insurance expiry (1-2 years from now)
    insurance_year = 2025 + (hash_val % 2)
    insurance_month = 1 + (hash_val % 12)
    insurance_expiry = f"{insurance_year}-{insurance_month:02d}-{day:02d}"
    
    # Calculate fitness expiry (10 years from registration)
    fitness_year = year + 10
    fitness_upto = f"{fitness_year}-{month:02d}-{day:02d}"
    
    return {
        "vehicle_number": vehicle_number,
        "make": make,
        "model": model,
        "year": year,
        "fuel_type": fuel_type,
        "color": color,
        "owner_count": owner_count,
        "registration_date": registration_date,
        "insurance_expiry": insurance_expiry,
        "hypothecation": (hash_val % 5) == 0,  # 20% chance
        "challan_count": challan_count,
        "challan_amount": challan_amount,
        "blacklist_status": False,  # Always false for mock data
        "fitness_upto": fitness_upto,
        "vehicle_class": "Motor Car",
        "rto_location": state_map.get(state_code, "Unknown"),
        "last_fetched_at": datetime.now().isoformat()
    }
