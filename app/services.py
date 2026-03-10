from __future__ import annotations

from collections import defaultdict
from datetime import datetime
from random import Random

from app.models import SUPPORTED_LANGUAGES


class InMemoryCausalCareService:
    def __init__(self) -> None:
        self.random = Random(42)
        self.patients: dict[str, dict] = {}
        self.trajectory_history: dict[str, dict[str, list[dict]]] = defaultdict(lambda: defaultdict(list))
        self.alerts: dict[str, list[dict]] = defaultdict(list)
        self.decisions: list[dict] = []
        self.simulations: dict[str, dict] = {}
        self.referrals: dict[str, dict] = {}

    def register_patient(self, payload: dict) -> dict:
        patient_id = payload["patientId"]
        self.patients[patient_id] = payload | {"createdAt": datetime.utcnow().isoformat()}
        for condition in payload.get("conditions", []):
            self.trajectory_history[patient_id][condition].append(
                {
                    "timestamp": datetime.utcnow().isoformat(),
                    "score": round(self.random.uniform(1.0, 4.0), 2),
                    "diseaseAgeIndex": round(self.random.uniform(1.0, 3.0), 2),
                }
            )
        return self.patients[patient_id]

    def add_observation(self, patient_id: str, observation: dict) -> dict:
        history = self.trajectory_history[patient_id][observation["conditionCode"]]
        prev_score = history[-1]["score"] if history else 2.0
        delta = observation["value"] / 100.0
        new_score = round(max(0, min(10, prev_score + delta)), 2)
        entry = {
            "timestamp": observation.get("timestamp", datetime.utcnow().isoformat()),
            "score": new_score,
            "diseaseAgeIndex": round(new_score * 1.05, 2),
            "observation": observation,
        }
        history.append(entry)
        if new_score >= 7.5:
            self.alerts[patient_id].append(
                {
                    "alertId": f"alert-{len(self.alerts[patient_id]) + 1}",
                    "patientId": patient_id,
                    "urgency": "RED",
                    "message": f"Deterioration detected for {observation['conditionCode']} (score {new_score})",
                    "acknowledged": False,
                }
            )
        return entry

    def get_current_trajectory(self, patient_id: str) -> list[dict]:
        out = []
        for condition, entries in self.trajectory_history[patient_id].items():
            if entries:
                latest = entries[-1]
                out.append(
                    {
                        "conditionCode": condition,
                        "score": latest["score"],
                        "diseaseAgeIndex": latest["diseaseAgeIndex"],
                        "updatedAt": latest["timestamp"],
                    }
                )
        return out

    def simulate(self, patient_id: str, conditions: list[str], treatment_options: list[str], horizon_days: int) -> dict:
        base_risk = sum(
            [self.trajectory_history[patient_id][c][-1]["score"] if self.trajectory_history[patient_id][c] else 2.0 for c in conditions]
        ) / max(len(conditions), 1)
        ranked = []
        for treatment in treatment_options:
            modifier = (hash(treatment) % 15) / 100
            p_survival = max(0.05, min(0.98, 0.85 - (base_risk / 12) + modifier))
            ci_low = max(0.01, p_survival - 0.06)
            ci_high = min(0.99, p_survival + 0.06)
            ranked.append(
                {
                    "treatment": treatment,
                    f"p_survival_{horizon_days}d": round(p_survival, 3),
                    "ci": [round(ci_low, 3), round(ci_high, 3)],
                }
            )
        ranked.sort(key=lambda x: x[f"p_survival_{horizon_days}d"], reverse=True)
        simulation_id = f"sim-{len(self.simulations) + 1}"
        recommended = ranked[0]["treatment"]
        explanation = {
            lang: f"Recommended treatment is {recommended} based on projected {horizon_days}-day outcome."
            for lang in SUPPORTED_LANGUAGES
        }
        result = {
            "simulationId": simulation_id,
            "rankedOptions": ranked,
            "recommendedAction": recommended,
            "explanation": explanation,
        }
        self.simulations[simulation_id] = result
        return result

    def triage(self, payload: dict) -> dict:
        temp = payload.get("vitals", {}).get("temp", 37.0)
        spo2 = payload.get("vitals", {}).get("spo2", 98.0)
        if payload["severity"] == "SEVERE" or spo2 < 92:
            recommendation, urgency, followup = "REFER", "RED", 0
        elif temp > 38.0:
            recommendation, urgency, followup = "MONITOR", "AMBER", 3
        else:
            recommendation, urgency, followup = "TREAT", "GREEN", 5
        return {
            "recommendation": recommendation,
            "action": "Follow protocol and escalate if symptoms worsen.",
            "actionLocalised": {
                "hi": "प्रोटोकॉल का पालन करें और लक्षण बढ़ने पर रेफर करें।",
                "ta": "நெறிமுறையைப் பின்பற்றி அறிகுறிகள் மோசமாயின் அனுப்பவும்.",
            },
            "urgencyLevel": urgency,
            "followUpDays": followup,
        }

    def acknowledge_alert(self, patient_id: str, alert_id: str) -> dict:
        for alert in self.alerts[patient_id]:
            if alert["alertId"] == alert_id:
                alert["acknowledged"] = True
                return alert
        raise ValueError("Alert not found")

    def override(self, patient_id: str, reason: str) -> dict:
        return {"patientId": patient_id, "overrideReason": reason, "loggedAt": datetime.utcnow().isoformat()}

    def log_decision(self, payload: dict) -> dict:
        self.decisions.append(payload)
        return {"status": "logged", "decisionCount": len(self.decisions)}

    def rare_disease_screen(self, patient_id: str, symptoms: list[str]) -> dict:
        matches = [s for s in symptoms if s.lower() in {"seizure", "ataxia", "developmental_delay"}]
        referral = {
            "patientId": patient_id,
            "hypotheses": ["Rare neuro-metabolic disorder"] if matches else ["No high-risk rare pattern"],
            "recommendation": "Refer to district specialist" if matches else "Routine follow-up",
            "createdAt": datetime.utcnow().isoformat(),
        }
        self.referrals[patient_id] = referral
        return referral


service = InMemoryCausalCareService()
