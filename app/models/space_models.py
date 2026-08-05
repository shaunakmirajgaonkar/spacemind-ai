from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Float

from app.core.database import Base


class Satellite(Base):
    __tablename__ = "satellites"
    id = Column(Integer, primary_key=True)
    name = Column(String(255))
    semi_major_axis_km = Column(Float)     # a
    eccentricity = Column(Float)           # e
    inclination_deg = Column(Float)        # i
    fuel_remaining_kg = Column(Float, default=0.0)
    mission_type = Column(String(100), default="")
    created_at = Column(DateTime, default=datetime.utcnow)


class OrbitalAnalysis(Base):
    __tablename__ = "orbital_analyses"
    id = Column(Integer, primary_key=True)
    satellite_id = Column(Integer)
    orbital_period_min = Column(Float)
    apoapsis_km = Column(Float)
    periapsis_km = Column(Float)
    orbital_velocity_km_s = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)


class CollisionRiskSimulation(Base):
    __tablename__ = "collision_risk_simulations"
    id = Column(Integer, primary_key=True)
    satellite_id = Column(Integer)
    scenario_name = Column(String(255))
    mean_miss_distance_km = Column(Float)
    p10_miss_distance_km = Column(Float)
    p90_miss_distance_km = Column(Float)
    risk_level = Column(String(20))
    created_at = Column(DateTime, default=datetime.utcnow)


class MissionSchedule(Base):
    __tablename__ = "mission_schedules"
    id = Column(Integer, primary_key=True)
    status = Column(String(20), default="pending")
    objective_value = Column(Float, nullable=True)
    allocation_json = Column(Text, default="{}")
    created_at = Column(DateTime, default=datetime.utcnow)


class Briefing(Base):
    __tablename__ = "briefings"
    id = Column(Integer, primary_key=True)
    satellite_id = Column(Integer)
    content = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
