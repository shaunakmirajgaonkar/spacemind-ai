import os
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
os.environ.setdefault("OMP_NUM_THREADS", "1")

import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
import streamlit as st

API = "http://localhost:8610"
st.set_page_config(page_title="SpaceMind AI", page_icon="🛰️", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
.stApp { background: linear-gradient(180deg, #0B0F2E 0%, #1A1F4A 50%, #0B0F2E 100%); }
[data-testid="stSidebar"] { background: linear-gradient(180deg, #131A44 0%, #0B0F2E 100%); border-right: 1px solid rgba(124,140,255,0.2); }
h1, h2, h3 { color: #E8ECFF !important; font-weight: 800 !important; }
p, span, label, div { color: #C4CBF5; }
.sp-card { background: rgba(255,255,255,0.05); border: 1px solid rgba(124,140,255,0.2); box-shadow: 0 4px 14px rgba(0,0,0,0.3);
    border-radius: 16px; padding: 1.2rem 1.4rem; margin-bottom: 1rem; color: #E8ECFF; }
.sp-badge { display: inline-block; padding: 4px 12px; border-radius: 999px; font-size: 0.75rem; font-weight: 700; }
.badge-online { background: #00E5A0; color: #0B0F2E; } .badge-offline { background: #FF5C7A; color: white; }
.badge-high { background: #FF3B5C; color: white; } .badge-moderate { background: #FFB020; color: #0B0F2E; } .badge-low { background: #00E5A0; color: #0B0F2E; }
.metric-gradient { background: linear-gradient(135deg, #6C5CE7 0%, #00CEC9 100%); border-radius: 16px;
    padding: 1rem 1.2rem; color: white; box-shadow: 0 6px 18px rgba(108,92,231,0.4); }
.metric-gradient h3, .metric-gradient div { color: white !important; }
.stButton>button { background: linear-gradient(135deg, #6C5CE7, #00CEC9); color: white; border: none; border-radius: 10px; font-weight: 600; }
</style>
""", unsafe_allow_html=True)


def api_get(path, timeout=15, **params):
    try:
        r = requests.get(f"{API}{path}", params=params, timeout=timeout)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        st.error(f"Backend not reachable at {API}. Is `python -m app.main` running? ({e})")
        return None


def api_post(path, json=None, timeout=60):
    try:
        r = requests.post(f"{API}{path}", json=json, timeout=timeout)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        st.error(f"Request failed: {e}")
        return None


def render_orbit_diagram(sma, ecc):
    theta = np.linspace(0, 2 * np.pi, 200)
    b = sma * np.sqrt(1 - ecc ** 2)
    c = sma * ecc
    x = sma * np.cos(theta) - c
    y = b * np.sin(theta)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=x, y=y, mode="lines", line=dict(color="#00CEC9", width=2), name="Orbit path"))
    fig.add_trace(go.Scatter(x=[0], y=[0], mode="markers", marker=dict(size=20, color="#6C5CE7"), name="Earth"))
    fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#E8ECFF",
                       xaxis=dict(showgrid=False, zeroline=False, scaleanchor="y"), yaxis=dict(showgrid=False, zeroline=False),
                       height=450, title="Orbit shape (to scale)")
    return fig


with st.sidebar:
    st.markdown("## 🛰️ SpaceMind AI")
    st.caption("100% local • space mission planning")
    health = api_get("/health") or {}
    badge = '<span class="sp-badge badge-online">● LLM Online</span>' if health.get("llm_available") else '<span class="sp-badge badge-offline">● LLM Offline</span>'
    st.markdown(badge, unsafe_allow_html=True)
    st.divider()
    page = st.radio("Navigate", ["🛰️ Satellites", "🔥 Orbital Transfer", "☄️ Collision Risk", "⛽ Mission Scheduling", "📋 Briefing"], label_visibility="collapsed")
    st.divider()
    st.caption("Backend: FastAPI · Orbital Mechanics: real Keplerian physics · Simulation: Monte Carlo · Optimization: PuLP/CBC · LLM: Ollama")
    st.caption("⚠️ No internet access — real TLE/telemetry data must be entered by you. Orbital physics is exact; satellite status is not fabricated.")

if "satellite_id" not in st.session_state:
    st.session_state.satellite_id = None
    st.session_state.satellite_name = None

if page == "🛰️ Satellites":
    st.title("🛰️ Satellites")
    st.caption("Add a satellite with real orbital elements — orbital mechanics computed via standard Keplerian physics.")
    with st.form("sat_form"):
        name = st.text_input("Satellite name", placeholder="e.g. ISS-like Sat")
        c1, c2 = st.columns(2)
        sma = c1.number_input("Semi-major axis (km)", value=6786.0, help="Earth radius (~6378km) + orbital altitude")
        ecc = c2.number_input("Eccentricity (0=circular)", value=0.0004, format="%.4f", min_value=0.0, max_value=0.99)
        c3, c4 = st.columns(2)
        incl = c3.number_input("Inclination (degrees)", value=51.6)
        fuel = c4.number_input("Fuel remaining (kg)", value=200.0)
        mission_type = st.text_input("Mission type", placeholder="e.g. earth_observation")
        if st.form_submit_button("🛰️ Add satellite"):
            res = api_post("/satellites/", json={"name": name, "semi_major_axis_km": sma, "eccentricity": ecc,
                                                   "inclination_deg": incl, "fuel_remaining_kg": fuel, "mission_type": mission_type})
            if res:
                st.session_state.satellite_id = res["satellite"]["id"]
                st.session_state.satellite_name = res["satellite"]["name"]
                orbit = res["orbit_summary"]
                c1, c2, c3, c4 = st.columns(4)
                for col, label, val in zip([c1, c2, c3, c4], ["Period (min)", "Apoapsis alt (km)", "Periapsis alt (km)", "Velocity (km/s)"],
                                             [orbit["orbital_period_min"], orbit["apoapsis_altitude_km"], orbit["periapsis_altitude_km"], orbit["velocity_at_periapsis_km_s"]]):
                    with col:
                        st.markdown(f'<div class="metric-gradient"><h3>{val}</h3>{label}</div>', unsafe_allow_html=True)
                fig = render_orbit_diagram(sma, ecc)
                st.plotly_chart(fig, use_container_width=True)

    st.subheader("📋 All satellites")
    sats = api_get("/satellites/") or []
    if sats:
        df = pd.DataFrame(sats)[["id", "name", "semi_major_axis_km", "eccentricity", "inclination_deg", "fuel_remaining_kg", "mission_type"]].astype(str)
        st.dataframe(df, use_container_width=True, hide_index=True)
        ids = {f"{s['name']} (id={s['id']})": s for s in sats}
        chosen = st.selectbox("Set active satellite", list(ids.keys()))
        if st.button("Set active"):
            s = ids[chosen]
            st.session_state.satellite_id = s["id"]
            st.session_state.satellite_name = s["name"]
            st.success(f"Active satellite: {s['name']}")

elif page == "🔥 Orbital Transfer":
    st.title("🔥 Hohmann Transfer Calculator")
    st.caption("Real, standard two-impulse orbit-raise/lower calculation — the most fuel-efficient transfer between coplanar circular orbits.")
    c1, c2 = st.columns(2)
    r1 = c1.number_input("Initial orbit radius (km, from Earth center)", value=6778.137, help="e.g. LEO ≈ 6778km (400km altitude + Earth radius)")
    r2 = c2.number_input("Target orbit radius (km, from Earth center)", value=42164.0, help="e.g. GEO ≈ 42164km")
    if st.button("🔥 Compute transfer"):
        res = api_post("/satellites/hohmann-transfer", json={"r1_km": r1, "r2_km": r2})
        if res:
            c1, c2, c3, c4 = st.columns(4)
            for col, label, val in zip([c1, c2, c3, c4], ["Δv burn 1 (km/s)", "Δv burn 2 (km/s)", "Total Δv (km/s)", "Transfer time (min)"],
                                         [res["delta_v1_km_s"], res["delta_v2_km_s"], res["total_delta_v_km_s"], res["transfer_time_min"]]):
                with col:
                    st.markdown(f'<div class="metric-gradient"><h3>{val}</h3>{label}</div>', unsafe_allow_html=True)
            st.caption("This is exact two-body Hohmann transfer physics — real orbital mechanics, not an estimate.")

elif page == "☄️ Collision Risk":
    st.title("☄️ Collision Risk Simulation")
    st.caption("Monte Carlo miss-distance simulation from a conjunction report you provide — a simplified planning tool, not a substitute for official conjunction assessment (e.g. Space-Track/18th SDS).")
    if not st.session_state.satellite_id:
        st.info("Add or select a satellite first.")
    else:
        st.caption(f"Active satellite: **{st.session_state.satellite_name}**")
        scenario_name = st.text_input("Scenario name", placeholder="e.g. debris_conjunction_1")
        nominal_miss = st.number_input("Nominal miss distance (km, from conjunction report)", value=0.5, min_value=0.0)
        uncertainty = st.number_input("Combined position uncertainty (km, 1-sigma)", value=0.3, min_value=0.0)
        if st.button("☄️ Run simulation"):
            res = api_post("/risk/collision-simulate", json={"satellite_id": st.session_state.satellite_id, "scenario_name": scenario_name,
                                                               "nominal_miss_km": nominal_miss, "position_uncertainty_km": uncertainty})
            if res:
                badge_class = {"HIGH": "badge-high", "MODERATE": "badge-moderate", "LOW": "badge-low"}[res["risk_level"]]
                st.markdown(f'<div class="sp-card"><span class="sp-badge {badge_class}">{res["risk_level"]} RISK</span></div>', unsafe_allow_html=True)
                c1, c2, c3, c4 = st.columns(4)
                for col, label, val in zip([c1, c2, c3, c4], ["Mean miss (km)", "P10 miss (km)", "P90 miss (km)", "P(within 1km)"],
                                             [res["mean_miss_km"], res["p10_miss_km"], res["p90_miss_km"], res["probability_within_1km"]]):
                    with col:
                        st.markdown(f'<div class="metric-gradient"><h3>{val}</h3>{label}</div>', unsafe_allow_html=True)
                fig = px.histogram(x=res["samples"], nbins=40, title="Miss distance distribution (Monte Carlo)", color_discrete_sequence=["#00CEC9"])
                fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#E8ECFF")
                st.plotly_chart(fig, use_container_width=True)

elif page == "⛽ Mission Scheduling":
    st.title("⛽ Mission Resource Scheduling")
    st.caption("Optimally allocate a limited resource (fuel, contact time) across competing mission tasks by priority.")
    resource_name = st.text_input("Resource name", value="fuel_kg")
    total_available = st.number_input("Total available", value=15.0, min_value=0.0)
    n_tasks = st.number_input("Number of tasks", min_value=1, max_value=10, value=2)
    tasks = []
    for i in range(int(n_tasks)):
        st.markdown(f"**Task {i+1}**")
        c1, c2, c3, c4 = st.columns(4)
        name = c1.text_input("Name", key=f"tn{i}", value=f"task_{i+1}")
        priority = c2.number_input("Priority", key=f"tp{i}", value=5.0)
        min_need = c3.number_input("Min need", key=f"tmn{i}", value=1.0)
        max_need = c4.number_input("Max need", key=f"tmx{i}", value=5.0)
        tasks.append({"name": name, "priority": priority, "min_need": min_need, "max_need": max_need})

    if st.button("⛽ Optimize schedule"):
        res = api_post("/mission/schedule", json={"tasks": tasks, "total_available": total_available, "resource_name": resource_name})
        if res:
            if res["status"] == "Optimal":
                st.success(f"Optimal schedule — {res['total_allocated']}/{res['total_available']} {resource_name} allocated")
                df = pd.DataFrame(list(res["allocation"].items()), columns=["Task", "Allocated"])
                fig = px.bar(df, x="Task", y="Allocated", color="Task", color_discrete_sequence=px.colors.qualitative.Bold, title="Resource allocation by task")
                fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#E8ECFF")
                st.plotly_chart(fig, use_container_width=True)
                if res["resource_exhausted"]:
                    st.warning("⚠️ Resource fully allocated.")
            else:
                st.error(f"Solver status: {res['status']} — minimum needs may exceed availability.")

elif page == "📋 Briefing":
    st.title("📋 AI Mission Briefing")
    if not st.session_state.satellite_id:
        st.info("Add or select a satellite first.")
    else:
        st.caption(f"Active satellite: **{st.session_state.satellite_name}**")
        if st.button("📋 Generate briefing (local LLM)"):
            with st.spinner("Analyzing orbital and risk data..."):
                res = api_post("/risk/briefing", json={"satellite_id": st.session_state.satellite_id}, timeout=120)
            if res:
                st.markdown(f'<div class="sp-card">{res["briefing"]}</div>', unsafe_allow_html=True)
