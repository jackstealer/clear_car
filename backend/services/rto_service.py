"""RTO data service using multiple providers."""
import hashlib
import json
import logging
import re
from datetime import date, datetime, timezone
from typing import Any, Dict, Optional
import httpx
import redis
from config import is_configured, settings

logger = logging.getLogger(__name__)

# Optional cache: every call is guarded, so a missing Redis only costs a lookup
redis_client = redis.from_url(
    settings.REDIS_URL,
    decode_responses=True,
    socket_connect_timeout=1,
    socket_timeout=1
) if settings.REDIS_URL else None


async def fetch_vehicle_history(vehicle_number: str) -> Optional[Dict[str, Any]]:
    """
    Fetch vehicle history from the configured RTO providers, with caching.

    Args:
        vehicle_number: Vehicle registration number (e.g., MH02AB1234)

    Returns:
        Vehicle history, or None when no provider has it. Demo data is only
        returned with USE_MOCK_RTO on, and always carries is_mock=True.
    """
    cache_key = f"rto:{vehicle_number}"
    if redis_client:
        try:
            cached_data = redis_client.get(cache_key)
            if cached_data:
                return json.loads(cached_data)
        except Exception as e:
            logger.warning(f"Redis cache read failed: {e}")

    data = None
    if is_configured(settings.RAPIDAPI_KEY):
        data = await _fetch_from_rapidapi(vehicle_number, settings.RAPIDAPI_KEY)
    if data is None and is_configured(settings.INVINCIBLE_OCEAN_CLIENT_ID):
        data = await _fetch_from_invincible_ocean(vehicle_number)

    if data:
        _cache_data(cache_key, data)
        return data

    if settings.USE_MOCK_RTO:
        logger.warning("No RTO provider answered: returning demo data")
        return _get_mock_rto_data(vehicle_number)

    logger.error("No RTO provider returned data")
    return None


async def _fetch_from_rapidapi(vehicle_number: str, api_key: str) -> Optional[Dict[str, Any]]:
    """Fetch data from RapidAPI."""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(
                "https://vehicle-registration-details.p.rapidapi.com/regn",
                headers={
                    "X-RapidAPI-Key": api_key,
                    "X-RapidAPI-Host": "vehicle-registration-details.p.rapidapi.com"
                },
                params={"regn_no": vehicle_number}
            )
            response.raise_for_status()
            return _normalize_rapidapi_response(response.json(), vehicle_number)
    except Exception as e:
        # The type only: httpx messages can contain the vehicle number
        logger.error(f"RapidAPI lookup failed: {type(e).__name__}")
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
            return _normalize_invincible_ocean_response(response.json(), vehicle_number)
    except Exception as e:
        logger.error(f"InvincibleOcean lookup failed: {type(e).__name__}")
        return None


def _cache_data(cache_key: str, data: Dict[str, Any]) -> None:
    """Cache data in Redis if available."""
    if redis_client:
        try:
            redis_client.setex(cache_key, settings.REPORT_CACHE_TTL_SECONDS, json.dumps(data))
        except Exception as e:
            logger.warning(f"Redis cache write failed: {e}")


# Providers leave fields out. A missing field stays None ("unknown"): guessing a
# default here would tell a buyer that a car with no data has a clean record.

def _int(value: Any) -> Optional[int]:
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _yes(value: Any) -> Optional[bool]:
    if value is None or value == "":
        return None
    return str(value).strip().lower() in ("yes", "y", "true", "1")


def _year(value: Any) -> Optional[int]:
    """Find the year in 2019, '2019-04-01' or '01-Apr-2019'."""
    match = re.search(r"(?:19|20)\d{2}", str(value or ""))
    return int(match.group()) if match else None


def _normalize_rapidapi_response(api_data: Dict[str, Any], vehicle_number: str) -> Optional[Dict[str, Any]]:
    """Normalize RapidAPI response to our schema, or None if it holds no vehicle."""
    result = api_data.get("data", api_data)
    if not result or not result.get("maker"):
        return None

    return {
        "vehicle_number": vehicle_number,
        "make": result["maker"],
        "model": result.get("model") or "Unknown",
        "year": _year(result.get("registration_year") or result.get("registration_date")),
        "fuel_type": result.get("fuel_type") or "Unknown",
        "color": result.get("color") or "Unknown",
        "owner_count": _int(result.get("owner_count")),
        "registration_date": result.get("registration_date"),
        "insurance_expiry": result.get("insurance_validity"),
        "hypothecation": _yes(result.get("financed")),
        "challan_count": _int(result.get("challan_count")),
        "challan_amount": _int(result.get("challan_amount")),
        "blacklist_status": _yes(result.get("blacklist")),
        "fitness_upto": result.get("fitness_upto"),
        "vehicle_class": result.get("vehicle_class") or "Unknown",
        "rto_location": result.get("rto") or "Unknown",
        "is_mock": False,
        "last_fetched_at": datetime.now(timezone.utc).isoformat()
    }


def _normalize_invincible_ocean_response(api_data: Dict[str, Any], vehicle_number: str) -> Optional[Dict[str, Any]]:
    """Normalize InvincibleOcean response to our schema, or None if it holds no vehicle."""
    result = api_data.get("result") or {}
    make, _, model = (result.get("maker_model") or "").strip().partition(" ")
    if not make:
        return None

    hypothecation = result.get("hypothecation_details")
    challans = result.get("challan_details")
    challans = challans if isinstance(challans, dict) else {}

    return {
        "vehicle_number": vehicle_number,
        "make": make,
        "model": model or "Unknown",
        "year": _year(result.get("registration_date")),
        "fuel_type": result.get("fuel_type") or "Unknown",
        "color": result.get("color") or "Unknown",
        "owner_count": _int(result.get("owner_serial_number")),
        "registration_date": result.get("registration_date"),
        "insurance_expiry": result.get("vehicle_insurance_upto"),
        "hypothecation": None if hypothecation is None else bool(str(hypothecation).strip()),
        "challan_count": _int(challans.get("count")),
        "challan_amount": _int(challans.get("total_amount")),
        "blacklist_status": _yes(result.get("blacklist_status")),
        "fitness_upto": result.get("fitness_upto"),
        "vehicle_class": result.get("vehicle_class") or "Unknown",
        "rto_location": result.get("registered_at") or "Unknown",
        "is_mock": False,
        "last_fetched_at": datetime.now(timezone.utc).isoformat()
    }


def _get_mock_rto_data(vehicle_number: str) -> Dict[str, Any]:
    """Generate demo RTO data for development, marked is_mock."""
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
    insurance_year = date.today().year + 1 + (hash_val % 2)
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
        "is_mock": True,
        "last_fetched_at": datetime.now(timezone.utc).isoformat()
    }
