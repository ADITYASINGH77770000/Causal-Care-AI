# REQUIREMENTS.md
# CausalCare AI — AWS AI for Bharat Hackathon
**Author:** Aditya Singh | Solo Participant  
**Version:** 1.0.0  
**Last Updated:** February 2026

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Functional Requirements](#2-functional-requirements)
3. [Non-Functional Requirements](#3-non-functional-requirements)
4. [AWS Service Requirements](#4-aws-service-requirements)
5. [Data Requirements](#5-data-requirements)
6. [User Requirements](#6-user-requirements)
7. [Integration Requirements](#7-integration-requirements)
8. [Security & Compliance Requirements](#8-security--compliance-requirements)
9. [Performance Requirements](#9-performance-requirements)
10. [Constraints & Assumptions](#10-constraints--assumptions)
11. [Out of Scope](#11-out-of-scope)

---

## 1. Project Overview

### 1.1 Problem Statement
India faces a critical healthcare access gap — 76% of Community Health Centres in Tier-2/3 cities have no specialist doctors. Clinical decisions are made with incomplete data, no specialist access, and zero AI support. The result: 73% of Indians cannot access specialist care, rare diseases take 5–7 years to diagnose, and preventable illnesses cost the economy ₹6.2 Lakh Crore annually.

### 1.2 Solution Summary
**CausalCare AI** is an AWS-powered platform that builds a continuously-updated **causal model of each patient's disease trajectory** — predicting not just what will happen, but what will happen *if a doctor intervenes* with a specific treatment. Unlike standard diagnostic AI (associative, snapshot-based), CausalCare simulates counterfactual treatment outcomes before a clinical decision is made, delivered in local Indian languages on low-bandwidth infrastructure.

### 1.3 Target Users

| User Type | Description | Primary Need |
|-----------|-------------|--------------|
| Rural MBBS Doctor | General physician in Tier-2/3 clinic | Next-best-action recommendation in local language |
| ASHA / ANM Worker | Community health worker doing home visits | Simplified triage: refer / monitor / treat |
| Hospital Administrator | PHC/CHC or PMJAY hospital admin | Population health dashboard, compliance reports |
| Patient | PMJAY-enrolled patient in rural India | Multilingual health alerts via SMS/app |
| Public Health Officer | District/state health officer | Aggregate disease trajectory analytics |

---

## 2. Functional Requirements

### 2.1 Data Ingestion Module

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-DI-01 | System SHALL ingest Electronic Health Records (EHR) in HL7 FHIR R4 format via REST API | HIGH |
| FR-DI-02 | System SHALL ingest real-time wearable biosignals (heart rate, SpO2, BP) via AWS IoT Core MQTT protocol | HIGH |
| FR-DI-03 | System SHALL ingest lab results from LIMS systems via HL7 v2 and FHIR DiagnosticReport resources | HIGH |
| FR-DI-04 | System SHALL ingest clinical notes via voice recording (converted to text via Amazon Transcribe Medical) | HIGH |
| FR-DI-05 | System SHALL ingest genomic variant data in VCF format via Amazon Omics | MEDIUM |
| FR-DI-06 | System SHALL support offline data capture and sync when internet connectivity is intermittent | HIGH |
| FR-DI-07 | System SHALL support structured data entry via a simplified ASHA worker mobile form (5 fields minimum) | HIGH |
| FR-DI-08 | System SHALL deduplicate patient records across multiple facility visits using probabilistic patient matching | MEDIUM |

### 2.2 Patient Trajectory Engine

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-PT-01 | System SHALL maintain a continuously-updated Disease Trajectory Score for each active condition per patient | HIGH |
| FR-PT-02 | System SHALL model disease progression using Neural Controlled Differential Equations (Neural CDEs) trained on longitudinal patient data | HIGH |
| FR-PT-03 | System SHALL compute a "Disease Age Index" — a numerical score indicating how far advanced a patient is on each disease timeline | HIGH |
| FR-PT-04 | System SHALL detect trajectory deterioration and trigger real-time alerts within 60 seconds of signal change | HIGH |
| FR-PT-05 | System SHALL support simultaneous multi-condition trajectory tracking (minimum 3 concurrent conditions per patient) | MEDIUM |
| FR-PT-06 | System SHALL update trajectory scores upon every new data point ingestion (lab result, vital sign, clinical note) | HIGH |
| FR-PT-07 | System SHALL retain trajectory history for minimum 5 years per patient | MEDIUM |

### 2.3 Counterfactual Treatment Simulator

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-CT-01 | System SHALL simulate predicted patient outcomes for a minimum of 3 treatment options simultaneously | HIGH |
| FR-CT-02 | System SHALL express simulation results as probability distributions (e.g., 78% 90-day survival under Treatment A) | HIGH |
| FR-CT-03 | System SHALL surface the top recommended action ranked by predicted patient benefit | HIGH |
| FR-CT-04 | System SHALL complete counterfactual simulation within 5 seconds of doctor request | HIGH |
| FR-CT-05 | System SHALL display confidence intervals alongside each prediction | MEDIUM |
| FR-CT-06 | System SHALL log all simulation inputs and outputs for audit trail | HIGH |
| FR-CT-07 | System SHALL allow the doctor to override any AI recommendation with a manual decision (logged) | HIGH |

### 2.4 Multilingual Explanation Engine

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-ML-01 | System SHALL convert model outputs into plain-language clinical summaries using Amazon Bedrock (Claude) | HIGH |
| FR-ML-02 | System SHALL support a minimum of 12 Indian languages: Hindi, Tamil, Telugu, Bengali, Marathi, Gujarati, Kannada, Malayalam, Odia, Punjabi, Assamese, and English | HIGH |
| FR-ML-03 | System SHALL deliver explanations at a reading level accessible to non-specialist MBBS doctors | HIGH |
| FR-ML-04 | System SHALL send patient-facing alerts via SMS through Amazon SNS in the patient's preferred language | HIGH |
| FR-ML-05 | System SHALL support voice output of explanations for low-literacy ASHA workers using Amazon Polly | MEDIUM |
| FR-ML-06 | System SHALL ensure all generated explanations are clinically reviewed before deployment via a validation pipeline | HIGH |

### 2.5 Rare Disease Reasoning Module

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-RD-01 | System SHALL support zero-shot rare disease hypothesis generation from symptom clusters using Amazon Bedrock + HPO/OMIM knowledge graph | MEDIUM |
| FR-RD-02 | System SHALL flag cases that match known rare disease phenotype patterns with a confidence score | MEDIUM |
| FR-RD-03 | System SHALL recommend specialist referral pathways for suspected rare disease cases | MEDIUM |
| FR-RD-04 | System SHALL NOT make definitive rare disease diagnoses — only generate ranked differential hypotheses | HIGH |

### 2.6 Federated Learning Network

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-FL-01 | System SHALL enable multi-hospital model improvement via AWS Clean Rooms without raw patient data leaving the originating facility | HIGH |
| FR-FL-02 | System SHALL apply differential privacy (epsilon ≤ 1.0) to all model gradients before aggregation | HIGH |
| FR-FL-03 | System SHALL allow individual hospitals to opt in/out of federated training at any time | HIGH |
| FR-FL-04 | System SHALL produce aggregated model updates at minimum weekly cadence | MEDIUM |
| FR-FL-05 | System SHALL validate aggregated model performance against holdout test set before deployment | HIGH |

### 2.7 Doctor Dashboard

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-DD-01 | System SHALL provide a web-based doctor dashboard accessible on desktop and mobile browsers | HIGH |
| FR-DD-02 | Dashboard SHALL display patient Disease Trajectory Clock with colour-coded urgency (Red / Amber / Green) | HIGH |
| FR-DD-03 | Dashboard SHALL display Counterfactual Treatment Simulator with probability bars for each option | HIGH |
| FR-DD-04 | Dashboard SHALL surface the top recommended action in one sentence in the doctor's preferred language | HIGH |
| FR-DD-05 | Dashboard SHALL load patient summary within 3 seconds on a 4G connection | HIGH |
| FR-DD-06 | Dashboard SHALL function in offline/low-bandwidth mode with cached patient data for up to 24 hours | HIGH |
| FR-DD-07 | Dashboard SHALL support patient search by name, PMJAY ID, Aadhaar-linked health ID, or phone number | HIGH |

### 2.8 ASHA Worker App

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-AW-01 | System SHALL provide a simplified mobile app for ASHA/ANM workers (Android-first, React Native) | HIGH |
| FR-AW-02 | App SHALL support a 5-question symptom check flow resulting in a "Refer / Monitor / Treat" recommendation | HIGH |
| FR-AW-03 | App SHALL work fully offline and sync data when connectivity is restored | HIGH |
| FR-AW-04 | App SHALL display outputs in local language with audio support | HIGH |
| FR-AW-05 | App SHALL require no more than 2 hours of training to use proficiently | HIGH |

---

## 3. Non-Functional Requirements

### 3.1 Availability
- System SHALL maintain **99.5% uptime** for cloud components (SLA backed by AWS)
- System SHALL support **graceful degradation** — if cloud is unreachable, edge inference SHALL continue locally
- Planned maintenance windows SHALL not exceed **4 hours per month**

### 3.2 Scalability
- System SHALL support **50,000 concurrent patients** at launch
- System SHALL scale to **5 million patients** across 5,000 PMJAY hospitals within 3 years
- Architecture SHALL be horizontally scalable with no re-architecture required

### 3.3 Reliability
- Model inference SHALL have a **maximum error rate of 0.1%** for system-level failures
- All patient data writes SHALL be **ACID-compliant** with zero data loss tolerance
- Backup recovery time objective (RTO): **< 4 hours**; Recovery point objective (RPO): **< 1 hour**

### 3.4 Maintainability
- All code SHALL be maintained in a version-controlled repository (GitHub)
- System SHALL support **zero-downtime deployments** via blue/green deployment on AWS
- Model retraining SHALL be triggerable via a CI/CD pipeline without manual intervention

### 3.5 Usability
- Doctor dashboard SHALL achieve a **System Usability Scale (SUS) score ≥ 75** in user testing
- ASHA worker app SHALL be usable by individuals with primary school education in their native language
- All UI text SHALL be available in a minimum of **12 Indian languages**

---

## 4. AWS Service Requirements

| AWS Service | Purpose | Requirement |
|-------------|---------|-------------|
| **Amazon SageMaker** | Neural CDE model training + real-time inference | Minimum ml.m5.2xlarge for inference; training on ml.p3.2xlarge |
| **Amazon Bedrock (Claude)** | Multilingual NL explanation generation + rare disease reasoning | Claude Sonnet model; max latency 5s per generation |
| **Amazon HealthLake** | FHIR-compliant longitudinal patient data store | HL7 FHIR R4 compliant; minimum 500K patient records |
| **Amazon Kinesis Data Streams** | Real-time biosignal + EHR event ingestion | < 1 second ingestion latency; minimum 500 shards |
| **Amazon Comprehend Medical** | Clinical NLP — ICD-10/SNOMED entity extraction from notes | Batch + real-time modes required |
| **Amazon Omics** | Genomic variant data storage and query | VCF format ingestion; variant annotation support |
| **AWS IoT Core** | Wearable device management and data ingestion | MQTT protocol; support for 50,000+ concurrent devices |
| **AWS Glue + Amazon S3** | Data lake — multimodal data ETL and storage | Minimum 20TB initial capacity; auto-scaling |
| **AWS Clean Rooms** | Federated multi-hospital model training | Differential privacy support; audit logging |
| **Amazon Macie** | Automated PII detection and data classification | Scan all S3 buckets continuously |
| **AWS KMS** | Encryption of patient data at rest and in transit | AES-256 encryption; key rotation every 365 days |
| **AWS IAM** | Role-based access control for all system components | Principle of least privilege; MFA required for admin roles |
| **Amazon SNS + Amazon Translate** | Multilingual patient SMS alerts | 12 language support; < 30 second delivery |
| **Amazon CloudFront + API Gateway** | Low-latency dashboard delivery | < 3 second page load; global CDN |
| **Amazon CloudTrail + CloudWatch** | Audit logging + monitoring | All API calls logged; 7-year retention for compliance |
| **AWS CloudFormation** | Infrastructure-as-Code deployment | One-click hospital onboarding |
| **SageMaker Edge Manager** | Lightweight model deployment to Tier-2/3 clinics | Offline inference support; OTA model updates |
| **Amazon Polly** | Voice output for ASHA worker app | 12 Indian language voices |
| **Amazon Transcribe Medical** | Voice-to-text for clinical note capture | Medical vocabulary; Hindi + English support |

---

## 5. Data Requirements

### 5.1 Training Data Sources (Public / Synthetic Only)

| Dataset | Type | Purpose |
|---------|------|---------|
| **MIMIC-IV** | Real de-identified ICU data (PhysioNet) | Primary causal trajectory model training |
| **eICU Collaborative Database** | Multi-center ICU data (208 hospitals) | Distribution shift reduction |
| **UK Biobank** | Longitudinal genomic + lifestyle data (500K participants) | Preventive trajectory modeling |
| **Synthea** | Synthetic patient generator | Indian-specific synthetic cohort generation |
| **OMOP Common Data Model** | Federated observational data standard | Multi-hospital federated learning |
| **Human Phenotype Ontology (HPO)** | Phenotype-to-disease knowledge graph | Rare disease reasoning |
| **OMIM** | Genetic disease database | Rare disease knowledge base |

> ⚠️ **No real Indian patient data is used in training. All Indian patient profiles used are synthetically generated using Synthea with Indian epidemiological parameters.**

### 5.2 Data Schema (Core Patient Record — FHIR R4)

```
Patient
├── id (UUID)
├── identifier (PMJAY ID, Aadhaar Health ID)
├── name (multilingual)
├── birthDate
├── gender
├── address (district, state, pin)
├── preferredLanguage
└── contact

Observation (linked to Patient)
├── code (LOINC / SNOMED)
├── value (quantity / string / boolean)
├── effectiveDateTime
├── device (wearable reference)
└── performer (ASHA / Doctor)

Condition (linked to Patient)
├── code (ICD-10)
├── onsetDateTime
├── trajectoryScore (custom extension)
├── diseaseAgeIndex (custom extension)
└── stage

MedicationStatement (linked to Patient)
├── medication (RxNorm)
├── dateAsserted
├── status
└── dosage

CausalSimulation (custom FHIR extension)
├── simulationId
├── timestamp
├── treatmentOptions[]
│   ├── treatmentCode
│   ├── predictedOutcome
│   ├── probabilityDistribution
│   └── confidenceInterval
├── recommendedAction
└── modelVersion
```

### 5.3 Data Retention Policy

| Data Type | Retention Period | Storage |
|-----------|-----------------|---------|
| Patient health records | 7 years (as per NMC guidelines) | Amazon HealthLake + S3 Glacier |
| Audit logs | 7 years | S3 + CloudTrail |
| Model training data | Duration of model lifecycle | S3 |
| Wearable raw signals | 90 days (then aggregated) | S3 Standard → S3 Intelligent-Tiering |
| SMS/notification logs | 1 year | S3 |

---

## 6. User Requirements

### 6.1 Doctor (Primary User)
- MUST be able to view full patient trajectory dashboard within 3 seconds
- MUST be able to trigger counterfactual simulation with one tap/click
- MUST receive explanation in chosen language (default: local state language)
- MUST be able to override and record own decision
- MUST be able to add clinical notes via voice in Hindi or English
- SHOULD receive proactive deterioration alerts via app push notification and SMS

### 6.2 ASHA / ANM Worker
- MUST be able to complete a patient triage in under 3 minutes
- MUST receive "Refer / Monitor / Treat" output in native language with audio
- MUST be able to register a new patient with minimal fields (name, age, gender, symptoms)
- MUST be able to work fully offline for up to 7 days without sync
- SHOULD be able to take and upload a photo of a prescription or lab report for auto-parsing

### 6.3 Hospital Administrator
- MUST be able to view population-level disease trajectory dashboard
- MUST be able to export compliance reports (DPDP, NMC) in PDF format
- MUST be able to manage doctor/ASHA worker access and roles
- SHOULD be able to view federated learning contribution metrics

### 6.4 Patient
- MUST receive alerts in preferred language via SMS (no app required)
- SHOULD be able to view own health summary via a simplified web link
- MUST be able to opt out of data sharing at any time

---

## 7. Integration Requirements

| System | Integration Type | Protocol | Notes |
|--------|-----------------|----------|-------|
| eSanjeevani (NHA) | REST API | HTTPS / FHIR | Plug-in AI layer for active consultations |
| PMJAY (Ayushman Bharat) | REST API | HTTPS | Patient eligibility + claims data |
| ABHA (Ayushman Bharat Health Account) | REST API | HTTPS | Unified patient health ID |
| NHA Health Records API | FHIR R4 | HTTPS | Longitudinal health record access |
| State LIMS systems | HL7 v2 / FHIR | HTTPS / VPN | Lab result ingestion |
| CoWIN / Vaccination records | REST API | HTTPS | Immunization history |
| Wearable devices | MQTT | AWS IoT Core | BP cuffs, pulse oximeters, glucometers |

---

## 8. Security & Compliance Requirements

### 8.1 Data Privacy
- System SHALL comply with **India's Digital Personal Data Protection (DPDP) Act 2023**
- System SHALL comply with **NMC (National Medical Commission) telemedicine guidelines 2020**
- System SHALL implement **data minimisation** — collect only what is clinically necessary
- Patients SHALL be able to **withdraw consent** and request data deletion at any time
- All data SHALL be stored in **AWS India region (ap-south-1, Mumbai)** — no cross-border data transfer without explicit consent

### 8.2 Authentication & Access Control
- All users SHALL authenticate via **multi-factor authentication (MFA)**
- Role-based access control (RBAC) SHALL be enforced via **AWS IAM**
- ASHA workers SHALL have read-only access to non-identifiable patient data
- Doctors SHALL have access only to patients under their registered facility
- Administrators SHALL have facility-scoped access, not national access

### 8.3 Encryption
- All data at rest SHALL be encrypted with **AES-256 via AWS KMS**
- All data in transit SHALL use **TLS 1.3 minimum**
- Genomic data SHALL be stored in a **separate encrypted partition** with additional access controls
- KMS keys SHALL be rotated every **365 days**

### 8.4 Audit & Monitoring
- Every AI recommendation and doctor decision SHALL be logged in **AWS CloudTrail**
- Logs SHALL be retained for **7 years** and be tamper-evident
- Amazon Macie SHALL scan all S3 buckets for PII continuously
- CloudWatch alarms SHALL trigger on any unusual access pattern within **5 minutes**

### 8.5 AI Responsibility Requirements
- System SHALL display a **"AI Recommendation — Not a Diagnosis"** disclaimer on all outputs
- All model outputs SHALL include a **confidence score**
- System SHALL NOT make autonomous treatment decisions — all actions require doctor confirmation
- Model performance SHALL be monitored for **demographic bias** (gender, age, geography) on a monthly basis
- A **model card** SHALL be published for every deployed model version

---

## 9. Performance Requirements

| Metric | Requirement | Measurement Method |
|--------|-------------|-------------------|
| Trajectory score update latency | < 2 seconds after new data point | CloudWatch metric |
| Counterfactual simulation response | < 5 seconds | API Gateway latency logs |
| Dashboard page load (4G network) | < 3 seconds | Synthetic monitoring |
| Bedrock NL explanation generation | < 5 seconds | CloudWatch Bedrock metrics |
| SMS alert delivery | < 30 seconds | SNS delivery receipts |
| Offline sync on reconnection | < 60 seconds for last 24hr data | Device telemetry |
| System availability | ≥ 99.5% monthly | CloudWatch availability dashboard |
| Concurrent users supported | 50,000 at launch | Load testing (k6) |
| Model inference throughput | 1,000 predictions/minute per endpoint | SageMaker endpoint metrics |

---

## 10. Constraints & Assumptions

### 10.1 Constraints
- **No real patient data** may be used for training — only publicly available or synthetic data
- All AWS deployments SHALL use **ap-south-1 (Mumbai) region** as primary
- Solution MUST work on **2G/3G connectivity** in degraded mode (offline-first architecture)
- Budget constraint: **< $5,000/month** for hackathon phase
- Device constraint: ASHA worker app MUST run on **Android 8.0+** devices with minimum 2GB RAM

### 10.2 Assumptions
- Target hospitals are PMJAY-enrolled and have at minimum a **basic Android smartphone** available
- eSanjeevani API access will be available via NHA sandbox for integration testing
- Doctors have completed at minimum **MBBS** (5.5-year medical degree)
- ASHA workers have access to smartphones provided under **NHM schemes**
- Internet connectivity exists at the facility level (even if intermittent) — fully disconnected villages are out of scope for Phase 1

---

## 11. Out of Scope

The following are explicitly **NOT** included in the current version:

-  Autonomous prescribing or treatment dispensing — CausalCare only recommends, never prescribes
-  Medical imaging analysis (X-ray, MRI, CT) — a separate specialist module, not in v1
-  Real-time surgical assistance
-  Mental health diagnosis or counselling
-  International deployment outside India in Phase 1
-  Full EHR replacement — CausalCare integrates with existing EHRs, not replaces them
-  Real patient data collection for training purposes
-  Bluetooth/USB device drivers — only MQTT/HTTP-based wearable APIs are in scope

---

*This document is a living specification and will be updated as the project evolves through each development phase.*

**Aditya Singh | CausalCare AI | AWS AI for Bharat Hackathon 2026**