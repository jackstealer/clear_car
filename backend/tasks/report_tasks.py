"""Report generation, run by Celery or by a FastAPI background task."""
import asyncio
import logging
import secrets
from datetime import date, datetime, timezone
from pathlib import Path
from typing import List, Optional
from config import settings
from database import SessionLocal
from models.report import Report
from services import rto_service, damage_service, price_service, maintenance_service, negotiate_service
from tasks.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(name='tasks.generate_report')
def generate_report(
    report_id: str,
    vehicle_number: str,
    photo_urls: List[str],
    asking_price: Optional[int] = None
):
    """Celery entry point."""
    run_report(report_id, vehicle_number, photo_urls, asking_price)


def run_report(
    report_id: str,
    vehicle_number: str,
    photo_urls: List[str],
    asking_price: Optional[int] = None
) -> None:
    """Generate a complete report and record whether it completed or failed."""
    photo_paths = [Path(settings.UPLOAD_DIR) / Path(url).name for url in photo_urls]
    db = SessionLocal()
    try:
        report = db.query(Report).filter(Report.id == report_id).first()
        if not report:
            logger.error(f"Report {report_id} not found")
            return

        report.processing_started_at = datetime.now(timezone.utc)
        db.commit()

        try:
            completed = asyncio.run(
                _process_report(db, report, vehicle_number, photo_paths, asking_price)
            )
        except Exception as e:
            logger.error(f"Error generating report {report_id}: {e}", exc_info=True)
            db.rollback()
            completed = False

        report.status = 'completed' if completed else 'failed'
        report.processing_completed_at = datetime.now(timezone.utc)
        db.commit()
        logger.info(f"Report {report_id} {report.status}")
    finally:
        db.close()
        for path in photo_paths:
            path.unlink(missing_ok=True)


async def _process_report(
    db,
    report: Report,
    vehicle_number: str,
    photo_paths: List[Path],
    asking_price: Optional[int]
) -> bool:
    """Fill in every report section, committing each so the UI can show progress."""
    rto_data = await rto_service.fetch_vehicle_history(vehicle_number)
    if rto_data is None:
        return False
    report.rto_data = rto_data
    db.commit()

    damage_data = None
    if photo_paths:
        damage_data = damage_service.analyze_damage([str(path) for path in photo_paths])
        report.damage_data = damage_data
        db.commit()

    # Price and upkeep both depend on age, so they are left out when the year is unknown
    price_data = maintenance_data = None
    year = rto_data.get('year')
    if year:
        make, model = rto_data['make'], rto_data['model']
        estimated_mileage = max(0, date.today().year - year) * 12000  # 12k km/year average

        price_data = price_service.check_price(
            db=db,
            make=make,
            model=model,
            year=year,
            mileage=estimated_mileage,
            fuel_type=rto_data['fuel_type'],
            city=rto_data['rto_location'],
            asking_price=asking_price
        )
        report.price_data = price_data

        maintenance_data = maintenance_service.predict_maintenance_cost(
            db=db,
            make=make,
            model=model,
            year=year,
            current_mileage=estimated_mileage
        )
        report.maintenance_data = maintenance_data
        db.commit()

    trust_score = _calculate_trust_score(rto_data, damage_data, price_data, maintenance_data)
    report.trust_score = trust_score['grade']
    report.trust_score_numeric = trust_score['numeric_score']
    # A new dict: SQLAlchemy does not notice in-place changes to a JSON column
    report.rto_data = {**rto_data, '_trust_score_breakdown': trust_score}

    negotiation = await negotiate_service.generate_negotiation_script(
        rto_data=rto_data,
        damage_data=damage_data or {},
        price_data=price_data or {},
        maintenance_data=maintenance_data or {}
    )
    report.negotiation_script = negotiation['whatsapp_message'] if negotiation else None
    report.share_token = secrets.token_urlsafe(32)
    return True


def _calculate_trust_score(
    rto_data: Optional[dict],
    damage_data: Optional[dict],
    price_data: Optional[dict],
    maintenance_data: Optional[dict]
) -> dict:
    """Calculate overall trust score A-F."""

    # RTO Score (30%). Fields the provider did not return are None and earn nothing.
    rto_score = 0
    if rto_data:
        if rto_data.get('hypothecation') is False:
            rto_score += 10
        if rto_data.get('blacklist_status') is False:
            rto_score += 10
        if rto_data.get('challan_count') == 0:
            rto_score += 5
        if rto_data.get('owner_count') == 1:
            rto_score += 5

    # Price Score (25%)
    price_score = 0
    if price_data:
        asking_vs_market = price_data.get('asking_vs_market_pct')
        if asking_vs_market is None:
            price_score = 15  # Neutral if no asking price
        elif asking_vs_market < 0:  # Below market
            price_score = 25
        elif asking_vs_market < 10:  # Within 10%
            price_score = 20
        elif asking_vs_market < 20:  # Within 20%
            price_score = 10

    # Damage Score (25%)
    if damage_data and not damage_data.get('unavailable'):
        damage_score = int(25 * (1 - (damage_data['overall_damage_score'] / 100)))
    else:
        damage_score = 20  # Assume good if photos were not checked

    # Maintenance Score (20%)
    maintenance_score = 0
    if maintenance_data:
        total_cost = maintenance_data['total_3yr_cost']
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
