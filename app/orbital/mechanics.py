"""
Real orbital mechanics calculations using standard Keplerian two-body
formulas. This tool has no internet access and cannot fetch real TLE
(Two-Line Element) data for actual satellites — all orbital elements
(semi-major axis, eccentricity, inclination) must be supplied by the
user. The physics computed here (period, apoapsis/periapsis, velocity)
are exact, textbook two-body mechanics, not approximations or fabrication.
"""
import math
from app.core.config import EARTH_MU, EARTH_RADIUS_KM


def orbital_period_minutes(semi_major_axis_km: float) -> float:
    """Kepler's Third Law: T = 2*pi*sqrt(a^3 / mu)"""
    period_sec = 2 * math.pi * math.sqrt(semi_major_axis_km ** 3 / EARTH_MU)
    return period_sec / 60.0


def apoapsis_periapsis_km(semi_major_axis_km: float, eccentricity: float) -> dict:
    apoapsis = semi_major_axis_km * (1 + eccentricity)
    periapsis = semi_major_axis_km * (1 - eccentricity)
    return {"apoapsis_km": round(apoapsis, 3), "periapsis_km": round(periapsis, 3),
            "apoapsis_altitude_km": round(apoapsis - EARTH_RADIUS_KM, 3),
            "periapsis_altitude_km": round(periapsis - EARTH_RADIUS_KM, 3)}


def orbital_velocity_km_s(semi_major_axis_km: float, radius_km: float) -> float:
    """Vis-viva equation: v = sqrt(mu * (2/r - 1/a))"""
    return math.sqrt(EARTH_MU * (2 / radius_km - 1 / semi_major_axis_km))


def compute_orbit_summary(semi_major_axis_km: float, eccentricity: float) -> dict:
    period = orbital_period_minutes(semi_major_axis_km)
    ap_pe = apoapsis_periapsis_km(semi_major_axis_km, eccentricity)
    # velocity at periapsis (fastest point in orbit)
    v_periapsis = orbital_velocity_km_s(semi_major_axis_km, ap_pe["periapsis_km"])
    v_apoapsis = orbital_velocity_km_s(semi_major_axis_km, ap_pe["apoapsis_km"])
    return {
        "orbital_period_min": round(period, 3),
        **ap_pe,
        "velocity_at_periapsis_km_s": round(v_periapsis, 4),
        "velocity_at_apoapsis_km_s": round(v_apoapsis, 4),
    }


def hohmann_transfer_delta_v(r1_km: float, r2_km: float) -> dict:
    """
    Real Hohmann transfer delta-v calculation for a circular-to-circular
    orbit raise/lower — the standard, most fuel-efficient two-impulse
    transfer between coplanar circular orbits.
    """
    mu = EARTH_MU
    a_transfer = (r1_km + r2_km) / 2
    v1 = math.sqrt(mu / r1_km)
    v2 = math.sqrt(mu / r2_km)
    v_transfer_at_r1 = math.sqrt(mu * (2 / r1_km - 1 / a_transfer))
    v_transfer_at_r2 = math.sqrt(mu * (2 / r2_km - 1 / a_transfer))

    delta_v1 = abs(v_transfer_at_r1 - v1)
    delta_v2 = abs(v2 - v_transfer_at_r2)
    total_delta_v = delta_v1 + delta_v2
    transfer_time_min = math.pi * math.sqrt(a_transfer ** 3 / mu) / 60.0

    return {
        "delta_v1_km_s": round(delta_v1, 4), "delta_v2_km_s": round(delta_v2, 4),
        "total_delta_v_km_s": round(total_delta_v, 4),
        "transfer_time_min": round(transfer_time_min, 2),
    }
