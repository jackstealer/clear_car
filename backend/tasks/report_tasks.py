"""Celery tasks for report generation."""
import asyncio
import logging
from datetime import datetime
from typing import List, Optional
from celery import Task
from tasks.celery_app import celery_app
from database import SessionLocal
from models.report import Report
from services import rto_service, damage_service, price_service, maintenance_service, negotiate_service
import secrets

logger = logging.getLogger(__name__)


class DatabaseTask(Task):
    """Base task with database session."""
    _db = None

    @property
    def db(self):
        if self._db is None:
            self._db = SessionLocal()
        return self._db


@celery_app.task(bind=True, base=DatabaseTask, name='tasks.generate_report')
def generate_report(
    self,
    report_id: str,
    vehicle_number: str,
    photo_urls: Optional[List[str]] = None,
    listing_url: Optional[str] = None
):
    """
    Generate complete vehicle intelligence report.
    Runs all analysis tasks in parallel.
    """
    logger.info(f"Starting report generation for {report_id}")
    
    db = self.db
    
    try:
        # Get report from database
        report = db.query(Report).filter(Report.id == report_id).first()
        if not report:
            logger.error(f"Report {report_id} not found")
            return
        
        # Update status
        report.processing_started_at = datetime.now()
        report.status = 'processing'
        db.commit()
        
        # Run async tasks
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(
            _process_report(db, report, vehicle_number, photo_urls, listing_url)
        )
        loop.close()
        
        if result:
            logger.info(f"Report {report_id} completed successfully")
        else:
            logger.error(f"Report {report_id} failed")
            report.status = 'failed'
            db.commit()
            
    except Exception as e:
        logger.error(f"Error generating report {report_id}: {e}", exc_info=True)
        report = db.query(Report).filter(Report.id == report_id).first()
        if report:
            report.status = 'failed'
            db.commit()
    finally:
        db.close()


async def process_report_sync(
    report_id: str,
    vehicle_number: str,
    photo_urls: Optional[List[str]],
    listing_url: Optional[str],
    db_session
):
    """
    Synchronous version of report processing (when Celery is not available).
    """
    logger.info(f"Starting synchronous report generation for {report_id}")
    
    try:
        # Get report from database
        report = db_session.query(Report).filter(Report.id == report_id).first()
        if not report:
            logger.error(f"Report {report_id} not found")
            return
        
        # Update status
        report.processing_started_at = datetime.now()
        report.status = 'processing'
        db_session.commit()
        
        # Process report
        result = await _process_report(db_session, report, vehicle_number, photo_urls, listing_url)
        
        if result:
            logger.info(f"Report {report_id} completed successfully (sync)")
        else:
            logger.error(f"Report {report_id} failed (sync)")
            report.status = 'failed'
            db_session.commit()
            
    except Exception as e:
        logger.error(f"Error generating report {report_id} (sync): {e}", exc_info=True)
        report = db_session.query(Report).filter(Report.id == report_id).first()
        if report:
            report.status = 'failed'
            db_session.commit()


async def _process_report(
    db,
    report: Report,
    vehicle_number: str,
    photo_urls: Optional[List[str]],
    listing_url: Optional[str]
) -> bool:
    """Process all report components in parallel."""
    try:
        # Task A: Fetch RTO data
        rto_task = rto_service.fetch_vehicle_history(vehicle_number)
        
        # Task B: Analyze damage (if photos provided)
        damage_task = None
        if photo_urls and len(photo_urls) > 0:
            damage_task = damage_service.analyze_damage(photo_urls)
        
        # Wait for RTO data first (needed for price check)
        rto_data = await rto_task
        report.rto_data = rto_data
        db.commit()
        
        # Extract vehicle info for other tasks
        make = rto_data.get('make', 'Unknown')
        model = rto_data.get('model', 'Unknown')
        year = rto_data.get('year', 2020)
        fuel_type = rto_data.get('fuel_type', 'Petrol')
        
        # Task C: Check price (needs vehicle info)
        # Estimate mileage based on age if not available
        estimated_mileage = (2025 - year) * 12000  # 12k km/year average
        price_task = price_service.check_price(
            db=db,
            make=make,
            model=model,
            year=year,
            mileage=estimated_mileage,
            fuel_type=fuel_type,
            city=rto_data.get('rto_location', 'Mumbai'),
            asking_price=None  # Would extract from listing_url if provided
        )
        
        # Task D: Predict maintenance
        maintenance_task = maintenance_service.predict_maintenance_cost(
            db=db,
            make=make,
            model=model,
            year=year,
            current_mileage=estimated_mileage
        )
        
        # Wait for all tasks
        results = await asyncio.gather(
            damage_task if damage_task else asyncio.sleep(0),
            price_task,
            maintenance_task,
            return_exceptions=True
        )
        
        damage_data = results[0] if damage_task else None
        price_data = results[1] if not isinstance(results[1], Exception) else None
        maintenance_data = results[2] if not isinstance(results[2], Exception) else None
        
        # Update report with results
        if damage_data:
            report.damage_data = damage_data
            if isinstance(damage_data, dict):
                report.annotated_photo_urls = str(damage_data.get('annotated_photo_urls', []))
        
        if price_data:
            report.price_data = price_data
        
        if maintenance_data:
            report.maintenance_data = maintenance_data
        
        db.commit()
        
        # Calculate trust score
        trust_score = _calculate_trust_score(rto_data, damage_data, price_data, maintenance_data)
        report.trust_score = trust_score['grade']
        report.trust_score_numeric = trust_score['numeric_score']
        
        # Store full trust score breakdown in rto_data for now (or we could add a trust_score_data JSON column)
        if not report.rto_data:
            report.rto_data = {}
        if isinstance(report.rto_data, dict):
            report.rto_data['_trust_score_breakdown'] = trust_score
        
        # Generate negotiation script
        vehicle_info = {'make': make, 'model': model, 'year': year}
        negotiation = await negotiate_service.generate_negotiation_script(
            vehicle_info=vehicle_info,
            rto_data=rto_data or {},
            damage_data=damage_data or {},
            price_data=price_data or {},
            maintenance_data=maintenance_data or {}
        )
        
        report.negotiation_script = negotiation.get('whatsapp_message', '')
        
        # Generate share token
        report.share_token = secrets.token_urlsafe(32)
        
        # Mark as completed
        report.status = 'completed'
        report.processing_completed_at = datetime.now()
        db.commit()
        
        return True
        
    except Exception as e:
        logger.error(f"Error processing report: {e}", exc_info=True)
        return False


def _calculate_trust_score(
    rto_data: Optional[dict],
    damage_data: Optional[dict],
    price_data: Optional[dict],
    maintenance_data: Optional[dict]
) -> dict:
    """Calculate overall trust score A-F."""
    
    # RTO Score (30%)
    rto_score = 0
    if rto_data:
        if not rto_data.get('hypothecation', True):
            rto_score += 30
        if not rto_data.get('blacklist_status', True):
            rto_score += 20
        if rto_data.get('challan_count', 999) == 0:
            rto_score += 15
        if rto_data.get('owner_count', 999) == 1:
            rto_score += 15
        rto_score = min(30, rto_score)
    
    # Price Score (25%)
    price_score = 0
    if price_data:
        asking_vs_market = price_data.get('asking_vs_market_pct', 0)
        if asking_vs_market is not None:
            if asking_vs_market < 0:  # Below market
                price_score = 25
            elif asking_vs_market < 10:  # Within 10%
                price_score = 20
            elif asking_vs_market < 20:  # Within 20%
                price_score = 10
            else:
                price_score = 0
        else:
            price_score = 15  # Neutral if no asking price
    
    # Damage Score (25%)
    damage_score = 0
    if damage_data:
        overall_damage = damage_data.get('overall_damage_score', 50)
        damage_score = int(25 * (1 - (overall_damage / 100)))
    else:
        damage_score = 20  # Assume good if no photos
    
    # Maintenance Score (20%)
    maintenance_score = 0
    if maintenance_data:
        total_cost = maintenance_data.get('total_3yr_cost', 100000)
        # Lower cost = higher score
        if total_cost < 50000:
            maintenance_score = 20
        elif total_cost < 80000:
            maintenance_score = 15
        elif total_cost < 120000:
            maintenance_score = 10
        else:
            maintenance_score = 5
    
    # Calculate total
    numeric_score = rto_score + price_score + damage_score + maintenance_score
    
    # Convert to letter grade
    if numeric_score >= 85:
        grade = 'A'
    elif numeric_score >= 75:
        grade = 'B+'
    elif numeric_score >= 65:
        grade = 'B'
    elif numeric_score >= 50:
        grade = 'C'
    elif numeric_score >= 35:
        grade = 'D'
    else:
        grade = 'F'
    
    return {
        'grade': grade,
        'numeric_score': numeric_score,
        'rto_score': rto_score,
        'price_score': price_score,
        'damage_score': damage_score,
        'maintenance_score': maintenance_score
    }

