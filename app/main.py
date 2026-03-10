from __future__ import annotations

import json
import re
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from app.services import service


def json_response(handler: BaseHTTPRequestHandler, status: int, payload: dict) -> None:
    body = json.dumps(payload).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


class CausalCareHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:  # noqa: N802
        path = self.path
        if path == "/health":
            return json_response(self, HTTPStatus.OK, {"status": "ok"})
        if re.fullmatch(r"/v1/patients/[^/]+", path):
            patient_id = path.split("/")[-1]
            patient = service.patients.get(patient_id)
            if not patient:
                return json_response(self, HTTPStatus.NOT_FOUND, {"error": "Patient not found"})
            return json_response(self, HTTPStatus.OK, {"patient": patient, "activeConditions": list(service.trajectory_history[patient_id].keys())})
        if re.fullmatch(r"/v1/patients/[^/]+/trajectory/current", path):
            patient_id = path.split("/")[3]
            return json_response(self, HTTPStatus.OK, {"patientId": patient_id, "scores": service.get_current_trajectory(patient_id)})
        if re.fullmatch(r"/v1/patients/[^/]+/trajectory/[^/]+", path):
            parts = path.split("/")
            patient_id, condition_code = parts[3], parts[-1]
            return json_response(self, HTTPStatus.OK, {"patientId": patient_id, "conditionCode": condition_code, "history": service.trajectory_history[patient_id][condition_code]})
        if re.fullmatch(r"/v1/patients/[^/]+/trajectory", path):
            patient_id = path.split("/")[3]
            return json_response(self, HTTPStatus.OK, {"patientId": patient_id, "history": service.trajectory_history[patient_id]})
        if re.fullmatch(r"/v1/alerts/[^/]+", path):
            patient_id = path.split("/")[-1]
            return json_response(self, HTTPStatus.OK, {"patientId": patient_id, "alerts": service.alerts[patient_id]})
        if re.fullmatch(r"/v1/rare-disease/referrals/[^/]+", path):
            patient_id = path.split("/")[-1]
            referral = service.referrals.get(patient_id)
            if not referral:
                return json_response(self, HTTPStatus.NOT_FOUND, {"error": "No referral found"})
            return json_response(self, HTTPStatus.OK, referral)
        json_response(self, HTTPStatus.NOT_FOUND, {"error": "Not found"})

    def do_POST(self) -> None:  # noqa: N802
        length = int(self.headers.get("Content-Length", "0"))
        payload = json.loads(self.rfile.read(length) or b"{}")
        path = self.path

        if path == "/v1/patients":
            return json_response(self, HTTPStatus.OK, service.register_patient(payload))
        if re.fullmatch(r"/v1/patients/[^/]+/observations", path):
            patient_id = path.split("/")[3]
            if patient_id not in service.patients:
                return json_response(self, HTTPStatus.NOT_FOUND, {"error": "Patient not found"})
            return json_response(self, HTTPStatus.OK, service.add_observation(patient_id, payload))
        if re.fullmatch(r"/v1/patients/[^/]+/simulate", path):
            patient_id = path.split("/")[3]
            result = service.simulate(patient_id, payload["conditions"], payload["treatmentOptions"], payload.get("horizonDays", 90))
            return json_response(self, HTTPStatus.OK, result)
        if path == "/v1/triage":
            return json_response(self, HTTPStatus.OK, service.triage(payload))
        if re.fullmatch(r"/v1/alerts/[^/]+/acknowledge", path):
            patient_id = path.split("/")[3]
            try:
                out = service.acknowledge_alert(patient_id, payload["alertId"])
            except ValueError:
                return json_response(self, HTTPStatus.NOT_FOUND, {"error": "Alert not found"})
            return json_response(self, HTTPStatus.OK, out)
        if re.fullmatch(r"/v1/alerts/[^/]+/override", path):
            patient_id = path.split("/")[3]
            return json_response(self, HTTPStatus.OK, service.override(patient_id, payload["reason"]))
        if path == "/v1/decisions":
            return json_response(self, HTTPStatus.OK, service.log_decision(payload))
        if path == "/v1/rare-disease/screen":
            return json_response(self, HTTPStatus.OK, service.rare_disease_screen(payload["patientId"], payload["symptoms"]))
        json_response(self, HTTPStatus.NOT_FOUND, {"error": "Not found"})


def run_server(port: int = 8000) -> None:
    server = ThreadingHTTPServer(("0.0.0.0", port), CausalCareHandler)
    print(f"CausalCare API running on http://127.0.0.1:{port}")
    server.serve_forever()


if __name__ == "__main__":
    run_server()
