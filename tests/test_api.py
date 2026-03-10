import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1]))

import json
import threading
import time
from urllib.request import Request, urlopen

from app.main import run_server


PORT = 8123
BASE = f"http://127.0.0.1:{PORT}"


def request(method: str, path: str, payload: dict | None = None) -> tuple[int, dict]:
    data = json.dumps(payload).encode() if payload is not None else None
    req = Request(f"{BASE}{path}", data=data, method=method, headers={"Content-Type": "application/json"})
    with urlopen(req) as resp:  # nosec B310 - local test server only
        return resp.status, json.loads(resp.read().decode())


def setup_module() -> None:
    thread = threading.Thread(target=run_server, kwargs={"port": PORT}, daemon=True)
    thread.start()
    time.sleep(0.2)


def test_patient_registration_and_simulation_flow() -> None:
    status, _ = request(
        "POST",
        "/v1/patients",
        {
            "patientId": "patient-1",
            "name": "Asha Devi",
            "age": 54,
            "gender": "female",
            "pmjayId": "PMJAY123",
            "conditions": ["I50.0", "E11"],
        },
    )
    assert status == 200

    status, _ = request(
        "POST",
        "/v1/patients/patient-1/observations",
        {"conditionCode": "I50.0", "value": 88, "unit": "risk_index"},
    )
    assert status == 200

    status, body = request(
        "POST",
        "/v1/patients/patient-1/simulate",
        {
            "conditions": ["I50.0", "E11"],
            "treatmentOptions": ["ACE_INHIBITOR", "BETA_BLOCKER", "STATUS_QUO"],
            "horizonDays": 90,
        },
    )
    assert status == 200
    assert body["recommendedAction"] in {"ACE_INHIBITOR", "BETA_BLOCKER", "STATUS_QUO"}
    assert len(body["rankedOptions"]) == 3


def test_triage_and_rare_disease_endpoints() -> None:
    status, triage = request(
        "POST",
        "/v1/triage",
        {
            "patientId": None,
            "complaint": "FEVER",
            "duration": "LESS_THAN_1_WEEK",
            "severity": "MODERATE",
            "knownConditions": ["DIABETES"],
            "vitals": {"temp": 38.5, "spo2": 96},
        },
    )
    assert status == 200
    assert triage["urgencyLevel"] == "AMBER"

    status, _ = request(
        "POST",
        "/v1/rare-disease/screen",
        {"patientId": "patient-1", "symptoms": ["seizure", "fatigue"]},
    )
    assert status == 200

    status, referral = request("GET", "/v1/rare-disease/referrals/patient-1")
    assert status == 200
    assert "recommendation" in referral
