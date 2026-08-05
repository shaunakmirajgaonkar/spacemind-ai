from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.space_models import Satellite, OrbitalAnalysis
from app.orbital.mechanics import compute_orbit_summary, hohmann_transfer_delta_v

router = APIRouter(prefix="/satellites", tags=["satellites"])


class SatelliteCreate(BaseModel):
    name: str
    semi_major_axis_km: float
    eccentricity: float
    inclination_deg: float
    fuel_remaining_kg: float = 0.0
    mission_type: str = ""


@router.post("/")
def create_satellite(s: SatelliteCreate, db: Session = Depends(get_db)):
    record = Satellite(**s.dict())
    db.add(record)
    db.commit()
    db.refresh(record)

    orbit = compute_orbit_summary(record.semi_major_axis_km, record.eccentricity)
    analysis = OrbitalAnalysis(
        satellite_id=record.id, orbital_period_min=orbit["orbital_period_min"],
        apoapsis_km=orbit["apoapsis_km"], periapsis_km=orbit["periapsis_km"],
        orbital_velocity_km_s=orbit["velocity_at_periapsis_km_s"],
    )
    db.add(analysis)
    db.commit()

    return {"satellite": {"id": record.id, "name": record.name, "semi_major_axis_km": record.semi_major_axis_km,
                          "eccentricity": record.eccentricity, "inclination_deg": record.inclination_deg,
                          "fuel_remaining_kg": record.fuel_remaining_kg, "mission_type": record.mission_type},
            "orbit_summary": orbit}


@router.get("/")
def list_satellites(db: Session = Depends(get_db)):
    return db.query(Satellite).order_by(Satellite.created_at.desc()).all()


@router.get("/{satellite_id}/orbit")
def get_orbit(satellite_id: int, db: Session = Depends(get_db)):
    sat = db.query(Satellite).get(satellite_id)
    if not sat:
        raise HTTPException(status_code=404, detail="Satellite not found")
    return compute_orbit_summary(sat.semi_major_axis_km, sat.eccentricity)


class TransferRequest(BaseModel):
    r1_km: float
    r2_km: float


@router.post("/hohmann-transfer")
def hohmann_transfer(req: TransferRequest):
    return hohmann_transfer_delta_v(req.r1_km, req.r2_km)
