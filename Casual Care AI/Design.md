# DESIGN.md
# CausalCare AI — System Design Document
**Author:** Aditya Singh | Solo Participant  
**Version:** 1.0.0  
**Last Updated:** February 2026

---

## Table of Contents

1. [System Architecture Overview](#1-system-architecture-overview)
2. [Architecture Diagram (Text)](#2-architecture-diagram-text)
3. [Component Design](#3-component-design)
4. [Data Flow Design](#4-data-flow-design)
5. [Database Design](#5-database-design)
6. [AI/ML Model Design](#6-aiml-model-design)
7. [API Design](#7-api-design)
8. [Frontend Design](#8-frontend-design)
9. [Security Architecture](#9-security-architecture)
10. [Deployment Design](#10-deployment-design)
11. [Scalability Design](#11-scalability-design)
12. [Error Handling & Resilience](#12-error-handling--resilience)
13. [Design Decisions & Rationale](#13-design-decisions--rationale)

---

## 1. System Architecture Overview

CausalCare AI follows a **three-tier, cloud-edge hybrid architecture** designed for the realities of Indian healthcare infrastructure — intermittent connectivity, heterogeneous devices, and strict data sovereignty requirements.

### 1.1 Core Architectural Principles

```
┌─────────────────────────────────────────────────────────┐
│              ARCHITECTURAL PRINCIPLES                    │
│                                                         │
│  1. OFFLINE-FIRST   →  Works without internet          │
│  2. PRIVACY-BY-DESIGN → Data never leaves facility     │
│  3. CAUSAL-NOT-CORRELATIVE → Interventional reasoning  │
│  4. LANGUAGE-NATIVE → 12 Indian languages throughout   │
│  5. EDGE-TO-CLOUD   → Lightweight on device, rich in   │
│                         cloud when connected            │
└─────────────────────────────────────────────────────────┘
```

### 1.2 Three-Tier Architecture Summary

| Tier | Name | Where it Runs | Key Technology |
|------|------|---------------|----------------|
| **Tier 1** | Edge / Clinic Layer | On-device (Android, clinic PC) | SageMaker Edge, React Native |
| **Tier 2** | AWS Cloud Core | AWS ap-south-1 (Mumbai) | SageMaker, Bedrock, HealthLake, Kinesis |
| **Tier 3** | Output & Governance | AWS + Client Browser | CloudFront, API Gateway, CloudTrail |

---

## 2. Architecture Diagram (Text)

```
╔══════════════════════════════════════════════════════════════════╗
║                    TIER 1 — EDGE / CLINIC LAYER                  ║
║                                                                  ║
║  ┌─────────────┐  ┌─────────────────┐  ┌────────────────────┐   ║
║  │ ASHA Worker │  │  Doctor Mobile  │  │  IoT Wearables     │   ║
║  │  Android    │  │  Web Dashboard  │  │  (BP, SpO2, Gluco) │   ║
║  │  App        │  │  (React PWA)    │  │                    │   ║
║  └──────┬──────┘  └────────┬────────┘  └──────────┬─────────┘   ║
║         │                  │                       │             ║
║  ┌──────▼──────────────────▼───────────────────────▼──────────┐  ║
║  │          SageMaker Edge Manager (Offline Inference)        │  ║
║  │     Lightweight Neural CDE model — runs without internet   │  ║
║  └──────────────────────────────┬──────────────────────────────┘  ║
╚═════════════════════════════════║════════════════════════════════╝
                                  │ (HTTPS / MQTT — when online)
╔═════════════════════════════════▼════════════════════════════════╗
║                     TIER 2 — AWS CLOUD CORE                      ║
║                                                                  ║
║  ┌──────────────────────────────────────────────────────────┐    ║
║  │                  DATA INGESTION LAYER                    │    ║
║  │                                                          │    ║
║  │  ┌────────────┐ ┌────────────┐ ┌──────────────────────┐ │    ║
║  │  │  Amazon    │ │ AWS IoT   │ │ Amazon Transcribe     │ │    ║
║  │  │  Kinesis   │ │  Core     │ │ Medical (Voice→Text)  │ │    ║
║  │  │  Streams   │ │ (MQTT)    │ │                       │ │    ║
║  │  └─────┬──────┘ └─────┬─────┘ └───────────┬───────────┘ │    ║
║  └────────║──────────────║───────────────────║─────────────┘    ║
║           ║              ║                   ║                   ║
║  ┌────────▼──────────────▼───────────────────▼─────────────┐    ║
║  │                  DATA LAKE LAYER                        │    ║
║  │                                                          │    ║
║  │  ┌─────────────────────┐    ┌────────────────────────┐  │    ║
║  │  │   Amazon S3         │    │  Amazon HealthLake     │  │    ║
║  │  │   (Raw + Processed) │    │  (FHIR R4 Patient      │  │    ║
║  │  │   AWS Glue ETL      │    │   Records)             │  │    ║
║  │  └──────────┬──────────┘    └───────────┬────────────┘  │    ║
║  │             │  Amazon Omics (Genomics)   │               │    ║
║  └─────────────║───────────────────────────║───────────────┘    ║
║                ║                           ║                     ║
║  ┌─────────────▼───────────────────────────▼───────────────┐    ║
║  │                  AI / ML LAYER                           │    ║
║  │                                                          │    ║
║  │  ┌───────────────────┐  ┌──────────────────────────┐    │    ║
║  │  │ Amazon SageMaker  │  │   Amazon Bedrock         │    │    ║
║  │  │ Neural CDE Model  │  │   (Claude Sonnet)        │    │    ║
║  │  │ - Trajectory Score│  │   - NL Explanation       │    │    ║
║  │  │ - Counterfactual  │  │   - Rare Disease Logic   │    │    ║
║  │  │   Simulator       │  │   - Language Translation │    │    ║
║  │  └───────────────────┘  └──────────────────────────┘    │    ║
║  │                                                          │    ║
║  │  ┌───────────────────────────────────────────────────┐  │    ║
║  │  │   AWS Clean Rooms — Federated Learning Network    │  │    ║
║  │  │   (Differential Privacy ε ≤ 1.0)                  │  │    ║
║  │  └───────────────────────────────────────────────────┘  │    ║
║  └──────────────────────────────────────────────────────────┘    ║
╚═════════════════════════════════════════════════════════════════╝
                                  │
╔═════════════════════════════════▼════════════════════════════════╗
║                  TIER 3 — OUTPUT & GOVERNANCE                    ║
║                                                                  ║
║  ┌───────────────┐ ┌──────────────┐ ┌───────────────────────┐   ║
║  │ CloudFront +  │ │ Amazon SNS   │ │ CloudTrail + Macie +  │   ║
║  │ API Gateway   │ │ + Translate  │ │ CloudWatch Monitoring │   ║
║  │ (Dashboard)   │ │ (SMS Alerts) │ │ (Audit & Compliance)  │   ║
║  └───────────────┘ └──────────────┘ └───────────────────────┘   ║
║                                                                  ║
║  🔒 AWS IAM | AWS KMS | Amazon Macie | VPC Private Subnets      ║
╚══════════════════════════════════════════════════════════════════╝
```

---

## 3. Component Design

### 3.1 Edge Inference Engine

**Purpose:** Run a compressed version of the CausalCare trajectory model locally on clinic devices, enabling predictions without internet.

```
EdgeInferenceEngine
├── ModelLoader
│   ├── loadModel(modelVersion: string) → TFLite/ONNX model
│   ├── checkForUpdate() → void (triggers OTA via SageMaker Edge)
│   └── rollback(previousVersion: string) → void
├── Predictor
│   ├── computeTrajectoryScore(patientState: PatientState) → TrajectoryScore
│   ├── simulateTreatment(patientState, treatment: Treatment) → OutcomeProbability
│   └── flagDeterioration(score: TrajectoryScore) → Alert | null
├── OfflineQueue
│   ├── enqueue(event: ClinicalEvent) → void
│   ├── flush() → void  (called on reconnection)
│   └── getQueueSize() → number
└── SyncManager
    ├── syncOnConnect() → Promise<SyncResult>
    ├── resolveConflicts(localData, serverData) → MergedData
    └── getLastSyncTime() → Date
```

**Technology:** SageMaker Edge Manager + ONNX Runtime (Android) + Room Database (local SQLite)

---

### 3.2 Data Ingestion Service

**Purpose:** Receive, validate, normalise, and route all incoming data from EHRs, wearables, and clinical notes.

```
DataIngestionService
├── FHIRReceiver
│   ├── receiveBundle(bundle: FHIRBundle) → IngestionResult
│   ├── validateSchema(resource: FHIRResource) → ValidationResult
│   └── transformToInternal(fhirResource) → InternalRecord
├── IoTStreamProcessor
│   ├── consumeKinesisStream(shardId: string) → void
│   ├── filterAnomalies(reading: VitalReading) → boolean
│   └── aggregateReadings(readings: VitalReading[], windowMs: number) → AggregatedVital
├── VoiceProcessor
│   ├── transcribeAudio(audioBlob: S3Reference) → TranscriptionJob
│   ├── extractEntities(transcription: string) → MedicalEntities  // via Comprehend Medical
│   └── structureToClinicalNote(entities: MedicalEntities) → ClinicalNote
└── PatientMatcher
    ├── matchPatient(incoming: PartialPatient) → Patient | null
    ├── mergeRecords(existing: Patient, incoming: PartialPatient) → Patient
    └── createNewPatient(data: PartialPatient) → Patient
```

**Technology:** AWS Lambda + Amazon Kinesis Data Streams + Amazon Comprehend Medical + Amazon Transcribe Medical

---

### 3.3 Causal Trajectory Engine (Core AI)

**Purpose:** The mathematical heart of CausalCare — maintains and updates patient disease trajectory models, runs counterfactual simulations.

```
CausalTrajectoryEngine
├── TrajectoryModeler
│   ├── initPatientState(patientId: string) → PatientState
│   ├── updateState(patientId, newObservation: Observation) → UpdatedState
│   ├── computeDiseaseAgeIndex(state: PatientState, condition: ICD10Code) → DiseaseAgeIndex
│   └── detectDeteriorationEvent(stateHistory: PatientState[]) → DeteriorationAlert | null
├── CounterfactualSimulator
│   ├── simulate(state: PatientState, treatments: Treatment[]) → SimulationResult[]
│   ├── rankByExpectedUtility(results: SimulationResult[]) → RankedResult[]
│   └── computeConfidenceInterval(result: SimulationResult) → ConfidenceInterval
├── CausalGraphManager
│   ├── loadCausalGraph(conditionCode: ICD10Code) → CausalGraph
│   ├── identifyConfounders(state: PatientState) → Confounder[]
│   └── validateIdentifiability(graph: CausalGraph) → IdentifiabilityResult
└── ModelRegistry
    ├── getActiveModel(condition: ICD10Code) → ModelArtifact
    ├── deployModel(artifact: ModelArtifact, endpoint: string) → DeploymentResult
    └── monitorDrift(predictions: Prediction[], actuals: Actual[]) → DriftMetrics
```

**Technology:** Amazon SageMaker (Neural CDE implementation in PyTorch) + SageMaker Model Registry + SageMaker Model Monitor

---

### 3.4 Explanation Engine

**Purpose:** Convert raw model outputs into human-readable clinical summaries in 12 Indian languages.

```
ExplanationEngine
├── BedrockOrchestrator
│   ├── generateExplanation(simulationResult: SimulationResult, language: Language) → Explanation
│   ├── buildPrompt(result: SimulationResult, context: PatientContext) → string
│   └── sanitizeOutput(rawOutput: string) → string
├── LanguageManager
│   ├── detectPreferredLanguage(userId: string) → Language
│   ├── translateAlert(text: string, targetLang: Language) → string  // via Amazon Translate
│   └── SUPPORTED_LANGUAGES: Language[] = [Hindi, Tamil, Telugu, Bengali, ...]
├── AlertDispatcher
│   ├── sendDoctorAlert(doctorId: string, alert: Alert) → void  // push notification
│   ├── sendPatientSMS(phone: string, message: string, lang: Language) → void  // via SNS
│   └── sendASHAVoiceAlert(workerId: string, message: string) → void  // via Polly
└── RareDiseaseReasoner
    ├── matchPhenotype(symptoms: Symptom[]) → HPOMatch[]
    ├── generateDifferentials(hpoMatches: HPOMatch[]) → RareDiseaseHypothesis[]
    └── recommendReferral(hypothesis: RareDiseaseHypothesis) → ReferralRecommendation
```

**Technology:** Amazon Bedrock (Claude Sonnet) + Amazon Translate + Amazon SNS + Amazon Polly

---

### 3.5 Federated Learning Coordinator

**Purpose:** Orchestrate privacy-preserving model improvement across participating hospitals without moving raw data.

```
FederatedLearningCoordinator
├── ParticipantManager
│   ├── registerHospital(hospitalId: string) → RegistrationToken
│   ├── getActiveParticipants() → Hospital[]
│   └── revokeParticipant(hospitalId: string) → void
├── GradientAggregator
│   ├── collectLocalGradients(round: TrainingRound) → LocalGradient[]
│   ├── applyDifferentialPrivacy(gradients: LocalGradient[], epsilon: number) → NoisyGradient[]
│   └── aggregateFedAvg(noisyGradients: NoisyGradient[]) → GlobalGradient
├── ModelUpdater
│   ├── applyGlobalGradient(model: ModelArtifact, gradient: GlobalGradient) → UpdatedModel
│   ├── validateOnHoldout(model: UpdatedModel) → ValidationMetrics
│   └── deployIfImproved(model: UpdatedModel, metrics: ValidationMetrics) → void
└── AuditLogger
    ├── logTrainingRound(round: TrainingRound) → void
    ├── logParticipation(hospitalId, round) → void
    └── generateComplianceReport(period: DateRange) → ComplianceReport
```

**Technology:** AWS Clean Rooms + AWS Lambda (orchestration) + Amazon S3 (model artifacts) + Custom differential privacy library (Google DP)

---

## 4. Data Flow Design

### 4.1 Real-Time Patient Monitoring Flow

```
Wearable Device
      │
      │ MQTT (vital reading every 30s)
      ▼
AWS IoT Core
      │
      │ IoT Rule → Kinesis Data Streams
      ▼
Kinesis Consumer (Lambda)
      │
      │ Validate → Normalise → Store
      ▼
Amazon HealthLake (FHIR Observation)
      │
      │ FHIR trigger → EventBridge
      ▼
CausalTrajectoryEngine.updateState()
      │
      │ IF deterioration detected
      ▼
ExplanationEngine.generateExplanation()
      │
      ├── Doctor push notification (< 60 seconds)
      └── Patient SMS via SNS (< 30 seconds)
```

### 4.2 Counterfactual Simulation Flow

```
Doctor clicks "Simulate Treatment" on Dashboard
      │
      │ HTTPS POST /api/v1/simulate
      ▼
API Gateway → Lambda Authorizer (IAM check)
      │
      ▼
SimulationController
      │
      ├── Fetch PatientState from HealthLake
      ├── Load CausalGraph for active conditions
      │
      ▼
SageMaker Endpoint (Neural CDE inference)
      │
      │ Returns: OutcomeProbability[] for each treatment
      ▼
RankByExpectedUtility()
      │
      ▼
BedrockOrchestrator.generateExplanation()
      │ (max 5s for Bedrock call)
      ▼
API Response → Dashboard renders:
  ✅ Top recommended action (1 sentence, local language)
  📊 Probability bars for each treatment option
  ℹ️  Confidence interval display
  
Total end-to-end: < 8 seconds
```

### 4.3 ASHA Worker Triage Flow

```
ASHA opens mobile app → selects patient (or new)
      │
      ▼
5-Question Symptom Check
  Q1: Main complaint (dropdown in local language)
  Q2: Duration (< 1 week / 1-4 weeks / > 1 month)
  Q3: Severity (Mild / Moderate / Severe)
  Q4: Known conditions (checklist)
  Q5: Vitals if device available (optional)
      │
      ▼
[OFFLINE] EdgeInferenceEngine.computeTrajectoryScore()
      │
      ▼
OUTPUT (displayed + spoken in local language):
  🔴 REFER IMMEDIATELY → "Take to PHC today"
  🟡 MONITOR → "Check again in 3 days"
  🟢 TREAT → "Give ORS + paracetamol, follow up in 1 week"
      │
      ▼
Data queued locally → synced to HealthLake on reconnection
```

### 4.4 Federated Learning Flow

```
Week 1–6: Each hospital trains locally on their own data
      │
      │ (No data leaves the hospital)
      ▼
Hospital computes local model gradients
      │
      │ Gradient upload to AWS Clean Rooms (encrypted)
      ▼
Clean Rooms: Differential Privacy Noise Addition (ε ≤ 1.0)
      │
      ▼
FedAvg Aggregation (global gradient computed)
      │
      ▼
Validation on holdout test set (MIMIC-IV synthetic)
      │
      ├── IF metrics improve → Deploy updated global model
      └── IF metrics degrade → Rollback, flag for investigation
```

---

## 5. Database Design

### 5.1 Primary Data Stores

```
┌─────────────────────────────────────────────────────┐
│         DATA STORE ARCHITECTURE                      │
│                                                      │
│  Amazon HealthLake (FHIR R4)                         │
│  ├── Patient resources                               │
│  ├── Observation (vitals, labs)                      │
│  ├── Condition (diagnoses + trajectory extension)    │
│  ├── MedicationStatement                             │
│  └── Custom: CausalSimulation resource               │
│                                                      │
│  Amazon S3 (Data Lake — partitioned by date/type)    │
│  ├── s3://causalcare-raw/wearables/YYYY/MM/DD/       │
│  ├── s3://causalcare-raw/clinical-notes/             │
│  ├── s3://causalcare-processed/features/             │
│  ├── s3://causalcare-models/registry/                │
│  └── s3://causalcare-audit/cloudtrail-logs/          │
│                                                      │
│  Amazon Omics (Genomics)                             │
│  └── Variant stores per patient (VCF)                │
│                                                      │
│  Local SQLite via Room (Edge — Android)              │
│  ├── patient_cache (last 24hr records)               │
│  ├── offline_event_queue                             │
│  └── model_predictions_log                           │
└─────────────────────────────────────────────────────┘
```

### 5.2 Key FHIR Extensions (Custom Fields)

```json
// CausalCare custom FHIR extension on Condition resource
{
  "resourceType": "Condition",
  "id": "condition-123",
  "code": { "coding": [{ "system": "http://hl7.org/fhir/sid/icd-10", "code": "I50.0" }] },
  "extension": [
    {
      "url": "https://causalcare.in/fhir/extension/disease-age-index",
      "valueDecimal": 3.2
    },
    {
      "url": "https://causalcare.in/fhir/extension/trajectory-velocity",
      "valueString": "FAST"
    },
    {
      "url": "https://causalcare.in/fhir/extension/trajectory-updated-at",
      "valueDateTime": "2026-02-15T10:30:00+05:30"
    }
  ]
}

// CausalSimulation — custom FHIR resource
{
  "resourceType": "CausalSimulation",
  "id": "sim-456",
  "patientId": "patient-789",
  "timestamp": "2026-02-15T10:32:00+05:30",
  "modelVersion": "v2.1.0",
  "treatmentOptions": [
    {
      "code": "ACE_INHIBITOR",
      "display": "ACE Inhibitor",
      "predicted90DaySurvival": 0.78,
      "confidenceInterval": [0.72, 0.84]
    },
    {
      "code": "BETA_BLOCKER",
      "display": "Beta Blocker",
      "predicted90DaySurvival": 0.65,
      "confidenceInterval": [0.58, 0.72]
    }
  ],
  "recommendedAction": "ACE_INHIBITOR",
  "doctorDecision": null,
  "doctorOverride": null
}
```

### 5.3 Caching Strategy

| Data | Cache Layer | TTL | Invalidation |
|------|-------------|-----|--------------|
| Patient summary | CloudFront CDN | 5 minutes | On new observation |
| Trajectory score | API Gateway cache | 2 minutes | On state update |
| Bedrock explanations | ElastiCache (Redis) | 30 minutes | On new simulation |
| ASHA triage output | Local SQLite | 24 hours | On sync |
| Causal graphs | In-memory (Lambda) | Lambda lifetime | On model update |

---

## 6. AI/ML Model Design

### 6.1 Neural Controlled Differential Equation (Neural CDE) Model

**Architecture:**

```
Input: Irregularly-sampled patient time series
  └── Shape: (batch, time_steps, features)
      features = [vitals(8), labs(12), meds(20), demographics(5)]

Step 1: CDE Path Construction
  └── NaturalCubicSpline interpolation over irregular time points
      → Continuous path X: [0,T] → R^d

Step 2: Neural CDE Integration
  └── dZ/dt = f_θ(Z(t)) · dX/dt
      f_θ: feedforward network (hidden_dim=256, depth=4)
      Z(0): learned initial state from demographics
      Integration: Dormand-Prince adaptive ODE solver

Step 3: Causal Readout
  └── Z(T) → Disease Trajectory Score (scalar per condition)
           → Counterfactual branch heads (one per treatment)
           → Uncertainty estimation (Monte Carlo dropout)

Output:
  ├── DiseaseAgeIndex: float (0–10 scale per condition)
  ├── TrajectoryVelocity: {FAST, STABLE, IMPROVING, REMISSION}
  └── CounterfactualOutcomes: {treatment → P(survival@90d)}
```

**Training Configuration:**

```yaml
model:
  hidden_dim: 256
  depth: 4
  dropout: 0.1
  mc_samples: 50  # Monte Carlo dropout for uncertainty

training:
  dataset: MIMIC-IV + eICU + Synthea-India
  optimizer: AdamW
  learning_rate: 1e-4
  lr_scheduler: CosineAnnealing
  batch_size: 64
  epochs: 200
  early_stopping_patience: 20

causal:
  identification_strategy: "doubly_robust"
  propensity_model: "gradient_boosting"
  epsilon_differential_privacy: 1.0  # for federated updates

evaluation:
  metrics: [AUPRC, Brier_score, calibration_error]
  counterfactual_benchmark: "MIMIC-IV RCT emulation"
  fairness_metrics: [demographic_parity, equal_opportunity]
```

### 6.2 Rare Disease Reasoning — Neuro-Symbolic Design

```
Input: Symptom cluster (ICD-10 codes + free text)
      │
      ▼
Step 1: HPO Phenotype Mapping
  Amazon Comprehend Medical → extract clinical terms
  HPO API → map to Human Phenotype Ontology codes
      │
      ▼
Step 2: Candidate Disease Matching
  HPO → OMIM gene-phenotype database lookup
  Frequency-weighted Jaccard similarity scoring
      │
      ▼
Step 3: Bedrock Reasoning (Claude)
  Prompt: "Given these phenotypes {HPO_codes} and this patient
           profile {demographics + history}, which rare diseases
           from this candidate list {OMIM_candidates} are most
           plausible? Rank by likelihood and explain mechanistically."
      │
      ▼
Step 4: Constraint Validation
  Filter: Remove biochemically impossible hypotheses
  Validate against patient age, sex, family history
      │
      ▼
Output: RankedDifferentials[]
  ├── disease_name
  ├── OMIM_id
  ├── likelihood_score (0–1)
  ├── key_supporting_features[]
  └── recommended_confirmatory_test
```

### 6.3 Model Versioning & Governance

```
SageMaker Model Registry
├── Production Stage
│   └── causalcare-trajectory-v2.1.0 (current)
├── Staging Stage
│   └── causalcare-trajectory-v2.2.0 (under validation)
├── Archived
│   ├── v2.0.0 (retired — bias detected in F/65+ cohort)
│   └── v1.x.x (initial versions)
└── Model Cards (per version)
    ├── training_data_description
    ├── evaluation_metrics (overall + by demographic)
    ├── known_limitations
    ├── fairness_analysis
    └── intended_use_cases
```

---

## 7. API Design

### 7.1 Core REST Endpoints

**Base URL:** `https://api.causalcare.in/v1`  
**Authentication:** AWS Cognito JWT Bearer token  
**Rate Limit:** 1000 requests/minute per facility

```
PATIENT MANAGEMENT
──────────────────
GET    /patients/{patientId}                → Patient summary + active conditions
GET    /patients/{patientId}/trajectory     → Full trajectory history (all conditions)
GET    /patients/{patientId}/trajectory/{conditionCode}  → Single condition trajectory
POST   /patients                            → Register new patient (FHIR Patient resource)
POST   /patients/{patientId}/observations  → Add new observation (vital/lab)

TRAJECTORY & SIMULATION
────────────────────────
GET    /patients/{patientId}/trajectory/current   → Latest trajectory scores (all conditions)
POST   /patients/{patientId}/simulate             → Run counterfactual simulation
  Request body:
  {
    "conditions": ["I50.0", "E11"],
    "treatmentOptions": ["ACE_INHIBITOR", "BETA_BLOCKER", "STATUS_QUO"],
    "horizonDays": 90
  }
  Response:
  {
    "simulationId": "sim-456",
    "rankedOptions": [
      { "treatment": "ACE_INHIBITOR", "p_survival_90d": 0.78, "ci": [0.72, 0.84] },
      { "treatment": "BETA_BLOCKER",  "p_survival_90d": 0.65, "ci": [0.58, 0.72] }
    ],
    "recommendedAction": "ACE_INHIBITOR",
    "explanation": { "en": "...", "hi": "...", "ta": "..." }
  }

ASHA TRIAGE
───────────
POST   /triage                              → Submit 5-question triage, get recommendation
  Request body:
  {
    "patientId": "patient-789",  // or null for anonymous triage
    "complaint": "FEVER",
    "duration": "LESS_THAN_1_WEEK",
    "severity": "MODERATE",
    "knownConditions": ["DIABETES"],
    "vitals": { "temp": 38.5, "spo2": 96 }
  }
  Response:
  {
    "recommendation": "MONITOR",
    "action": "Check again in 3 days. Give paracetamol for fever.",
    "actionLocalised": { "hi": "...", "ta": "..." },
    "urgencyLevel": "AMBER",
    "followUpDays": 3
  }

ALERTS
──────
GET    /alerts/{patientId}                  → All active alerts for patient
POST   /alerts/{patientId}/acknowledge      → Doctor acknowledges alert
POST   /alerts/{patientId}/override         → Doctor overrides recommendation (with reason)

DOCTOR DECISION LOGGING
─────────────────────────
POST   /decisions                           → Log a clinical decision
  {
    "patientId": "patient-789",
    "simulationId": "sim-456",
    "chosenTreatment": "ACE_INHIBITOR",
    "followedAiRecommendation": true,
    "notes": "Patient allergic to beta blockers"
  }

RARE DISEASE
─────────────
POST   /rare-disease/screen                 → Submit symptoms for rare disease screening
GET    /rare-disease/referrals/{patientId}  → Get referral recommendations
```

### 7.2 WebSocket API (Real-Time)

```
ws://api.causalcare.in/v1/ws

Events (Server → Client):
  TRAJECTORY_UPDATE   { patientId, conditionCode, newScore, velocity }
  DETERIORATION_ALERT { patientId, conditions, urgencyLevel, message }
  SYNC_COMPLETE       { patientId, recordsUpdated }

Events (Client → Server):
  SUBSCRIBE_PATIENT   { patientId }
  UNSUBSCRIBE_PATIENT { patientId }
  HEARTBEAT           { timestamp }
```

---

## 8. Frontend Design

### 8.1 Doctor Dashboard — Component Tree

```
DoctorDashboard
├── Header
│   ├── FacilityName
│   ├── DoctorName
│   ├── LanguageSelector (dropdown: 12 languages)
│   └── AlertBell (with unread count)
│
├── PatientSearch
│   └── SearchBar (by name / PMJAY ID / Aadhaar Health ID)
│
├── PatientPanel (selected patient)
│   ├── PatientCard
│   │   ├── Demographics (name, age, gender, PMJAY ID)
│   │   └── LastVisit
│   │
│   ├── TrajectoryClockPanel
│   │   ├── ConditionCard × N (per active condition)
│   │   │   ├── ConditionName (ICD-10 display)
│   │   │   ├── DiseaseAgeGauge (0–10 visual dial)
│   │   │   ├── VelocityBadge (🔴 FAST / 🟡 STABLE / 🟢 IMPROVING)
│   │   │   └── TrendSparkline (last 30 days)
│   │   └── LastUpdated timestamp
│   │
│   ├── CounterfactualSimulator
│   │   ├── TreatmentSelector (checkboxes for 3–5 options)
│   │   ├── SimulateButton
│   │   ├── ResultsPanel (after simulation)
│   │   │   ├── RecommendationBanner (top action, 1 sentence, local language)
│   │   │   ├── ProbabilityBars × N treatments
│   │   │   └── ConfidenceIntervalDisplay
│   │   └── OverrideDecisionButton
│   │
│   ├── ExplanationPanel
│   │   ├── NaturalLanguageSummary (Bedrock output, local language)
│   │   └── AudioPlayButton (Polly voice output)
│   │
│   └── PatientHistory
│       ├── RecentObservations timeline
│       └── MedicationList
│
└── Footer
    ├── AIDisclaimerBanner ("Recommendation only — not a diagnosis")
    └── ModelVersion
```

### 8.2 ASHA Worker App — Screen Flow

```
SCREEN 1: Home
  └── [+ New Patient] [🔍 Find Patient] [📊 My Referrals]

SCREEN 2: Patient Registration (new)
  └── Name | Age | Gender | Village | Phone
      [Next →]

SCREEN 3: Symptom Check (5 questions, one per screen)
  Q1: "What is the main problem?" → pictogram + text options
  Q2: "How long?"                 → simple duration options
  Q3: "How bad?"                  → mild / moderate / severe face icons
  Q4: "Any known illness?"        → checklist (diabetes, TB, BP, etc.)
  Q5: "Measure vitals?"           → optional (Bluetooth device)

SCREEN 4: Recommendation
  ┌─────────────────────────────────┐
  │  🔴  REFER IMMEDIATELY          │  ← or 🟡 MONITOR / 🟢 TREAT
  │                                 │
  │  "रोगी को आज PHC ले जाएं"      │  ← local language
  │  (Take patient to PHC today)    │
  │                                 │
  │  [🔊 Play Audio] [📤 Share]     │
  └─────────────────────────────────┘

SCREEN 5: Follow-up Log
  └── Record what action was taken → saved offline
```

### 8.3 Design System

```
Colors:
  Primary:    #1E7E46  (forest green — health, trust)
  Accent:     #2ECC71  (lime green — positive action)
  Warning:    #FF9900  (amber — AWS orange + caution)
  Danger:     #D32F2F  (red — urgent)
  Background: #F4F6F4  (off-white — easy on eyes in sunlight)
  Text:       #1A2A1A  (near-black — high contrast)

Typography:
  Dashboard:    Noto Sans (excellent multi-script support for Indian languages)
  ASHA App:     Noto Sans (same — consistent multi-language rendering)
  Heading size: 20–24px bold
  Body size:    14–16px regular
  Alert text:   18px bold (readability in low-light/outdoor)

Accessibility:
  Minimum contrast ratio: 4.5:1 (WCAG AA)
  Touch targets: minimum 48×48dp (ASHA app)
  Support for screen readers (TalkBack on Android)
  Colour-blind safe palette (not red/green only — icons reinforce meaning)
```

---

## 9. Security Architecture

### 9.1 Zero-Trust Network Design

```
Internet
    │
    ▼
AWS WAF (Web Application Firewall)
    │ DDoS protection, SQL injection, XSS blocking
    ▼
Amazon CloudFront (CDN + TLS termination)
    │
    ▼
API Gateway (rate limiting, JWT validation)
    │
    ▼
AWS Cognito (identity validation)
    │
    ▼
VPC Private Subnets (ap-south-1)
    │
    ├── Lambda functions (no public IPs)
    ├── SageMaker endpoints (private endpoint)
    └── HealthLake (VPC endpoint — no internet access)

Security Groups:
  sg-inference:  Allow inbound only from sg-api-gateway
  sg-healthlake: Allow inbound only from sg-inference + sg-lambda
  sg-cleanrooms: Allow inbound only from sg-lambda
```

### 9.2 Data Classification

| Data Class | Examples | Encryption | Access |
|------------|----------|-----------|--------|
| **PII** | Name, Aadhaar, phone | AES-256 + KMS | Doctor + Admin only |
| **PHI** | Diagnoses, medications, lab results | AES-256 + KMS | Doctor only (facility-scoped) |
| **Genomic** | VCF variants | AES-256 + separate KMS key | Doctor + explicit patient consent |
| **Aggregated** | Population trajectory trends | AES-256 | Admin + Public Health Officer |
| **Audit** | Who accessed what + when | AES-256 + tamper-evident | Admin + Compliance Officer |

### 9.3 Consent Management

```
PatientConsent
├── consentId (UUID)
├── patientId
├── grantedScopes: [
│   "trajectory_modeling",      // build disease trajectory
│   "counterfactual_simulation", // run treatment simulations
│   "federated_learning",        // contribute anonymised learning
│   "sms_alerts",               // receive SMS updates
│   "genomic_analysis"          // optional genomic processing
│   ]
├── grantedAt: DateTime
├── revokedAt: DateTime | null
└── consentVersion: "1.0"

Revocation: Patient can revoke any scope via SMS "STOP" or app
Effect: Data deleted from training pipeline within 30 days (DPDP Act compliance)
```

---

## 10. Deployment Design

### 10.1 Infrastructure as Code (AWS CloudFormation)

```
causalcare-stack/
├── vpc-stack.yaml              (VPC, subnets, security groups)
├── data-stack.yaml             (HealthLake, S3, Glue, Kinesis)
├── ai-stack.yaml               (SageMaker endpoints, Bedrock config)
├── api-stack.yaml              (API Gateway, Lambda, Cognito)
├── frontend-stack.yaml         (CloudFront, S3 static hosting)
├── monitoring-stack.yaml       (CloudWatch, CloudTrail, Macie)
└── federated-stack.yaml        (Clean Rooms configuration)
```

### 10.2 CI/CD Pipeline

```
Developer pushes code to GitHub (main branch)
    │
    ▼
GitHub Actions: Lint + Unit Tests + Security Scan (Bandit/ESLint)
    │  (must pass — PR blocked if failing)
    ▼
AWS CodePipeline: triggered on main merge
    │
    ├── Stage 1: Build
    │   ├── Docker image build (Lambda functions)
    │   ├── Model artifact packaging
    │   └── Frontend bundle build
    │
    ├── Stage 2: Test (staging environment)
    │   ├── Integration tests (against MIMIC-IV synthetic)
    │   ├── Model performance validation
    │   └── Security scan (AWS Inspector)
    │
    ├── Stage 3: Approval Gate
    │   └── Manual approval required for production deploy
    │
    └── Stage 4: Production (Blue/Green)
        ├── New version deployed to green environment
        ├── Traffic shifted 10% → 50% → 100% over 30 minutes
        └── Auto-rollback if error rate > 0.5%
```

### 10.3 Hospital Onboarding Process

```
Step 1: Hospital Admin registers via web portal
  └── Submits: Facility ID, PMJAY registration, admin contact

Step 2: Verification (automated)
  └── PMJAY API validation of facility registration

Step 3: One-click CloudFormation deployment
  └── Creates: isolated tenant environment + IAM roles + S3 bucket

Step 4: HL7 FHIR integration setup
  └── SMART on FHIR app launch or direct API key provided

Step 5: Edge model deployment
  └── SageMaker Edge model pushed to facility Android device via OTA

Step 6: Staff training
  └── In-app guided tour (< 30 minutes) + 2-hour ASHA training module

Total onboarding time target: < 2 days
```

---

## 11. Scalability Design

### 11.1 Auto-Scaling Configuration

```
SageMaker Inference Endpoints:
  min_instances: 2
  max_instances: 50
  scale_in_cooldown: 300s
  scale_out_cooldown: 60s
  target_metric: SageMakerVariantInvocationsPerInstance
  target_value: 1000 (invocations/minute)

Lambda Functions:
  reserved_concurrency: 1000 (per function)
  provisioned_concurrency: 50 (for inference functions — cold start avoidance)

Kinesis Data Streams:
  initial_shards: 500
  auto_scaling: enabled (CloudWatch → Lambda → UpdateShardCount)

API Gateway:
  throttle_burst_limit: 5000
  throttle_rate_limit: 1000 (per facility)
```

### 11.2 Multi-Region Strategy (Phase 3+)

```
Phase 1 (0–18 months): Single region — ap-south-1 (Mumbai)
Phase 2 (18–36 months): Active-passive — ap-south-1 primary + ap-southeast-1 (Singapore) DR
Phase 3 (36+ months):   Active-active — Mumbai + Hyderabad (AWS Local Zone when available)

Data Replication:
  HealthLake: Cross-region replication with 15-minute RPO
  S3: S3 Cross-Region Replication (CRR) — real-time
  KMS: Regional keys (data sovereignty — patient data stays in ap-south-1)
```

---

## 12. Error Handling & Resilience

### 12.1 Circuit Breaker Pattern

```python
# Pseudo-code for SageMaker endpoint circuit breaker
class SageMakerCircuitBreaker:
    THRESHOLD = 5          # failures before opening
    TIMEOUT = 30           # seconds before retry
    
    def call_endpoint(self, payload):
        if self.state == OPEN:
            return self.fallback_edge_inference(payload)  # use edge model
        try:
            result = sagemaker_endpoint.invoke(payload)
            self.record_success()
            return result
        except Exception as e:
            self.record_failure()
            if self.failure_count >= THRESHOLD:
                self.state = OPEN
            return self.fallback_edge_inference(payload)
```

### 12.2 Fallback Strategy

| Component Fails | Fallback Behaviour |
|----------------|-------------------|
| SageMaker endpoint | Route to edge model on device |
| Amazon Bedrock | Return pre-computed template explanation in local language |
| HealthLake | Serve from CloudFront cache (up to 5 minutes old) |
| Kinesis stream | Buffer to SQS queue (at-least-once delivery) |
| Internet (full outage) | Full offline mode — edge inference + local SQLite |

### 12.3 Dead Letter Queue Design

```
Every Lambda function → DLQ (SQS FIFO)
DLQ retention: 14 days
DLQ processing: Lambda reads DLQ every 5 minutes, retries with exponential backoff
Alert: CloudWatch alarm if DLQ depth > 100 messages
```

---

## 13. Design Decisions & Rationale

| Decision | Chosen Approach | Alternatives Considered | Reason |
|----------|----------------|------------------------|--------|
| **ML Framework** | Neural CDEs (PyTorch + torchdiffeq) | LSTM, Transformer | Neural CDEs handle irregular time series natively — critical for sparse Indian EHR data |
| **Primary Data Store** | Amazon HealthLake (FHIR R4) | PostgreSQL, DynamoDB | FHIR is the NHA/ABDM standard — enables eSanjeevani integration out of the box |
| **Language Model** | Amazon Bedrock (Claude Sonnet) | GPT-4, Gemini, LLaMA | AWS-native, lowest latency in ap-south-1, HIPAA-eligible, no cross-border data transfer |
| **Federated Learning** | AWS Clean Rooms + custom DP | PySyft, Flower | AWS Clean Rooms provides legal, auditable data clean rooms — critical for Indian hospital compliance |
| **Edge Runtime** | ONNX Runtime on Android | TensorFlow Lite, CoreML | ONNX gives model portability — same model trained on SageMaker runs on any Android device |
| **Frontend** | React Native (ASHA app) + React PWA (Doctor) | Flutter, native Android | React Native allows code sharing between platforms; PWA avoids app install barrier for doctors |
| **Primary Region** | ap-south-1 Mumbai | ap-southeast-1 Singapore | DPDP Act requires patient data to stay in India; Mumbai is the only AWS India region |
| **Authentication** | AWS Cognito + ABHA integration | Custom OAuth, Auth0 | Cognito is AWS-native + ABHA integration aligns with NHA standards for Indian health identity |

---

*This is a living design document — updated as architecture decisions evolve through each development phase.*

**Aditya Singh | CausalCare AI | AWS AI for Bharat Hackathon 2026**