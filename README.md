# CausalCare AI (Prototype)

This repository now contains a runnable prototype implementation aligned with the provided design and requirement documents.

## What is implemented

- Python HTTP API service with core endpoints from the design doc:
  - Patient registration + trajectory retrieval
  - Observation ingestion and trajectory updates
  - Counterfactual simulation with ranked treatment options
  - ASHA triage endpoint
  - Alerts, doctor override, and doctor decision logging
  - Rare-disease screening + referral retrieval
- In-memory service layer modelling trajectory scores, deterioration alerts, and recommendation explanation in 12 Indian language codes.
- Automated tests that boot the server and verify key endpoint flows.

## Run locally

```bash
python app/main.py
```

Health endpoint: `http://127.0.0.1:8000/health`

## Test

```bash
pytest
```
