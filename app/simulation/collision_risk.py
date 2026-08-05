"""
Collision risk simulation: Monte Carlo samples position uncertainty
(based on user-supplied covariance/error estimates) to estimate the miss
distance distribution between two objects at closest approach. This is a
simplified planning-level simulation — real conjunction assessment (as
done by Space-Track/18th SDS) uses full state covariance propagation this
tool does not replicate. Every input here is user-supplied; no real
satellite positions are fabricated.
"""
import numpy as np
from app.core.config import MONTE_CARLO_TRIALS, RANDOM_STATE


def simulate_miss_distance(nominal_miss_km: float, position_uncertainty_km: float, n_trials: int = MONTE_CARLO_TRIALS) -> dict:
    """
    nominal_miss_km: predicted closest-approach distance from a conjunction report
    position_uncertainty_km: 1-sigma combined position uncertainty of both objects
    """
    rng = np.random.default_rng(RANDOM_STATE)
    # Model miss distance uncertainty as a 2D Gaussian offset around the nominal miss vector
    dx = rng.normal(0, position_uncertainty_km, n_trials)
    dy = rng.normal(0, position_uncertainty_km, n_trials)
    samples = np.sqrt((nominal_miss_km + dx) ** 2 + dy ** 2)
    samples = np.abs(samples)  # miss distance is a magnitude

    mean = float(np.mean(samples))
    p10 = float(np.percentile(samples, 10))
    p90 = float(np.percentile(samples, 90))
    prob_collision_zone = float(np.mean(samples < 1.0))  # fraction of trials within 1km, a common alert threshold

    if p10 < 1.0:
        risk_level = "HIGH"
    elif p10 < 5.0:
        risk_level = "MODERATE"
    else:
        risk_level = "LOW"

    return {
        "mean_miss_km": round(mean, 4), "p10_miss_km": round(p10, 4), "p90_miss_km": round(p90, 4),
        "probability_within_1km": round(prob_collision_zone, 4), "risk_level": risk_level,
        "samples": samples.tolist()[:500],
    }
