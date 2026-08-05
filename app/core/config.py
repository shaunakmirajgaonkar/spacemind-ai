"""
Central config for SpaceMind AI. 100% local, no cloud.
No internet access — cannot fetch real TLE data, live telemetry, or space
weather feeds. Orbital mechanics calculations use real physics (standard
Keplerian formulas) on user-supplied orbital elements; nothing about a
real satellite's actual position/status is fabricated.
"""
import os
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
os.environ.setdefault("OMP_NUM_THREADS", "1")

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)
DATABASE_URL = f"sqlite:///{DATA_DIR / 'spacemind.db'}"

OLLAMA_MODEL = os.getenv("SPM_OLLAMA_MODEL", "phi3")
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
API_HOST = "0.0.0.0"
API_PORT = int(os.getenv("SPM_API_PORT", "8610"))

MONTE_CARLO_TRIALS = 2000
RANDOM_STATE = 42

EARTH_MU = 398600.4418   # km^3/s^2, real standard gravitational parameter of Earth
EARTH_RADIUS_KM = 6378.137  # real equatorial radius
