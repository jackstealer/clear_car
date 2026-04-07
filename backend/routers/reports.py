"""Reports router - main report generation endpoints."""
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from database import get_db
from schemas.report import ReportCreate, ReportResponse, ReportStatus
from schemas.common import SuccessResponse
from models.report import Report
from datetime import datetime
import uuid
import logging
import os

logger = logging.getLogger(__name__)

router = APIRouter()

# Check if Celery should be used (set to False to always use background tasks)
USE_CELERY = os.getenv('USE_CELERY', 'false').lower() == 'true'


@router.post("/create", response_model=SuccessResponse)
async def create_report(
    request: ReportCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Create a new vehicle intelligence report.
    Kicks off async processing and returns immediately.
    """
    try:
        # Create report record
        report_id = str(uuid.uuid4())
        report = Report(
            id=report_id,
            vehicle_number=request.vehicle_number.upper(),
            status='processing',
            photo_urls=str(request.photo_urls or []),
            created_at=datetime.now()
        )
        
        db.add(report)
        db.commit()
        db.refresh(report)
        
        # Use background task (Celery disabled by default)
        if USE_CELERY:
            try:
                from tasks.report_tasks import generate_report
                generate_report.delay(
                    report_id,
                    request.vehicle_number.upper(),
                    request.photo_urls,
                    request.listing_url
                )
                logger.info(f"Created report {report_id} for vehicle {request.vehicle_number} (Celery)")
            except Exception as celery_error:
                logger.warning(f"Celery failed, using background task: {celery_error}")
                background_tasks.add_task(
                    process_report_background,
                    report_id,
                    request.vehicle_number.upper(),
                    request.photo_urls,
                    request.listing_url
                )
                logger.info(f"Created report {report_id} for vehicle {request.vehicle_number} (background task)")
        else:
            # Use FastAPI background task (default)
            background_tasks.add_task(
                process_report_background,
                report_id,
                request.vehicle_number.upper(),
                request.photo_urls,
                request.listing_url
            )
            logger.info(f"Created report {report_id} for vehicle {request.vehicle_number} (background task)")
        
        return SuccessResponse(
            data={
                "report_id": report_id,
                "status": "processing"
            }
        )
        
    except Exception as e:
        logger.error(f"Error creating report: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to create report: {str(e)}")


@router.get("/{report_id}", response_model=SuccessResponse)
async def get_report(
    report_id: str,
    db: Session = Depends(get_db)
):
    """
    Get report by ID.
    Returns partial data if still processing.
    """
    try:
        report = db.query(Report).filter(Report.id == report_id).first()
        
        if not report:
            raise HTTPException(status_code=404, detail="Report not found")
        
        # Build response
        response_data = {
            "report_id": str(report.id),
            "vehicle_number": report.vehicle_number,
            "status": report.status,
            "created_at": report.created_at.isoformat() if report.created_at else None,
            "processing_started_at": report.processing_started_at.isoformat() if report.processing_started_at else None,
            "processing_completed_at": report.processing_completed_at.isoformat() if report.processing_completed_at else None
        }
        
        # Add completed data if available
        if report.status == 'completed':
            # Extract trust score breakdown
            trust_score_data = None
            if report.trust_score:
                trust_score_data = {
                    "grade": report.trust_score,
                    "numeric_score": report.trust_score_numeric or 0,
                    "rto_score": 0,
                    "price_score": 0,
                    "damage_score": 0,
                    "maintenance_score": 0
                }
                # Try to get breakdown from rto_data
                if report.rto_data and isinstance(report.rto_data, dict):
                    breakdown = report.rto_data.get('_trust_score_breakdown', {})
                    if breakdown:
                        trust_score_data.update({
                            "rto_score": breakdown.get('rto_score', 0),
                            "price_score": breakdown.get('price_score', 0),
                            "damage_score": breakdown.get('damage_score', 0),
                            "maintenance_score": breakdown.get('maintenance_score', 0)
                        })
            
            response_data.update({
                "trust_score": trust_score_data,
                "rto_data": report.rto_data,
                "damage_data": report.damage_data,
                "price_data": report.price_data,
                "maintenance_data": report.maintenance_data,
                "negotiation_script": report.negotiation_script,
                "share_token": report.share_token
            })
        else:
            # Return partial data for processing status
            response_data.update({
                "rto_data": report.rto_data,
                "damage_data": report.damage_data,
                "price_data": report.price_data,
                "maintenance_data": report.maintenance_data
            })
        
        return SuccessResponse(data=response_data)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching report: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch report")


@router.get("/share/{share_token}", response_model=SuccessResponse)
async def get_shared_report(
    share_token: str,
    db: Session = Depends(get_db)
):
    """Get report by share token (public access)."""
    try:
        report = db.query(Report).filter(Report.share_token == share_token).first()
        
        if not report:
            raise HTTPException(status_code=404, detail="Report not found")
        
        if report.status != 'completed':
            raise HTTPException(status_code=400, detail="Report not completed yet")
        
        # Return full report data
        response_data = {
            "report_id": str(report.id),
            "vehicle_number": report.vehicle_number,
            "status": report.status,
            "trust_score": {
                "grade": report.trust_score,
                "numeric_score": report.trust_score_numeric
            },
            "rto_data": report.rto_data,
            "damage_data": report.damage_data,
            "price_data": report.price_data,
            "maintenance_data": report.maintenance_data,
            "created_at": report.created_at.isoformat() if report.created_at else None
        }
        
        return SuccessResponse(data=response_data)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching shared report: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch report")



def process_report_background(
    report_id: str,
    vehicle_number: str,
    photo_urls: list,
    listing_url: str
):
    """Background task to process report without Celery."""
    import asyncio
    from database import SessionLocal
    from tasks.report_tasks import process_report_sync
    
    db = SessionLocal()
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(
            process_report_sync(report_id, vehicle_number, photo_urls, listing_url, db)
        )
        loop.close()
    except Exception as e:
        logger.error(f"Error in background task for report {report_id}: {e}", exc_info=True)
    finally:
        db.close()
