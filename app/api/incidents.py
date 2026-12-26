import os

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.db.database import SessionLocal
from app.db.models import Incident

router = APIRouter()
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
@router.get("/")
def get_all_incidents(db: Session = Depends(get_db)):
    return db.query(Incident).filter(Incident.is_false_alarm == False).order_by(Incident.timestamp.desc()).all()


@router.get("/{incident_id}/video")
def get_incident_video(incident_id: int, db: Session = Depends(get_db)):
    incident = db.get(Incident, incident_id)
    if incident is None or not os.path.isfile(incident.video_path):
        raise HTTPException(status_code=404, detail="Clip not found")
    return FileResponse(
        incident.video_path,
        media_type="video/mp4",
        filename=os.path.basename(incident.video_path),
    )
