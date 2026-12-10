# Result Trail
### AI4Elections Hackathon — Artificial Intelligence for Electoral Innovation, Integrity and Inclusion

**Track 2: Document Intelligence | Track 5: Observability Patterns**

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Render-46E3B7?style=for-the-badge&logo=render&logoColor=white)](https://ai4elections-hackathon.onrender.com/)
![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=flat&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?style=flat&logo=fastapi&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-Computer%20Vision-5C3EE8?style=flat&logo=opencv&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-blue.svg)

**Live application:** https://ai4elections-hackathon.onrender.com/

Result Trail is an election information, result digitisation and verification platform developed for the AI4Elections Hackathon. It brings voters, election officials and senior election administrators into one integrated system, supported by a shared FastAPI backend, database and AI-powered document processing engine.

The platform focuses on digitising polling-unit results from INEC Form EC8A, comparing manually submitted figures with AI-extracted values, checking mathematical consistency and making discrepancies available for human review.

The project is a fork of the hackathon organisers' starter template, extended into an integrated multi-portal application. It builds on the organiser-provided synthetic election data and supporting utilities, alongside team-developed EC8A samples, AI processing components and application functionality.

> **Important:** Result Trail is a hackathon prototype. It is not an official INEC platform and has not been approved for operational election deployment. Institutional partners are named only where written permission has been obtained. Winning or participating in the hackathon does not constitute endorsement or authorisation for real-world deployment.

---

## Table of Contents

- [Overview](#overview)
- [The Problem](#the-problem)
- [Our Approach](#our-approach)
- [Platform Architecture](#platform-architecture)
- [Core Features](#core-features)
- [The Three Portals](#the-three-portals)
- [Result Submission Workflow](#result-submission-workflow)
- [Result Trail AI Engine](#result-trail-ai-engine)
- [EC8A Document Structure](#ec8a-document-structure)
- [Mathematical Verification](#mathematical-verification)
- [Human Review and Result Publication](#human-review-and-result-publication)
- [Repository Structure](#repository-structure)
- [Technology Stack](#technology-stack)
- [Getting Started](#getting-started)
- [Running the AI Pipeline](#running-the-ai-pipeline)
- [Using the Notebooks](#using-the-notebooks)
- [Running Tests](#running-tests)
- [API Reference](#api-reference)
- [Database and Data](#database-and-data)
- [Security and Access Control](#security-and-access-control)
- [Deployment](#deployment)
- [Current Scope and Limitations](#current-scope-and-limitations)
- [Future Improvements](#future-improvements)
- [Contributing](#contributing)
- [License](#license)
- [Contact](#contact)

---

## Overview

Election results are generated at polling units, where officials complete result forms containing party-wise votes and other election information. These documents must be accurately captured, checked and made accessible to the appropriate stakeholders.

Result Trail provides a digital workflow for this process.

It combines:

1. **Election information and accessibility:** Voters can locate polling units, view directions and access officially published results.
2. **Secure result submission:** Election officials must undergo verification before submitting polling-unit results.
3. **Document intelligence:** The AI engine processes uploaded EC8A images and extracts handwritten information.
4. **Independent verification:** AI-extracted values are compared with manually entered values and checked against mathematical rules.
5. **Human oversight:** Senior officials review discrepancies and control result approval and publication.
6. **Transparency and traceability:** Important actions are recorded to support monitoring and accountability.

### The central principle

**AI assists the verification process; it does not replace the people responsible for reviewing and approving election results.**

An AI extraction, mathematical check or anomaly flag is not proof that a result is authentic or fraudulent. The platform does not automatically declare election winners.

---

## The Problem

Polling-unit results are recorded on physical documents. Digitising these documents introduces several challenges:

- Handwritten figures can be difficult to interpret.
- Manual data entry can introduce transcription errors.
- Party names and vote counts must remain correctly associated.
- Mathematical inconsistencies may go unnoticed.
- Result submissions need to be associated with the correct polling unit.
- Administrators need visibility into submission progress and outstanding reviews.
- Voters need a reliable way to find their polling units and access authorised results.

A digital platform must therefore do more than collect numbers. It needs a traceable process that preserves the original document, checks extracted information and allows authorised people to investigate discrepancies.

---

## Our Approach

Result Trail connects the result submission process to an AI-assisted document verification workflow.

An election official enters the result manually and uploads a photograph of the completed EC8A form. The AI engine independently processes the document, extracts the handwritten information and compares its interpretation with the official's manual entry.

The system then runs deterministic mathematical checks and identifies issues requiring attention.

Senior officials can inspect the original document, extracted values, confidence information, discrepancies and verification reports before making a decision.

Only approved and published results are made available through the public voter portal.

---

## Platform Architecture

Result Trail consists of three distinct portals connected to a shared backend and data layer.

```text
                         RESULT TRAIL
                              |
             +----------------+----------------+
             |                |                |
        VOTER PORTAL     OFFICIAL PORTAL   ADMIN PORTAL
             |                |                |
             +----------------+----------------+
                              |
                        FASTAPI BACKEND
                              |
          +-------------------+-------------------+
          |                   |                   |
     Authentication      Application API      Permissions
          |                   |                   |
          +-------------------+-------------------+
                              |
                       SHARED DATABASE
                              |
              +---------------+---------------+
              |               |               |
         Polling Units    Submissions      User Records
              |               |               |
              +---------------+---------------+
                              |
                       AI ENGINE
                              |
                  EC8A DOCUMENT PROCESSING
                              |
          +-------------------+-------------------+
          |                   |                   |
     Preprocessing       OCR Extraction      Row Mapping
          |                   |                   |
          +-------------------+-------------------+
                              |
                    MATHEMATICAL CHECKS
                              |
                      REVIEW AND FLAGS
                              |
                     HUMAN ADMIN REVIEW
                              |
                     APPROVAL AND RELEASE
                              |
                       PUBLIC RESULTS
```

### Shared backend

The three portals use the same application backend, database and election records. They are separated by role-based permissions rather than operating as independent systems.

The backend manages:

- User authentication and authorisation.
- Official verification applications.
- Polling-unit assignments.
- Result submissions.
- EC8A document uploads.
- AI processing and extraction records.
- Mathematical verification reports.
- Human review and approval.
- Public result publication.
- Audit records.

### Key architectural distinction

Official verification and result approval are two separate processes.

- **Official verification:** Determines whether an individual is authorised to submit results for an assigned polling unit.
- **Result approval:** Determines whether a specific submitted result has been reviewed and authorised for publication.

Being a verified official does not automatically make a submitted result approved.

---

## Core Features

| Feature | Description |
|---|---|
| Polling-unit finder | Search by state, LGA, ward and polling-unit code. |
| Interactive map | Display polling units using Leaflet. |
| Directions | Help voters navigate to their polling units. |
| Public results | Display only results authorised for publication. |
| Official registration | Allow election officials to register and apply for verification. |
| Official verification | Require senior approval before result submission is enabled. |
| Manual result entry | Capture party names and vote counts. |
| EC8A upload | Upload an image of the completed result sheet. |
| Geolocation capture | Record submission coordinates, accuracy and timestamp. |
| Handwriting extraction | Process handwritten information from the EC8A image. |
| Dual-entry comparison | Compare manually entered values with AI-extracted values. |
| Mathematical checks | Check relevant EC8A accounting relationships. |
| Anomaly flags | Highlight discrepancies and unusual submission patterns. |
| Human review | Allow authorised reviewers to inspect and resolve flagged submissions. |
| Result publication | Control which approved results become publicly accessible. |
| Auditability | Maintain records of important verification and review actions. |

---

## The Three Portals

### 1. Voter Portal

**Access:** `/`

The voter portal provides election information and access to authorised polling-unit results.

Features include:

- Search for polling units using state, LGA, registration area/ward and polling-unit code.
- View polling-unit locations on an interactive Leaflet map.
- Access directions to a selected polling unit.
- View election announcements and updates.
- Read frequently asked questions.
- View polling-unit result breakdowns after authorised publication.

The public portal does not expose draft, pending or unapproved submissions.

**Full map:** `/map`

### 2. Election Officials Portal

**Access:** `/official`

The official portal provides a controlled interface for election officials to submit polling-unit results.

#### Official registration and verification

An individual must first register and apply for verification.

A senior official reviews the application and determines whether the applicant can be authorised to submit results.

The system checks the official's assigned polling-unit code during submission. An unverified official must not be allowed to submit results, including through direct API requests.

#### Result submission

Once verified, an official can:

- Access their authorised polling-unit assignment.
- Enter party names and corresponding vote counts.
- Provide relevant result-sheet accounting fields.
- Capture the device's geolocation.
- Upload a photograph of the completed EC8A form.
- Submit the record for processing and review.
- Track submission status.

The geolocation record includes latitude, longitude, reported accuracy and timestamp where available.

Location information is supporting evidence. It does not independently prove that a result was recorded at the correct location or that the document is authentic.

### 3. Senior Officials and Administration Portal

**Access:** `/admin`

The administration portal provides central monitoring and review capabilities.

Features include:

- Monitor result submission progress.
- View submissions across polling units.
- Review pending official verification applications.
- Approve, reject or manage official verification.
- Inspect submitted EC8A images.
- Compare manually entered values with AI-extracted values.
- Inspect extracted text, confidence information and image crops.
- Review mathematical verification reports.
- Investigate location discrepancies and other flags.
- Request corrections or reject submissions.
- Approve eligible results.
- Publish approved results to the public portal.

Publishing is a privileged action. In the current role configuration, publication requires administrator access.

---

## Result Submission Workflow

Result Trail uses a dual-entry verification approach.

The official's manual entry and the AI engine's independent interpretation of the uploaded document provide two representations of the same result.

```text
Official Registration
        |
        v
Verification Application
        |
        v
Senior Official Review
        |
        +---- Rejected / Pending
        |
        v
Official Verified
        |
        v
Manual Result Entry
        |
        v
Geolocation Capture
        |
        v
EC8A Image Upload
        |
        v
AI Document Processing
        |
        v
OCR Extraction and Row Mapping
        |
        v
Manual vs AI Comparison
        |
        v
Mathematical Verification
        |
        v
Flags and Human Review
        |
        v
Senior Approval
        |
        v
Publication
        |
        v
Public Voter Portal
```

### Step-by-step

1. An election official registers on the platform.
2. The official submits information for verification.
3. A senior official reviews the application and polling-unit assignment.
4. Once approved, the official is authorised to submit results for the assigned polling unit.
5. The official enters the party-wise vote counts manually.
6. The platform captures available geolocation information.
7. The official uploads an EC8A image.
8. The AI engine processes the uploaded document.
9. Extracted party names and numerical values are mapped to their corresponding rows.
10. The system compares the AI interpretation with the manual entry.
11. Mathematical consistency checks are performed.
12. Discrepancies and other issues are flagged for review.
13. An authorised reviewer inspects the document and relevant evidence.
14. The result is approved or rejected.
15. Approved results are published by an authorised administrator.
16. The public portal displays the published result.

### Result lifecycle

A typical submission follows this lifecycle:

`Draft → Submitted → Processing → Needs Review → Reviewed → Approved → Published`

The actual state may vary depending on the review outcome. A submission may also be rejected or returned for correction.

---

## Result Trail AI Engine

The Result Trail AI Engine is responsible for processing EC8A images and extracting structured election information.

Its objective is to convert a photograph of a handwritten result sheet into structured data that can be compared with the official's manual submission.

### Processing pipeline

```text
EC8A IMAGE
    |
    v
IMAGE PREPROCESSING
    |
    v
DOCUMENT AND FIELD LOCALISATION
    |
    v
HANDWRITING OCR
    |
    v
PARTY-TO-VOTE ROW MAPPING
    |
    v
STRUCTURED DATA EXTRACTION
    |
    v
MATHEMATICAL VERIFICATION
    |
    v
MANUAL ENTRY COMPARISON
    |
    v
FLAGS AND REVIEW OUTPUT
```

### 1. Image preprocessing

The uploaded image is prepared for document processing.

Potential operations include:

- Image orientation correction.
- Document boundary detection.
- Perspective correction.
- Noise reduction.
- Contrast enhancement.
- Thresholding.
- Image resizing.
- Field and row cropping.

The preprocessing stage must preserve handwriting details, especially handwritten numerical values.

**Main tools:** OpenCV, NumPy and Pillow.

### 2. Document layout detection

The engine identifies relevant sections of the EC8A form.

These include:

- Election and polling-unit information.
- State, LGA, registration area and polling-unit details.
- Accounting fields.
- Party-result table.
- Party names.
- Numerical vote-count cells.
- Summary and certification fields.

Because party names and vote counts are arranged in rows, the layout stage is important for correctly associating each party with its corresponding figure.

### 3. Handwriting OCR

The OCR stage interprets handwritten information.

It must handle two important categories:

- Handwritten party names.
- Handwritten numerical vote counts.

Candidate technologies include PaddleOCR and Microsoft's TrOCR through the Hugging Face Transformers ecosystem.

OCR performance must be evaluated against labelled EC8A samples. A pretrained model should not be assumed to recognise Nigerian party names or handwritten election figures accurately without testing.

The engine should retain:

- Raw OCR output.
- Normalised interpretation.
- Confidence information, where available.
- Field coordinates.
- Uncertain or unreadable values.

### 4. Party-to-vote mapping

Correctly reading the words and numbers is not enough.

The system must determine which vote count belongs to which party.

Result Trail uses the spatial relationship between party-name cells and numerical cells, including row geometry and field coordinates, to associate extracted values.

This reduces the risk of pairing a correctly recognised number with the wrong party.

### 5. Structured extraction

The extracted information is represented as structured data for comparison, verification and review.

An illustrative output:

```json
{
  "document_type": "EC8A",
  "polling_unit": {
    "state": "Oyo",
    "lga": "Ibadan North",
    "registration_area": "Example Ward",
    "polling_unit_code": "001"
  },
  "party_results": [
    {
      "party_name": "APC",
      "votes": 125,
      "party_confidence": 0.98,
      "vote_confidence": 0.96
    }
  ],
  "verification_status": "pending_review"
}
```

*The values above are illustrative and do not represent actual election results. The production schema may contain additional fields.*

### 6. Comparison and verification

The AI output is compared against the manually submitted values.

The system identifies:

- Differences in party names.
- Differences in vote counts.
- Missing values.
- Unreadable fields.
- Low-confidence OCR output.
- Mathematical inconsistencies.
- Other conditions requiring human attention.

A discrepancy triggers review. It does not automatically establish wrongdoing.

---

## EC8A Document Structure

The current document-processing approach considers the major sections of the EC8A polling-unit result sheet.

| Section | Information |
|---|---|
| Header | State, LGA, registration area, polling-unit name and codes. |
| Accounting section | Election accounting fields and numerical entries. |
| Party table | Serial number, party name, figures, words and agent information. |
| Footer | Summary values, officer certification, stamp, QR information and date. |

### Why row geometry matters

Party results are arranged in a tabular structure.

For example:

| Party | Votes |
|---|---:|
| Party A | 125 |
| Party B | 87 |
| Party C | 42 |

The OCR system may recognise the party names and numbers separately. The mapping module must preserve the relationship between the two columns and their corresponding rows.

This is particularly important when handwriting, image quality or table alignment makes ordinary OCR reading order unreliable.

---

## Mathematical Verification

The verification module uses deterministic Python checks rather than relying on an AI model to perform arithmetic.

The current checks include:

| Check | Validation |
|---|---|
| Party vote total | Sum of party votes equals total valid votes. |
| Ballot accounting | Spoiled ballots + rejected ballots + total valid votes equals total used. |
| Ballot paper accounting | Unused ballot papers + total used equals issued ballot papers. |
| Accreditation | Accredited voters do not exceed registered voters. |
| Votes cast | Total used and total valid votes do not exceed accredited voters. |
| Missing information | Required fields are checked for missing or unknown values. |

The verification engine returns a result for each check, including its status and relevant expected and actual values where applicable.

A check can return:

- `pass` — the available values satisfy the rule.
- `fail` — the values violate the rule.
- `unknown` — the check cannot be completed because required information is missing or unavailable.

**Important:** The exact accounting relationships must be validated against the applicable EC8A form and election rules. A failed check is an inconsistency requiring investigation, not proof of manipulation.

---

## Human Review and Result Publication

Human review is a core part of Result Trail.

The platform is designed to preserve the evidence needed for an authorised reviewer to make an informed decision.

A reviewer should be able to inspect:

- Original uploaded EC8A image.
- Relevant document crops.
- Manually entered party names and vote counts.
- Raw OCR output.
- Normalised AI interpretation.
- Confidence information.
- Mathematical verification results.
- Geolocation information.
- Discrepancies and anomaly flags.
- Previous corrections and review decisions.

Where corrections are made, the system should retain the original submission and record the correction, reviewer, reason and timestamp.

### Publication rules

A result is not publicly visible merely because it has been submitted or processed successfully.

The publication workflow is:

`Submitted → Processed → Reviewed → Approved → Published`

Only published results are returned by the public results endpoint.

The platform does not automatically calculate or declare an election winner.

---

## Repository Structure

The repository is organised into the application backend, AI engine, data, notebooks, tools and tests.

```text
AI4Elections-Hackathon/
│
├── data/
│   ├── synthetic/
│   │   └── organiser-provided synthetic election tables
│   │
│   └── ec8a_samples/
│       ├── EC8A JPEG samples
│       ├── labels.json / labels.csv
│       └── _MANIFEST.md
│
├── src/
│   └── ai4elections/
│       ├── preprocessing.py
│       ├── layout.py
│       ├── ocr.py
│       ├── mapping.py
│       ├── schemas.py
│       ├── verification.py
│       ├── anomaly.py
│       ├── pipeline.py
│       ├── loaders.py
│       └── checks.py
│
├── app/
│   ├── db.py
│   ├── models.py
│   ├── auth.py
│   ├── seed.py
│   ├── schemas_api.py
│   │
│   ├── routers/
│   │   ├── auth.py
│   │   ├── polling_units.py
│   │   ├── verification.py
│   │   ├── submissions.py
│   │   └── public.py
│   │
│   ├── templates/
│   │   ├── base.html
│   │   ├── voter.html
│   │   ├── official.html
│   │   ├── admin.html
│   │   └── map.html
│   │
│   └── main.py
│
├── tools/
│   ├── run_pipeline.py
│   └── benchmark_ocr.py
│
├── notebooks/
│   ├── 01_...ipynb
│   ├── 02_...ipynb
│   ├── 03_...ipynb
│   ├── 04_...ipynb
│   ├── 05_...ipynb
│   └── 06_result_trail_demo.ipynb
│
├── tests/
│   ├── test_verification.py
│   ├── test_pipeline_mock.py
│   └── test_portals.py
│
├── docs/
├── uploads/
├── outputs/
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

### Important directories

**`app/`**

Contains the FastAPI application, database models, authentication logic, API routers and HTML templates for the three portals.

**`src/ai4elections/`**

Contains the Result Trail AI Engine, including preprocessing, layout analysis, OCR, mapping, verification and anomaly-related modules.

**`data/`**

Contains the synthetic election data and the EC8A samples and labels used for document-processing experiments.

**`notebooks/`**

Contains the organiser-provided exploratory notebooks and the team-developed Result Trail demonstration notebook.

**`tools/`**

Contains command-line utilities for running the processing pipeline and benchmarking OCR performance.

**`tests/`**

Contains automated tests for mathematical verification, the mock processing pipeline and portal/database workflows.

**`uploads/` and `outputs/`**

Used for local uploaded documents and generated processing outputs. These are runtime directories and should not be treated as permanent storage in production.

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application and AI processing language. |
| FastAPI | Backend API and application routing. |
| SQLAlchemy | Database ORM. |
| SQLite | Local/demo database configuration. |
| Pydantic | Data validation and schemas. |
| OpenCV | Image processing and preprocessing. |
| NumPy | Numerical and image operations. |
| Pillow | Image handling. |
| Pandas | Dataset processing and analysis. |
| Scikit-learn | Supporting machine-learning and anomaly-detection experiments. |
| Jupyter | Exploratory analysis and demonstrations. |
| Leaflet | Interactive polling-unit maps. |
| HTML, CSS and JavaScript | Portal interfaces and client-side interactions. |
| Jinja2 | Server-side HTML templating. |
| Python-JOSE | Token-based authentication support. |
| Passlib / bcrypt | Password hashing support. |
| Uvicorn | ASGI application server. |
| ImageHash | Image similarity and duplicate-image checks. |

### OCR dependencies

Heavy OCR libraries are intentionally kept separate from the lightweight base requirements while the OCR approach is benchmarked.

Candidate dependencies include:

- PaddlePaddle.
- PaddleOCR.
- PyTorch.
- Hugging Face Transformers.

Install only the dependencies required by the OCR implementation being tested. Their compatibility and deployment resource requirements should be evaluated before enabling them in the live environment.

---

## Getting Started

Follow these instructions to run Result Trail locally.

### Prerequisites

- Python 3.10 or a compatible version supported by the installed dependencies.
- Git.
- pip.
- A terminal or command prompt.

### 1. Clone the repository

```bash
git clone https://github.com/Dronecor/-AI4Elections-Hackathon.git
cd -AI4Elections-Hackathon
```

If your local directory has a different name, navigate into that directory instead.

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it.

**Windows:**

```powershell
.venv\Scripts\activate
```

**macOS / Linux:**

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a local `.env` file using the provided template:

```bash
cp .env.example .env
```

On Windows Command Prompt:

```cmd
copy .env.example .env
```

Configure the appropriate values for your environment.

Example configuration:

```env
SECRET_KEY=replace-with-a-long-random-secret
DATABASE_URL=sqlite:///./result_trail.db
```

Use a strong, unique secret key for any deployed environment. Never commit `.env` or real credentials to GitHub.

### 5. Initialise the database

Run the seed function:

```bash
python -c "from app.seed import seed; seed()"
```

The current seed utility creates demonstration data, including:

- 900 synthetic polling units.
- 2 elections.
- Frequently asked questions.
- Demonstration administrative and senior accounts.

The exact seeded records depend on the current seed implementation.

**Security note:** Seeded credentials are for local demonstration only. Do not expose default administrative credentials on a public deployment. Replace them with secure, individually managed accounts and rotate any credentials that have been exposed.

### 6. Start the application

```bash
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Open the application in your browser:

| Portal | Local URL |
|---|---|
| Voter portal | http://localhost:8000/ |
| Full map | http://localhost:8000/map |
| Election official portal | http://localhost:8000/official |
| Senior/admin portal | http://localhost:8000/admin |

Interactive API documentation may also be available at:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

These documentation routes depend on the current FastAPI configuration.

---

## Running the AI Pipeline

The AI pipeline can be executed independently of the web application.

### 1. Run the mock pipeline

```bash
python tools/run_pipeline.py --mock
```

The mock mode is useful for testing pipeline integration without requiring the full OCR model stack.

### 2. Process an EC8A sample

```bash
python tools/run_pipeline.py data/ec8a_samples/unnamed.jpg --mock --out outputs
```

Replace the sample path with an image that exists in your local dataset.

### 3. Benchmark OCR

```bash
python tools/benchmark_ocr.py
```

The benchmark utility writes its output to:

```text
outputs/benchmark.json
```

The benchmark is intended to support evaluation of OCR and party-to-vote mapping against labelled samples.

Do not interpret mock-pipeline results as evidence of real OCR accuracy.

---

## Using the Notebooks

The project includes exploratory notebooks from the organiser's starter template and a team-developed Result Trail demonstration notebook.

Start Jupyter:

```bash
jupyter notebook
```

Open:

```text
notebooks/06_result_trail_demo.ipynb
```

The notebook provides a demonstration of the team's Result Trail workflow and document-processing experiments.

The other notebooks should be considered alongside their original purpose and contribution to the starter project.

### 5. Tests
```bash
pytest -q   # 12 passed: verification, pipeline mock, portal DB flows
# Demo seed (repeatable, non-destructive)
python -c "from app.seed_demo import seed_demo; seed_demo()"   # RT-001..RT-008 synthetic
uvicorn app.main:app --port 8000 --reload
# Then open /admin → Flags & Alerts / Result Verification, and / → View Published Result
```

### 6. Demo workflow (admin → voter)
1. Login at `/admin` as `admin@resulttrail.ng / Admin123!`
2. **Flags & Alerts** → Investigate `RT-002` (manual vs AI mismatch) → Mark under review → Resolve with reason
3. **Result Verification** → Open `RT-001` (clean) → inspect manual vs AI match, math checks pass → Add review note → **Approve**
4. **Publish** the approved `RT-001` (admin only) → confirm published badge
5. Open `/` (voter) → search PU `SIM-00001` → **View Published Result** → see party votes, accounting, publication timestamp
6. Direct API check: `GET /api/public/results?pu_code=SIM-00001` returns only published; `GET /api/public/results/9999` for unpublished returns 404

---

## Running Tests

Run the automated test suite:

```bash
pytest -q
```

The current test suite includes tests covering:

- Mathematical verification.
- Mock AI pipeline execution.
- Portal and database workflows.

The supplied development test baseline is **12 passing tests**. Test results may change as the codebase evolves, so always run the suite locally before relying on this figure.

---

## API Reference

The FastAPI backend exposes endpoints for authentication, polling-unit lookup, official verification, result submission, review and publication.

* `POST /api/auth/register`, `POST /api/auth/login`, `GET /api/auth/me`
* `GET /api/polling-units`, `GET /api/polling-units/{code}`, `GET /api/polling-units/meta/states`, `GET /api/polling-units/meta/lgas`
* `POST /api/verification/apply`, `GET /api/verification/mine`, `GET /api/verification/pending`, `POST /api/verification/{id}/review`
* `POST /api/submissions` (multipart: `pu_code`, `manual_data` JSON, `image`, `lat/lng/accuracy`), `GET /api/submissions/mine`, `GET /api/submissions`, `GET /api/submissions/{id}`, `POST /api/submissions/{id}/review`, `POST /api/submissions/{id}/publish`
* **Flags & Alerts:** `GET /api/admin/flags`, `GET /api/admin/flags/stats`, `GET /api/admin/flags/{id}`, `POST /api/admin/flags/{id}/review`, `POST /api/admin/flags/{id}/resolve`, `POST /api/admin/flags/{id}/dismiss`
* **Verification:** `GET /api/admin/results`, `GET /api/admin/results/stats`, `GET /api/admin/results/{id}`, `POST /api/admin/results/{id}/review`, `POST /api/admin/results/{id}/approve`, `POST /api/admin/results/{id}/reject`, `POST /api/admin/results/{id}/publish`, `POST /api/admin/results/{id}/unpublish`, `POST /api/admin/results/seed-demo`
* `GET /api/public/results?pu_code=&election_id=&state=&lga=&q=` (only `published`), `GET /api/public/results/{id}` (published only), `GET /api/public/faqs`, `GET /api/public/announcements`
* Legacy AI: `POST /api/results/upload` (file) and `GET /api/health`

### Authentication

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/register` | Register a user. |
| POST | `/api/auth/login` | Authenticate a user. |
| GET | `/api/auth/me` | Retrieve the current authenticated user. |

### Polling Units

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/polling-units` | Retrieve/search polling units. |
| GET | `/api/polling-units/{code}` | Retrieve a polling unit by code. |
| GET | `/api/polling-units/meta/states` | Retrieve available states. |
| GET | `/api/polling-units/meta/lgas` | Retrieve available LGAs. |

### Official Verification

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/verification/apply` | Submit an official verification application. |
| GET | `/api/verification/mine` | Retrieve the current official's application. |
| GET | `/api/verification/pending` | Retrieve pending verification applications. |
| POST | `/api/verification/{id}/review` | Review a verification application. |

### Result Submissions

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/submissions` | Submit polling-unit results and an EC8A image. |
| GET | `/api/submissions/mine` | Retrieve the current official's submissions. |
| GET | `/api/submissions` | Retrieve submissions for authorised reviewers. |
| GET | `/api/submissions/{id}` | Retrieve a specific submission. |
| POST | `/api/submissions/{id}/review` | Review a submitted result. |
| POST | `/api/submissions/{id}/publish` | Publish an approved result. |

The submission endpoint accepts multipart form data, including:

- `pu_code` — polling-unit code.
- `manual_data` — JSON containing manually entered result information.
- `image` — uploaded EC8A image.
- `lat` — latitude.
- `lng` — longitude.
- `accuracy` — reported geolocation accuracy.

### Public Information

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/public/results` | Retrieve published results only. |
| GET | `/api/public/faqs` | Retrieve frequently asked questions. |
| GET | `/api/public/announcements` | Retrieve public announcements. |

### Legacy / AI Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/results/upload` | Legacy result upload endpoint. |
| GET | `/api/health` | Health-check endpoint. |

For implementation details, inspect the relevant files under `app/routers/`.

Additional API documentation is available in:

```text
docs/05_templates/API_REFERENCE_TEMPLATE.md
```

The interactive FastAPI documentation, where enabled, should be treated as the most direct reference for the running API.

---

## Database and Data

### Database

The current local/demo configuration uses SQLite through SQLAlchemy.

The database is created or initialised through the application's database and seed utilities.

The database supports the application's core records, including user accounts, polling units, official verification and result submissions.

The deployed environment must use a persistent database configuration. A local SQLite file should not be assumed to persist on an ephemeral hosting filesystem.

### Synthetic election data

The starter project includes synthetic election tables containing approximately 900 polling-unit records.

These records are for development, demonstration and testing. They are not verified official election results.

### EC8A samples

The team-developed document samples are stored in:

```text
data/ec8a_samples/
```

The directory includes EC8A JPEG images and associated labels in JSON/CSV format, together with a manifest.

The labelled samples support development and evaluation of document processing.

Synthetic or limited sample data may not represent the full range of handwriting, document conditions and operational variations encountered during actual elections. Model performance should therefore be reported only against clearly defined evaluation data.

---

## Security and Access Control

Result Trail uses role-based access control to separate public access, election-official actions and administrative operations.

### Public users

Can access public election information and published results.

### Verified election officials

Can submit results only when their official verification status permits it and the submission corresponds to their assigned polling unit.

### Senior officials

Can review verification applications and result submissions, investigate discrepancies and perform permitted review actions.

### Administrators

Have privileged administrative capabilities, including result publication where authorised.

### Important security principles

- Official verification must be enforced on the backend, not only in the user interface.
- An official must not be able to submit results for an unassigned polling unit.
- Public users must not access unpublished submissions.
- Result publication must require appropriate privileges.
- Passwords must be securely hashed.
- Authentication secrets must be stored in environment variables.
- Uploaded files must be validated and stored safely.
- Administrative and review actions should be auditable.
- Corrections must preserve the original submitted values and relevant history.
- Sensitive credentials, real official documents and private user information must not be committed to the public repository.

A hackathon prototype should not be assumed to satisfy the security, privacy, availability and audit requirements of an operational election system without further independent assessment.

---

## Deployment

The current live demonstration is hosted on Render:

**https://ai4elections-hackathon.onrender.com/**

### Deployment considerations

A deployment environment must account for the backend, database, uploaded EC8A images and any AI processing requirements.

#### Backend hosting

The FastAPI application can be run using Uvicorn.

A production deployment should use a suitable process configuration, secure environment variables and appropriate logging.

#### Persistent database

The current demo uses SQLite. For production-oriented deployments, a managed PostgreSQL database may be more appropriate.

If SQLite is retained for a demonstration, its database file must be stored on persistent storage.

#### Uploaded documents

Uploaded EC8A images and generated processing outputs should not depend on temporary application storage.

Use persistent storage or an object-storage service, with appropriate access controls and retention policies.

#### Environment variables

At minimum, configure:

```env
SECRET_KEY=your-secure-random-secret
DATABASE_URL=your-database-connection-string
```

The actual environment variables must match the application's configuration.

#### AI processing resources

OCR models may require substantial memory, CPU or GPU resources. Benchmark the selected models before choosing a hosting plan.

For a larger deployment, it may be appropriate to run the AI engine as a separate worker or service rather than processing every document inside the main web application process.

#### Deployment checklist

- [ ] Configure a secure `SECRET_KEY`.
- [ ] Configure persistent database storage.
- [ ] Configure persistent storage for uploaded documents.
- [ ] Remove or rotate demonstration credentials.
- [ ] Restrict administrative access.
- [ ] Configure HTTPS.
- [ ] Validate file-upload restrictions.
- [ ] Configure application logs and error monitoring.
- [ ] Run automated tests.
- [ ] Test official verification and submission permissions.
- [ ] Test the approval and publication workflow.
- [ ] Confirm that unpublished results are inaccessible publicly.
- [ ] Test backup and recovery procedures.

---

## Current Scope and Limitations

Result Trail is a hackathon prototype designed to demonstrate an integrated election information and document-verification workflow.

Its current scope should be understood in the context of the available implementation and sample data.

1. **OCR performance:** Handwriting recognition must be evaluated against labelled EC8A samples. Mock processing is not equivalent to a fully validated OCR model.
2. **Document variation:** Different image quality, handwriting styles, lighting conditions and form variations may affect extraction accuracy.
3. **Synthetic data:** The organiser-provided election dataset is synthetic and must not be interpreted as actual election results.
4. **Geolocation:** Device geolocation can support investigation but cannot independently establish the authenticity of a submission.
5. **AI flags:** An anomaly or discrepancy is an indication for review, not a fraud determination.
6. **Human oversight:** The platform requires authorised human review and approval before publication.
7. **Operational readiness:** The prototype has not been certified or authorised for official election operations.
8. **External integrations:** Any connection to official electoral systems, authoritative voter information or external mapping services must be separately validated and authorised.

---

## Future Improvements

Potential areas for further development include:

- Expanded and more representative labelled EC8A datasets.
- Benchmarking and fine-tuning handwriting recognition models.
- Improved document-layout detection across EC8A variations.
- Better OCR confidence calibration and uncertainty handling.
- More robust party-name normalisation and row association.
- Enhanced image-quality assessment.
- Duplicate document and image similarity detection.
- Improved geospatial validation against verified polling-unit coordinates.
- PostgreSQL migration and scalable document storage.
- Background processing for large document workloads.
- More comprehensive audit trails and reporting.
- Stronger automated security and permission tests.
- Independent evaluation of accuracy, reliability and operational suitability.

---

## Contributing

Contributions, feedback and technical discussions are welcome.

To contribute:

1. Fork the repository.
2. Create a feature branch.
3. Make your changes.
4. Run the automated test suite.
5. Commit your changes with a clear message.
6. Open a pull request describing the changes.

Example:

```bash
git checkout -b feature/your-feature
```

Run tests before submitting:

```bash
pytest -q
```

Please avoid committing:

- `.env` files.
- Database files containing private information.
- Real election documents without appropriate authorisation.
- Passwords, tokens or API keys.
- Large generated model files unless they are intentionally managed through an appropriate storage mechanism.

---



## Contact

**Project:** Result Trail  
**Hackathon:** AI4Elections Hackathon  
**Theme:** Artificial Intelligence for Electoral Innovation, Integrity and Inclusion  
**Track:** Track 2 — Electoral Data Analysis, Operational Insights & Decision Support   

**Organiser / programme contact:** Rise Networks  
**Website:** https://ai4elections.risenetworks.org

**Live Demo:** https://ai4elections-hackathon.onrender.com/

