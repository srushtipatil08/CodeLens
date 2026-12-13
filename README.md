# CodeLens – Intelligent Code Quality, Failure Analysis and Scalability Advisor

[![Python 3.12](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-1.0.0-009688.svg)](https://fastapi.tiangolo.com/)
[![React 19](https://img.shields.io/badge/React-19-61DAFB.svg)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.0-blue.svg)](https://www.typescriptlang.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> **Academic Capstone Context:**
> CodeLens is a software engineering analysis platform built around the research motivation of connecting:
> **Static AST Program Analysis + ML Defect-Risk Prediction + SHAP Explainability + Heuristic Failure Propagation + Scalable Architecture Recommendations**.
> 
> *Governance & Integrity Note:* CodeLens explicitly distinguishes direct static measurements (LOC, cyclomatic complexity, coupling) from predictive ML risk scores, heuristic failure simulations, and architectural recommendations. Results should be reviewed by qualified engineers and do not constitute absolute guarantees of runtime behavior. Uploaded user code is analyzed statically and is **never executed**.

---

## 🌟 Key Capabilities

1. **Python AST Structural Analysis**: Built-in Python `ast` visitor extracting line counts (LOC, LLOC), function definitions, class hierarchies, imports, control flow branches, nested blocks, and call sites.
2. **Complexity & Maintainability Index**: Computes McCabe Cyclomatic Complexity, Halstead Volume, Difficulty, Effort, Maximum Nesting Depth, and Software Engineering Maintainability Index (MI).
3. **Coupling & Dependency Analysis**: Traces internal cross-file imports and caller-callee relationships; computes Afferent Coupling ($Ca$), Efferent Coupling ($Ce$), and Instability Index ($I = Ce / (Ca + Ce)$).
4. **Code Smell & Anti-Pattern Detection**: Custom rule engine identifying Database/API calls inside loops (N+1 queries), file/socket I/O in loops, Long Methods (>50 LOC), God Classes, Deep Nesting (>4 levels), Broad Exception Handling (`except:` / `except Exception:`), and Global State Mutations.
5. **Static Analysis Linter Integration**: Subprocess wrappers for Bandit (security) and Ruff (PEP 8/correctness) with strict timeouts (15s) and graceful fallback to built-in AST security rules.
6. **Machine Learning Defect-Risk Prediction**: Supervised learning with Random Forest, Logistic Regression, and XGBoost trained on an 18-dimensional structural metric feature vector.
7. **Explainable AI with SHAP**: TreeExplainer attributions translating technical code metrics into human-readable positive/negative risk contributors (with transparent standardized z-score fallback if SHAP is unavailable).
8. **Line-Level Issue Identification**: Monaco Editor integration featuring syntax highlighting, gutter decorations, and clickable finding cards that jump directly to problematic source lines.
9. **Heuristic Failure Propagation Analysis**: Interactive React Flow graphs illustrating how code-level bottlenecks (e.g. iterative queries or synchronous I/O) cascade under load into connection pool exhaustion or HTTP 504 gateway timeouts.
10. **Workload Scalability Simulation**: Simulates discrete operation expansion across 100, 1,000, 10,000, and 100,000 request scenarios with latency risk tiers.
11. **Scalable Architecture Recommendations**: Interactive comparison between current bottlenecked topologies and modern decoupled architectures (Asynchronous Message Queues, Worker Pools, Caching Layers, and Repository Patterns).
12. **Publication-Ready PDF & JSON Reports**: Downloadable executive summaries generated with ReportLab and structured JSON dumps.
13. **Audit History Log**: SQLite database storing past analysis runs, comparative health scores, and metrics trends.

---

## 🏗 System Architecture

```
                                  +------------------------------------------+
                                  |         User Code Upload (ZIP / Local)   |
                                  +------------------------------------------+
                                                       |
                                                       v
+----------------------------------------------------------------------------------------------------------------+
|                                             CODELENS BACKEND (FastAPI)                                         |
|                                                                                                                |
|  [Repository Service]                                                                                          |
|       |--> Safe ZIP Unpacker (Zip Slip & Path Traversal Guards)                                                 |
|       |--> Python Source File Discovery & Filter (.git, .venv, node_modules ignored)                           |
|                                                                                                                |
|  [Static Analysis Engine]                                                                                      |
|       |--> AST Parser (Classes, Functions, Loops, DB/IO in Loops)                                              |
|       |--> Complexity Calculator (McCabe, Halstead, Maintainability Index)                                     |
|       |--> Dependency Graph Builder (Afferent Ca, Efferent Ce, Instability)                                    |
|       |--> Code Smell & Security Detector (N+1 Queries, Hardcoded Secrets, Insecure Eval)                      |
|       |--> External Linters (Bandit + Ruff with 15s subprocess timeout)                                        |
|                                                                                                                |
|  [Machine Learning & Explainability Engine]                                                                    |
|       |--> 18-Dimensional Feature Vector Extractor                                                             |
|       |--> Defect Predictor (Random Forest / Logistic Regression / XGBoost)                                    |
|       |--> SHAP Explainer (TreeExplainer feature attributions & human explanations)                             |
|                                                                                                                |
|  [Scalability & Architecture Advisor]                                                                          |
|       |--> Failure Propagation Simulator (Nodes & Edges for React Flow)                                        |
|       |--> Workload Scaling Engine (100 to 100k requests discrete operation growth)                            |
|       |--> Architecture Pattern Modernization (Current vs Decoupled Queue Alternatives)                        |
|                                                                                                                |
|  [Persistence & Reports]                                                                                       |
|       |--> SQLite / PostgreSQL Database (Analyses, Files, Findings, Metrics)                                    |
|       |--> ReportLab PDF Generator & Structured JSON Exporter                                                  |
+----------------------------------------------------------------------------------------------------------------+
                                                       |
                                                       v
+----------------------------------------------------------------------------------------------------------------+
|                                           CODELENS FRONTEND (React + Vite)                                     |
|                                                                                                                |
|  [Health Dashboard]         --> Health Score Gauge, Recharts Severity Pie & Top Risky Files                    |
|  [Code Explorer]            --> Monaco Editor with line markers, gutter squigglies & jump-to-line drawer       |
|  [Findings Table]           --> Multifaceted search & filtering (Critical, High, Medium, Low)                 |
|  [Failure Analysis]         --> Interactive React Flow risk propagation graph & workload simulator             |
|  [Architecture Advisor]     --> Interactive React Flow current vs proposed modern architecture comparison      |
|  [Model Management]         --> Model training console, held-out test metrics, feature importances chart       |
+----------------------------------------------------------------------------------------------------------------+
```

---

## 📁 Project Structure

```
CodeLens/
├── backend/
│   ├── app/
│   │   ├── main.py                     # FastAPI REST routes and lifecycle hooks
│   │   ├── config.py                   # Pydantic BaseSettings and limits
│   │   ├── database.py                 # SQLAlchemy engine and session factory
│   │   ├── models.py                   # SQLAlchemy database entities
│   │   ├── schemas.py                  # Pydantic schemas for requests & responses
│   │   │
│   │   ├── analyzer/
│   │   │   ├── ast_parser.py           # AST-based extraction (LOC, functions, classes, DB/IO in loop)
│   │   │   ├── complexity.py           # McCabe Cyclomatic, Halstead, Maintainability Index
│   │   │   ├── dependencies.py         # Module import graphs and Ca/Ce coupling
│   │   │   ├── code_smells.py          # Smells detector (N+1 queries, God classes, broad exceptions)
│   │   │   ├── security.py             # AST security rules + Bandit/Ruff subprocess wrappers
│   │   │   └── analyzer_service.py     # Static analysis orchestrator & health scoring
│   │   │
│   │   ├── ml/
│   │   │   ├── feature_engineering.py  # 18-feature extraction vector
│   │   │   ├── predictor.py            # Risk predictor with SHAP explainability
│   │   │   ├── train.py                # Supervised model training pipeline
│   │   │   └── model_manager.py        # Model lifecycle and singleton manager
│   │   │
│   │   ├── scalability/
│   │   │   ├── analyzer.py             # Workload scaling simulator (100 - 100k requests)
│   │   │   ├── failure_paths.py        # Failure propagation graph generator
│   │   │   └── architecture.py         # Current vs Proposed Architecture generator
│   │   │
│   │   ├── reports/
│   │   │   ├── pdf_report.py           # Publication-quality ReportLab PDF generation
│   │   │   └── json_report.py          # Structured JSON report exporter
│   │   │
│   │   └── services/
│   │       ├── repository_service.py   # Safe ZIP extraction & file discovery
│   │       ├── analysis_service.py     # Complete analysis pipeline orchestrator
│   │       └── dataset_service.py      # Feature extraction from repos & reference dataset
│   │
│   ├── tests/                          # Complete automated test suite (15 test modules)
│   ├── demo_repos/                     # Realistic demo repos (E-commerce service, clean, broken syntax)
│   ├── datasets/                       # Reference training datasets
│   ├── models/                         # Serialized joblib models and metadata
│   ├── requirements.txt                # Backend dependencies
│   ├── pytest.ini                      # Pytest configuration
│   └── Dockerfile
│
├── frontend/
│   ├── src/
│   │   ├── components/                 # Reusable UI components (Navbar, Sidebar, SeverityBadge)
│   │   ├── pages/                      # Dashboard, CodeExplorer, Findings, FailureAnalysis, etc.
│   │   ├── services/api.ts             # Axios backend client
│   │   ├── types/index.ts              # TypeScript interfaces
│   │   ├── App.tsx                     # React Router configuration
│   │   ├── main.tsx
│   │   └── index.css                   # Tailwind CSS styling
│   ├── package.json
│   ├── vite.config.ts
│   ├── tsconfig.json
│   └── Dockerfile
│
├── scripts/
│   ├── collect_dataset.py              # Repository crawler & file list builder
│   ├── build_dataset.py                # Feature extraction CLI
│   └── train_model.py                  # Model training CLI
│
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## 🚀 Quickstart Guide

### Prerequisites
- Python 3.10+ (Tested on Python 3.12)
- Node.js 18+ (Tested on Node 24)
- npm 9+

### 1. Backend Setup

```bash
# Navigate to backend
cd backend

# Create and activate virtual environment
# Windows:
python -m venv .venv
.\.venv\Scripts\activate

# Linux / macOS:
# python3 -m venv .venv
# source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start FastAPI backend server
uvicorn app.main:app --reload --port 8000
```
Backend will start at: `http://127.0.0.1:8000`  
API Swagger Docs available at: `http://127.0.0.1:8000/docs`

### 2. Frontend Setup

```bash
# Navigate to frontend
cd frontend

# Install npm packages
npm install

# Start Vite development server
npm run dev
```
Frontend will start at: `http://localhost:5173`

---

## 🐳 Docker Deployment

To run both backend and frontend using Docker Compose:

```bash
docker-compose up --build
```
Access the application at `http://localhost:5173`.

---

## 🧪 Running Automated Tests

CodeLens includes a comprehensive Pytest suite covering all AST analysis, complexity formulas, coupling calculations, smell detections, ML predictions, failure path generations, zip slip guards, and API endpoints:

```bash
cd backend
.\.venv\Scripts\pytest -v tests/
```

Expected output:
```
tests/test_api_endpoints.py::test_health_check_endpoint PASSED                    [  4%]
tests/test_api_endpoints.py::test_analyze_demo_repository_endpoint PASSED          [  9%]
tests/test_ast_parser.py::test_ast_parser_basic_metrics PASSED                    [ 14%]
tests/test_ast_parser.py::test_ast_parser_detects_db_in_loop PASSED               [ 19%]
tests/test_ast_parser.py::test_ast_parser_syntax_error_resilience PASSED          [ 23%]
tests/test_code_smells.py::test_detect_db_in_loop_smell PASSED                    [ 28%]
tests/test_code_smells.py::test_detect_hardcoded_secret PASSED                    [ 33%]
tests/test_code_smells.py::test_detect_broad_exception PASSED                     [ 38%]
tests/test_complexity.py::test_complexity_calculation PASSED                      [ 42%]
tests/test_complexity.py::test_categorize_complexity PASSED                       [ 47%]
tests/test_dependencies.py::test_dependency_coupling PASSED                       [ 52%]
tests/test_failure_paths.py::test_failure_paths_generation PASSED                 [ 57%]
tests/test_failure_paths.py::test_scalability_simulation PASSED                   [ 61%]
tests/test_ml_predictor.py::test_baseline_predictor PASSED                        [ 66%]
tests/test_ml_predictor.py::test_ml_predictor_with_shap PASSED                    [ 71%]
tests/test_zip_security.py::test_zip_dot_dot_traversal_rejected PASSED            [ 76%]
tests/test_zip_security.py::test_zip_nested_traversal_rejected PASSED             [ 80%]
tests/test_zip_security.py::test_zip_absolute_unix_path_rejected PASSED          [ 85%]
tests/test_zip_security.py::test_zip_windows_drive_letter_rejected PASSED        [ 90%]
tests/test_zip_security.py::test_zip_windows_backslash_traversal_rejected PASSED [ 95%]
tests/test_zip_security.py::test_zip_valid_normal_and_nested_extraction PASSED   [100%]
============================== 21 passed in 4.85s ==============================
```

---

## 🤖 Dataset Generation & Model Training

### 1. Extract Dataset from a Repository
Extract an 18-feature dataset from any local Python repository:

```bash
python scripts/build_dataset.py --repo-path backend/demo_repos/demo_ecommerce_service --source-tag DEMO_REPO
```

### 2. Train Supervised Defect Predictor
Train Random Forest, Logistic Regression, or XGBoost on the reference dataset:

```bash
python scripts/train_model.py --model-type random_forest
```

Output includes held-out test metrics (Accuracy, Precision, Recall, F1, ROC-AUC, Confusion Matrix) and feature importances. Model artifacts are saved to `backend/models/`.

---

## 🔬 Research Methodology & Limitations

### 1. What is Directly Measured
- Source lines of code (LOC, LLOC, blank lines, comments)
- McCabe Cyclomatic Complexity (count of linearly independent execution paths)
- Halstead metrics (distinct & total operators and operands, volume, effort)
- Max block nesting depth
- Afferent ($Ca$) and Efferent ($Ce$) module dependencies
- Exact AST syntactic patterns (loops, calls, exception handlers, string queries)

### 2. What is Predicted (ML)
- **Defect-Risk Score (0.0 to 1.0)**: Probability that a component is defect-prone based on historical patterns in software engineering literature.
- **SHAP Feature Attribution**: Explains which specific metrics contributed positively or negatively to the risk score.
- *Terminology:* CodeLens uses `"predicted defect-risk score"` rather than claiming `"this code will fail"`.

### 3. What is Heuristic (Scalability Simulation)
- **Workload Scalability Projections**: Mathematical model scaling discrete operation counts ($O(N)$ query loops, repeated file reads) across 100 to 100,000 request volumes.
- *Notice:* This is a **static heuristic risk simulation**, not a physical live load test.

### 4. What Requires Human Review
- Architectural recommendations provide blueprints and trade-off rationales; human software architects must evaluate them against business velocity and infrastructure constraints.

---

## 📜 Academic Disclaimer

CodeLens provides static analysis, predictive risk assessment, and heuristic engineering guidance. Results should be reviewed by qualified developers and are not guarantees of future software failure. User code is analyzed statically and is never executed.


---

## 🚀 Installation & Setup

### 1. Clone the Repository
```bash
git clone https://github.com/srushtipatil08/CodeLens.git
cd CodeLens
```

### 2. Backend Setup
```bash
cd backend
python -m venv .venv
```

Activate the environment:

**Windows:**
```powershell
.venv\Scripts\activate
```

Install dependencies:
```bash
pip install -r requirements.txt
```

Start the backend:
```bash
uvicorn app.main:app --reload
```

### 3. Frontend Setup

Open a new terminal:
```bash
cd frontend
npm install
npm run dev
```

### 4. Access the Application

Open the frontend URL displayed in your terminal.

Backend API documentation:
`http://127.0.0.1:8000/docs`

