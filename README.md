# BOM Risk Analyzer

An AI-assisted tool for analyzing electronic Bills of Materials (BOMs), identifying component risks, and helping users make more informed sourcing decisions.

BOM Risk Analyzer processes component data, evaluates potential supply-chain and lifecycle risks, and presents actionable insights through an interactive dashboard. It combines machine learning, rule-based analysis, component metadata, and LLM-generated explanations to make BOM risk assessment easier to understand.

## Overview

Electronic products depend on multiple components, and disruptions such as component obsolescence, limited availability, or single-source dependency can affect procurement and production.

BOM Risk Analyzer helps address this by allowing users to upload a component BOM and receive a structured analysis of potential risks.

The application provides:
- Component-level risk scoring and classification.
- Identification of obsolescence, supply, single-source, and criticality risks.
- Component metadata enrichment.
- Potential substitute component recommendations.
- AI-generated explanations of risk findings.
- Interactive visualizations and downloadable analysis reports.

## Features

### 1. BOM Upload and Validation
- Accepts BOM data in CSV format.
- Validates required component information.
- Normalizes component records before analysis.
- Checks quantity values and required fields.

### 2. Component Enrichment
Enriches uploaded component records using a component master dataset.

The enrichment process provides additional information such as:
- Component category and package.
- Manufacturer and lifecycle information.
- Lead time and availability.
- Criticality and sourcing information.
- Relevant electrical specifications.

### 3. Machine Learning-Based Risk Analysis
Uses a trained Random Forest regression pipeline to estimate component risk.

The analysis combines model predictions with additional risk indicators, including:
- **Obsolescence risk:** Potential lifecycle-related concerns.
- **Supply risk:** Potential availability and procurement concerns.
- **Single-source risk:** Dependence on a limited sourcing option.
- **Criticality risk:** The importance of a component to the overall BOM.

Components are assigned risk scores and risk levels to help prioritize attention.

### 4. Substitute Component Recommendations
Identifies potential alternative components using component grouping and specification similarity.

The recommendation process considers attributes such as:
- Component category.
- Package.
- Voltage.
- Current.
- Tolerance.

Recommendations are intended as candidates for further evaluation, not verified drop-in replacements.

### 5. AI-Generated Risk Explanations
Integrates the Groq API to generate natural-language explanations of analysis results.

The LLM layer helps users understand why a component may have been flagged and what factors contributed to its risk assessment.

It is designed to explain existing analysis results rather than independently determine or modify risk scores.

### 6. Interactive Dashboard
A Streamlit dashboard presents the analysis through:
- Overall risk metrics.
- Component risk rankings.
- Risk distribution visualizations.
- Component-level details.
- Substitute recommendations.
- AI-generated explanations.
- CSV and JSON exports.

## Technology Stack

| Area | Technologies |
|---|---|
| Backend API | Python, FastAPI |
| Dashboard | Streamlit |
| Machine Learning | Scikit-learn, Random Forest |
| Data Processing | Pandas |
| AI Explanations | Groq API |
| Data Input | CSV |
| API Server | Uvicorn |

## System Architecture

The application follows a modular analysis pipeline:

```text
             CSV BOM Upload
                    |
                    v
           BOM Parsing & Validation
                    |
                    v
           Component Data Enrichment
                    |
                    v
             Risk Analysis
             /          \
            v            v
      ML Prediction   Risk Indicators
             \          /
                    |
                    v
          Risk Classification
                    |
             +------+------+
             |             |
             v             v
      Substitute       AI-Generated
     Recommendations   Explanations
             |             |
             +------+------+
                    |
                    v
           Streamlit Dashboard
                    |
                    v
           Export Analysis Results
```

## Project Structure

```text
bom-risk-analyzer/
│
├── backend/
│   ├── app.py
│   ├── data/
│   │   └── component_master.csv
│   ├── services/
│   │   ├── bom_parser.py
│   │   ├── enricher.py
│   │   ├── risk_engine.py
│   │   ├── recommender.py
│   │   ├── llm_service.py
│   │   └── bom_analyzer.py
│   └── training/
│       ├── train_model.py
│       └── risk_model.pkl
│
├── frontend/
│   └── app.py
│
└── README.md
```

## How the Analysis Works

1. The user uploads a CSV containing electronic component information.
2. The parser validates and normalizes the uploaded data.
3. The enrichment service supplements component records using the component master dataset.
4. The risk engine evaluates components using the trained machine learning model and additional risk indicators.
5. The recommender searches for potential alternatives based on component attributes.
6. The LLM service generates explanations for the analysis.
7. Results are displayed in the Streamlit dashboard and can be exported.

## API

The FastAPI backend exposes an analysis endpoint:

| Method | Endpoint | Description |
|---|---|---|
| POST | `/analyze` | Accepts a CSV BOM file and returns its analysis. |

The endpoint accepts a file upload using multipart form data.

## Running the Project

### Prerequisites

- Python 3.10 or later (verify the project's supported version).
- pip.
- A Groq API key for AI-generated explanations.

### Setup

Clone the repository:

```bash
git clone https://github.com/Vasundhara117/bom-risk-analyzer.git
cd bom-risk-analyzer
```

Install the dependencies listed in the project's requirements file:

```bash
pip install -r backend/requirements.txt
```

Configure the Groq API key using the environment variable expected by the LLM service.

### Start the Backend

```bash
uvicorn backend.app:app --reload
```

### Start the Dashboard

In a separate terminal:

```bash
streamlit run frontend/app.py
```

*Note: Verify the dependency file, environment variable name, and startup commands against the current project setup before using these instructions.*

## Limitations

- Risk estimates depend on the quality and coverage of the available component data and training dataset.
- Component enrichment is limited to the information available in the component master dataset.
- Substitute recommendations are based on specification similarity and require engineering verification.
- LLM-generated explanations should be treated as supporting information, not authoritative procurement or engineering decisions.
- The project is designed for electronic component BOM analysis; it does not currently perform software SBOM or dependency vulnerability analysis.

## Future Improvements

- Integrate external component lifecycle and availability data.
- Expand the component dataset and improve model evaluation.
- Improve substitute compatibility checks.
- Add automated tests for parsing, risk analysis, and recommendation logic.
- Introduce more comprehensive reporting and analysis history.

## Author

**Vasundhara**

GitHub: [@Vasundhara117](https://github.com/Vasundhara117)

