from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.space_models import CollisionRiskSimulation, Satellite, OrbitalAnalysis, Briefing
from app.simulation.collision_risk import simulate_miss_distance
from app.services import llm_service

router = APIRouter(prefix="/risk", tags=["risk"])


class CollisionRequest(BaseModel):
    satellite_id: int
    scenario_name: str
    nominal_miss_km: float
    position_uncertainty_km: float


@router.post("/collision-simulate")
def collision_simulate(req: CollisionRequest, db: Session = Depends(get_db)):
    result = simulate_miss_distance(req.nominal_miss_km, req.position_uncertainty_km)
    record = CollisionRiskSimulation(
        satellite_id=req.satellite_id, scenario_name=req.scenario_name,
        mean_miss_distance_km=result["mean_miss_km"], p10_miss_distance_km=result["p10_miss_km"],
        p90_miss_distance_km=result["p90_miss_km"], risk_level=result["risk_level"],
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return {"simulation_id": record.id, **result}


@router.get("/satellite/{satellite_id}")
def get_risk_history(satellite_id: int, db: Session = Depends(get_db)):
    return db.query(CollisionRiskSimulation).filter(CollisionRiskSimulation.satellite_id == satellite_id).order_by(CollisionRiskSimulation.created_at.desc()).all()


class BriefingRequest(BaseModel):
    satellite_id: int


@router.post("/briefing")
def generate_briefing(req: BriefingRequest, db: Session = Depends(get_db)):
    sat = db.query(Satellite).get(req.satellite_id)
    if not sat:
        raise HTTPException(status_code=404, detail="Satellite not found")

    orbit = db.query(OrbitalAnalysis).filter(OrbitalAnalysis.satellite_id == req.satellite_id).order_by(OrbitalAnalysis.created_at.desc()).first()
    orbit_summary = f"Period: {orbit.orbital_period_min}min, Apoapsis: {orbit.apoapsis_km}km, Periapsis: {orbit.periapsis_km}km" if orbit else "No orbital analysis yet."

    risk = db.query(CollisionRiskSimulation).filter(CollisionRiskSimulation.satellite_id == req.satellite_id).order_by(CollisionRiskSimulation.created_at.desc()).first()
    risk_summary = f"Risk level: {risk.risk_level}, mean miss: {risk.mean_miss_distance_km}km, P10: {risk.p10_miss_distance_km}km" if risk else "No collision risk assessment yet."

    text = llm_service.generate_mission_briefing(sat.name, orbit_summary, risk_summary)
    record = Briefing(satellite_id=req.satellite_id, content=text)
    db.add(record)
    db.commit()
    return {"briefing": text}
