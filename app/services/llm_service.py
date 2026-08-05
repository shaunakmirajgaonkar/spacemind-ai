import ollama
from app.core.config import OLLAMA_MODEL, OLLAMA_HOST

_client = ollama.Client(host=OLLAMA_HOST)
_NO_FAB = (
    "You are a space mission planning assistant with NO internet access and NO real "
    "TLE/telemetry/conjunction database. Never invent orbital elements, collision "
    "probabilities, fuel levels, or satellite status not given in the prompt. If a real "
    "number is needed and not provided, say it requires data from tracking sources you "
    "don't have access to."
)


def generate(prompt: str, system: str = "", temperature: float = 0.3) -> str:
    try:
        r = _client.chat(model=OLLAMA_MODEL, messages=(
            ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": prompt}]
        ), options={"temperature": temperature}, stream=False)
        return r["message"]["content"].strip()
    except Exception as e:
        return f"[Local LLM unavailable — is `ollama serve` running with model '{OLLAMA_MODEL}' pulled? Error: {e}]"


def is_available() -> bool:
    try:
        _client.list()
        return True
    except Exception:
        return False


def generate_mission_briefing(name: str, orbit_summary: str, risk_summary: str) -> str:
    prompt = (
        f"Satellite: {name}\nOrbit parameters:\n{orbit_summary}\n\nCollision risk assessment:\n{risk_summary}\n\n"
        "In 3-4 sentences, summarize the orbital characteristics and current risk posture based "
        "ONLY on the numbers given, and suggest one category of monitoring or maneuver planning "
        "worth considering. Do not invent any orbital or risk data beyond what's provided."
    )
    return generate(prompt, system=_NO_FAB)
