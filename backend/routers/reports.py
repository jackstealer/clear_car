"""Reports router - main report generation endpoints."""
from datetime import datetime, timedelta, timezone
import logging
import uuid
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from config import settings
from database import get_db
from models.report import Report
from rate_limit import rate_limit
from schemas.common import SuccessResponse
from schemas.report import ReportCreate
from tasks.report_tasks import generate_report, run_report

logger = logging.getLogger(__name__)

router = APIRouter()

# A report still processing after this long was lost to a restart or a killed worker
STALE_AFTER = timedelta(minutes=10)


@router.post("/create", response_model=SuccessResponse, dependencies=[Depends(rate_limit)])
def create_report(
    request: ReportCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Create a new vehicle intelligence report.
    Kicks off async processing and returns immediately.
    """
    report_id = str(uuid.uuid4())
    db.add(Report(
        id=report_id,
        vehicle_number=request.vehicle_number,
        status='processing',
        created_at=datetime.now(timezone.utc)
    ))
    db.commit()

    args = (report_id, request.vehicle_number, request.photo_urls, request.asking_price)
    if settings.USE_CELERY:
        try:
            # No retries: the buyer is waiting, and the fallback below works without the queue
            generate_report.apply_async(args, retry=False)
        except Exception as e:
            logger.warning(f"Celery failed, using background task: {e}")
            background_tasks.add_task(run_report, *args)
    else:
        background_tasks.add_task(run_report, *args)

    logger.info(f"Created report {report_id}")
    return SuccessResponse(data={"report_id": report_id, "status": "processing"})


@router.get("/{report_id}", response_model=SuccessResponse)
def get_report(report_id: str, db: Session = Depends(get_db)):
    """
    Get report by ID.
    Returns partial data if still processing.
    """
    report = db.query(Report).filter(Report.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    if report.status == 'processing' and _is_stale(report):
        report.status = 'failed'
        db.commit()

    return SuccessResponse(data={**_serialize(report), "share_token": report.share_token})


@router.get("/share/{share_token}", response_model=SuccessResponse)
def get_shared_report(share_token: str, db: Session = Depends(get_db)):
    """Get report by share token (public access)."""
    report = db.query(Report).filter(Report.share_token == share_token).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    if report.status != 'completed':
        raise HTTPException(status_code=400, detail="Report not completed yet")

    # The negotiation script is the buyer's own: never expose it through a share link
    return SuccessResponse(data={**_serialize(report), "negotiation_script": None})


def _is_stale(report: Report) -> bool:
    created_at = report.created_at
    if created_at.tzinfo is None:  # SQLite drops the timezone
        created_at = created_at.replace(tzinfo=timezone.utc)
    return datetime.now(timezone.utc) - created_at > STALE_AFTER


def _serialize(report: Report) -> dict:
    """Shape a report row for the API."""
    rto_data = dict(report.rto_data) if report.rto_data else None
    breakdown = rto_data.pop('_trust_score_breakdown', None) if rto_data else None

    return {
        "report_id": report.id,
        "vehicle_number": report.vehicle_number,
        "status": report.status,
        "trust_score": breakdown,
        "rto_data": rto_data,
        "damage_data": report.damage_data,
        "price_data": report.price_data,
        "maintenance_data": report.maintenance_data,
        "negotiation_script": report.negotiation_script,
        "created_at": _iso(report.created_at),
        "processing_started_at": _iso(report.processing_started_at),
        "processing_completed_at": _iso(report.processing_completed_at),
    }


def _iso(value):
    return value.isoformat() if value else None
