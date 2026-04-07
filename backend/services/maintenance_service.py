"""Maintenance cost prediction service."""
import logging
from typing import Dict, Any, List
from sqlalchemy.orm import Session
from sqlalchemy import and_
from models.known_fault import KnownFault
import httpx
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)


async def predict_maintenance_cost(
    db: Session,
    make: str,
    model: str,
    year: int,
    current_mileage: int
) -> Dict[str, Any]:
    """
    Predict 3-year maintenance costs and known faults.
    
    Args:
        db: Database session
        make: Car manufacturer
        model: Car model
        year: Manufacturing year
        current_mileage: Current odometer reading
        
    Returns:
        Dictionary containing maintenance predictions
    """
    try:
        # Get known faults from database
        known_faults = await _get_known_faults(db, make, model, year)
        
        # Calculate maintenance costs
        car_age = 2025 - year
        costs = _calculate_maintenance_costs(make, model, car_age, current_mileage)
        
        # If no faults in DB, try scraping Team-BHP or other forums
        if not known_faults:
            known_faults = await _scrape_known_issues(make, model, year)
        
        return {
            'yr1_cost': costs['yr1'],
            'yr2_cost': costs['yr2'],
            'yr3_cost': costs['yr3'],
            'total_3yr_cost': costs['total'],
            'known_faults': known_faults,
            'breakdown': costs['breakdown']
        }
        
    except Exception as e:
        logger.error(f"Error predicting maintenance: {e}")
        return _get_fallback_maintenance_estimate(car_age, current_mileage)


async def _get_known_faults(
    db: Session,
    make: str,
    model: str,
    year: int
) -> List[Dict[str, Any]]:
    """Query known faults from database."""
    try:
        faults = db.query(KnownFault).filter(
            and_(
                KnownFault.make == make,
                KnownFault.model == model,
                KnownFault.year_from <= year,
                KnownFault.year_to >= year
            )
        ).all()
        
        return [
            {
                'description': fault.fault_description,
                'avg_fix_cost_inr': fault.avg_fix_cost_inr,
                'severity': fault.severity,
                'source': fault.source_url
            }
            for fault in faults
        ]
    except Exception as e:
        logger.error(f"Error querying known faults: {e}")
        return []


async def _scrape_known_issues(make: str, model: str, year: int) -> List[Dict[str, Any]]:
    """
    Scrape known issues from automotive forums and review sites.
    Focuses on Team-BHP, CarDekho reviews, etc.
    """
    known_issues = []
    
    try:
        # Search Team-BHP forum
        search_query = f"{make} {model} {year} problems issues"
        async with httpx.AsyncClient(timeout=10.0) as client:
            # This is a simplified example - actual implementation would need
            # proper forum scraping with authentication and rate limiting
            response = await client.get(
                f"https://www.team-bhp.com/forum/search.php",
                params={'query': search_query},
                headers={'User-Agent': 'Mozilla/5.0'}
            )
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                # Parse forum posts for common issues
                # This is placeholder - actual parsing would be more complex
                logger.info(f"Scraped Team-BHP for {make} {model}")
                
    except Exception as e:
        logger.warning(f"Could not scrape known issues: {e}")
    
    return known_issues


def _calculate_maintenance_costs(
    make: str,
    model: str,
    car_age: int,
    current_mileage: int
) -> Dict[str, Any]:
    """
    Calculate maintenance costs using industry data and segment averages.
    Based on typical service schedules and part replacement cycles.
    """
    # Determine vehicle segment
    segment = _determine_segment(make, model)
    
    # Base annual maintenance by segment (in INR)
    segment_costs = {
        'hatchback': {'base': 15000, 'parts_multiplier': 1.0},
        'sedan': {'base': 20000, 'parts_multiplier': 1.2},
        'suv': {'base': 30000, 'parts_multiplier': 1.5},
        'luxury': {'base': 50000, 'parts_multiplier': 2.0}
    }
    
    base_cost = segment_costs[segment]['base']
    parts_mult = segment_costs[segment]['parts_multiplier']
    
    # Age multiplier (older cars cost more to maintain)
    age_multiplier = 1 + (car_age * 0.1)  # 10% increase per year
    
    # Mileage-based major services
    upcoming_mileage = current_mileage + 15000  # Assume 15k km/year
    
    # Calculate year-by-year costs
    yr1_cost = int(base_cost * age_multiplier)
    yr2_cost = int(base_cost * age_multiplier * 1.1)
    yr3_cost = int(base_cost * age_multiplier * 1.2)
    
    # Add major service costs if due
    breakdown = {
        'routine_service': yr1_cost,
        'parts_replacement': 0,
        'major_service': 0
    }
    
    # Check for major service milestones
    if upcoming_mileage >= 40000 and upcoming_mileage < 60000:
        major_service_cost = int(25000 * parts_mult)
        yr1_cost += major_service_cost
        breakdown['major_service'] = major_service_cost
    
    # Check for parts replacement (brake pads, tires, battery)
    if car_age >= 3:
        parts_cost = int(20000 * parts_mult)
        yr2_cost += parts_cost
        breakdown['parts_replacement'] = parts_cost
    
    total = yr1_cost + yr2_cost + yr3_cost
    
    return {
        'yr1': yr1_cost,
        'yr2': yr2_cost,
        'yr3': yr3_cost,
        'total': total,
        'breakdown': breakdown
    }


def _determine_segment(make: str, model: str) -> str:
    """Determine vehicle segment from make and model."""
    # Luxury brands
    luxury_makes = ['BMW', 'Mercedes-Benz', 'Audi', 'Jaguar', 'Land Rover', 'Volvo']
    if make in luxury_makes:
        return 'luxury'
    
    # SUVs
    suv_models = ['Creta', 'Seltos', 'Venue', 'Nexon', 'XUV', 'Scorpio', 'Fortuner', 
                  'Innova', 'Harrier', 'Safari', 'Compass', 'Hector', 'Brezza']
    if any(suv in model for suv in suv_models):
        return 'suv'
    
    # Sedans
    sedan_models = ['City', 'Verna', 'Ciaz', 'Rapid', 'Aspire', 'Dzire', 'Amaze']
    if any(sedan in model for sedan in sedan_models):
        return 'sedan'
    
    # Default to hatchback
    return 'hatchback'


def _get_fallback_maintenance_estimate(car_age: int, current_mileage: int) -> Dict[str, Any]:
    """Fallback maintenance estimate."""
    base_cost = 20000
    age_multiplier = 1 + (car_age * 0.1)
    
    yr1 = int(base_cost * age_multiplier)
    yr2 = int(base_cost * age_multiplier * 1.1)
    yr3 = int(base_cost * age_multiplier * 1.2)
    
    return {
        'yr1_cost': yr1,
        'yr2_cost': yr2,
        'yr3_cost': yr3,
        'total_3yr_cost': yr1 + yr2 + yr3,
        'known_faults': [],
        'breakdown': {
            'routine_service': yr1,
            'parts_replacement': 0,
            'major_service': 0
        }
    }
