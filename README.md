# Smart Campus AI Decision Support and Automation System (CampusAI)

**National University of Computing & Emerging Sciences**  
**AL2002 – Artificial Intelligence – Lab (Fall 2026)**  
**Capstone Project**

---

## 1. Overview
CampusAI is a unified, intelligent decision support and automation system for a university campus. It integrates classical AI (Search, Logic / FOL, CSP) with modern AI (Artificial Neural Networks: Perceptron & MLP) into a unified smart service desk.

Structured user requests are received, validated and normalized in the Preprocessing module, routed by the Request Router across dedicated AI pipelines, processed by the appropriate AI modules, and aggregated into an explainable response in the Final Response Layer.

---

## 2. Architecture & Modules
- **Module 1: Input & Preprocessing** — Cleans, validates, and standardizes incoming requests; builds ANN feature vectors.
- **Module 2: Request Router** — Declarative control-flow brain selecting the module pipeline according to `request_type`.
- **Module 3: ANN Priority Module** — Perceptron binary baseline and MLP (7-4-3-4) multiclass urgency/priority predictor. (Advisory only; never grants permissions).
- **Module 4: Logic / Knowledge Base** — First-Order Logic (Horn-clause forward/backward chaining) gatekeeper for eligibility and role-based permissions.
- **Module 5: CSP Scheduler** — Constraint Satisfaction Problem solver (MRV, LCV, forward checking) allocating conflict-free slots and rooms.
- **Module 6: Search & Navigation** — Campus route navigation using BFS (unweighted), A* (weighted with admissible scaled Euclidean heuristic), and UCS (fallback).
- **Module 7: Final Response Layer** — Coherent aggregation of executed module outputs with natural language summaries and proof explanations.

---

## 3. Technology Stack
- **Backend:** Python 3.11+, FastAPI, Pydantic v2, NumPy, Pandas, Scikit-learn, Pytest.
- **Frontend:** React 18, Vite, Tailwind CSS, Lucide icons, Recharts, Leaflet.

---

## 4. Branch & Contribution Rules
- `main`: Production/demo branch. Must always remain working and testable.
- `develop`: Integration branch.
- Feature branches follow: `feat/<module>-<feature>` (e.g., `feat/search-astar`).

