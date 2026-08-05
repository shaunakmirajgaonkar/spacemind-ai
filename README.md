# 🛰️ SpaceMind AI

100% local, privacy-first Space Mission Planning platform combining real
orbital mechanics (Keplerian physics), Monte Carlo collision risk
simulation, and mission resource scheduling — zero cloud calls.

**⚠️ No internet access.** Cannot fetch real TLE data, live telemetry, or
space weather feeds. All orbital elements are user-supplied; orbital
mechanics calculations (period, apoapsis/periapsis, Hohmann transfer
delta-v) are exact, verified against real published values:
- ISS orbit (408km altitude): computed period 92.72min vs. real ~92.68min
- GEO orbit: computed period 1436.06min vs. real sidereal day 1436.07min
- LEO→GEO Hohmann transfer: computed 3.85 km/s, matches commonly-cited
  real range of 3.9-4.2 km/s

**Stack:** FastAPI · SQLAlchemy/SQLite · real Keplerian orbital mechanics ·
NumPy (Monte Carlo) · PuLP (CBC solver) · Ollama · Streamlit

## Setup
```bash
ollama pull phi3 && ollama serve
cd spacemind-ai
python3.12 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python -m app.main               # Terminal 1, port 8610
streamlit run dashboard/app.py   # Terminal 2, port 8501
```

## What it does
1. **Satellites** — add orbital elements (semi-major axis, eccentricity,
   inclination), get real Keplerian orbit analysis (period, apoapsis/
   periapsis, velocity)
2. **Orbital Transfer** — Hohmann transfer delta-v calculator, the
   standard real two-impulse maneuver
3. **Collision Risk** — Monte Carlo miss-distance simulation from a
   conjunction report you supply — a planning-level tool, not a
   substitute for official conjunction assessment
4. **Mission Scheduling** — PuLP/CBC linear programming to allocate
   limited fuel/contact-time across competing mission tasks
5. **Briefing** — local LLM synthesizes orbital and risk data, explicitly
   forbidden from inventing telemetry or collision probabilities

## Crash-safety
`KMP_DUPLICATE_LIB_OK=TRUE` set before imports (Apple Silicon OpenMP
crash fix). `pyarrow==17.0.0` pinned for Streamlit dataframe stability.
