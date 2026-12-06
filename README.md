# BOM Risk Analyzer

A machine learning-powered application that analyzes electronic Bill of Materials (BOM) data, identifies potential component risks, and provides recommendations to support better sourcing decisions.

## Overview

The BOM Risk Analyzer helps users evaluate risks associated with electronic components in a Bill of Materials. It combines component data enrichment, machine learning-based risk scoring, rule-based indicators, and AI-generated explanations to make risk assessment easier to understand.

Users can upload a BOM CSV file and view component-level risk assessments through an interactive dashboard.

## Features

- **BOM Upload and Validation:** Upload CSV files containing component information.
- **Component Enrichment:** Enrich component records using the available component master dataset.
- **ML-Based Risk Scoring:** Use a trained Random Forest model to estimate component risk.
- **Risk Indicators:** Examine factors such as obsolescence, supply availability, single sourcing, and component criticality.
- **Substitute Recommendations:** Identify potential alternative components based on available component attributes.
- **AI-Generated Explanations:** Generate natural-language explanations of risk assessments using the Groq API.
- **Interactive Dashboard:** Explore risk summaries, component-level results, and recommendations.
- **Export:** Export analysis results for further review.

## Screenshots

### 1. Main Dashboard

Overview of the BOM analysis, including component counts and risk distribution.

![Main Dashboard](assests/dashboard.png)

### 2. Component Risk Analysis

View individual component risk scores and the indicators contributing to the assessment.

![Component Risk Analysis](assests/risk-analysis.png)

### 3. Substitute Recommendations

Explore potential alternatives for components based on their available attributes.

![Substitute Recommendations](assests/recommendations.png)

### 4. AI-Generated Explanation

Understand component risks through explanations generated using the Groq API.

![AI-Generated Explanation](assests/ai-explanation.png)

### 5. Export Results

Export the analysis results for further inspection and reporting.

![Export Results](assests/export.png)

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Backend API | FastAPI |
| Frontend Dashboard | Streamlit |
| Machine Learning | Scikit-learn |
| Data Processing | Pandas |
| AI Explanations | Groq API |
| Server | Uvicorn |

## Architecture

```text
             User
              |
              v
       Streamlit Dashboard
              |
              v
          FastAPI
              |
              v
        BOM Processing
              |
       +------+------+
       |             |
       v             v
 Component        Component
  Parsing         Enrichment
       |             |
       +------+------+
              |
              v
        Risk Analysis
              |
       +------+------+
       |             |
       v             v
   ML Risk       Rule-Based
   Scoring       Indicators
       |             |
       +------+------+
              |
              v
     Substitute Recommendations
              |
              v
      AI-Generated Explanation
              |
              v
       Analysis Results
```

## Project Structure

```text
BOM-Risk-Analyzer/
│
├── backend/
│   ├── services/
│   │   ├── bom_parser.py
│   │   ├── enricher.py
│   │   ├── risk_engine.py
│   │   ├── recommender.py
│   │   ├── llm_service.py
│   │   └── bom_analyzer.py
│   │
│   ├── training/
│   │   └── train_model.py
│   │
│   ├── data/
│   │   └── component_master.csv
│   │
│   ├── app.py
│   └── requirements.txt
│
├── frontend/
│   └── app.py
│
├── assets/
│   ├── dashboard.png
│   ├── risk-analysis.png
│   ├── recommendations.png
│   ├── ai-explanation.png
│   └── export.png
│
└── README.md
```

## How It Works

1. The user uploads a BOM CSV file through the dashboard.
2. The backend parses and validates the uploaded component records.
3. Component information is enriched using the available component master dataset.
4. The trained Random Forest model generates component risk scores.
5. Rule-based indicators provide additional information about potential risk factors.
6. The recommender identifies possible substitute components.
7. The Groq API generates explanations based on the analysis results.
8. The dashboard displays the results and allows users to export them.

## API

The backend exposes an analysis endpoint:

| Method | Endpoint | Description |
|---|---|---|
| POST | `/analyze` | Upload and analyze a BOM CSV file |

## Getting Started

### Prerequisites

- Python installed
- Git
- Groq API key

### 1. Clone the repository

```bash
git clone https://github.com/Vasundhara117/bom-risk-analyzer.git
cd bom-risk-analyzer
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

**Windows**
```bash
venv\Scripts\activate
```

**Linux/macOS**
```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r backend/requirements.txt
```

Install any additional dependencies listed by the project if they are not included in the requirements file.

### 4. Configure environment variables

Create a `.env` file and add your Groq API key using the environment variable name expected by the application.

```env
GROQ_API_KEY=your_api_key_here
```

Do not commit your API key or `.env` file.

### 5. Run the backend

```bash
uvicorn backend.app:app --reload
```

### 6. Run the dashboard

In another terminal:

```bash
streamlit run frontend/app.py
```

Open the local URL displayed by Streamlit in your browser.

## Current Limitations

- Component enrichment depends on the component master dataset available in the repository.
- Components absent from the dataset may not be successfully enriched.
- Substitute recommendations are based on available component attributes and should not be treated as verified drop-in replacements.
- Risk scores depend on the training data and model assumptions.
- AI-generated explanations are informational and should be reviewed rather than treated as independently verified engineering advice.

## Future Improvements

- Expand the component master dataset.
- Improve model evaluation and risk prediction.
- Incorporate external component lifecycle and supply-chain data.
- Improve substitute compatibility checks.
- Add more comprehensive testing and validation.

## Author

**Vasundhara**

GitHub: [@Vasundhara117](https://github.com/Vasundhara117)
