import json
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.space_models import MissionSchedule
from app.optimization.mission_scheduler import allocate_mission_resources

router = APIRouter(prefix="/mission", tags=["mission"])


class TaskSpec(BaseModel):
    name: str
    priority: float
    min_need: float
    max_need: float


class ScheduleRequest(BaseModel):
    tasks: list[TaskSpec]
    total_available: float
    resource_name: str = "units"


@router.post("/schedule")
def schedule(req: ScheduleRequest, db: Session = Depends(get_db)):
    tasks_dict = {t.name: {"priority": t.priority, "min_need": t.min_need, "max_need": t.max_need} for t in req.tasks}
    result = allocate_mission_resources(tasks_dict, req.total_available, req.resource_name)

    record = MissionSchedule(status=result["status"], objective_value=result["objective_value"],
                              allocation_json=json.dumps(result["allocation"]))
    db.add(record)
    db.commit()
    return result


@router.get("/history")
def history(db: Session = Depends(get_db)):
    return db.query(MissionSchedule).order_by(MissionSchedule.created_at.desc()).all()
