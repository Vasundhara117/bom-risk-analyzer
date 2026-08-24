import joblib
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = (
    BASE_DIR
    / "training"
    / "risk_model.pkl"
)

if not MODEL_PATH.exists():
    raise FileNotFoundError(
        f"Risk model not found:\n{MODEL_PATH}"
    )

model = joblib.load(MODEL_PATH)


def parse_voltage(value):

    try:
        return float(
            str(value)
            .replace("V", "")
            .strip()
        )

    except (ValueError, TypeError):
        return 0.0


def parse_current(value):

    try:

        value = (
            str(value)
            .strip()
            .upper()
        )

        if value.endswith("MA"):
            return (
                float(
                    value.replace("MA", "")
                )
                / 1000
            )

        if value.endswith("A"):
            return float(
                value.replace("A", "")
            )

        return float(value)

    except (ValueError, TypeError):
        return 0.0

def get_risk_level(score):

    if score >= 70:
        return "High"

    elif score >= 40:
        return "Medium"

    return "Low"

def is_single_source_critical(component):

    second_source = component.get(
        "second_source",
        True
    )

    criticality = str(
        component.get(
            "criticality",
            ""
        )
    ).strip().lower()

    return (
        second_source is False
        and criticality == "high"
    )

def calculate_risk_indicators(component):

    lifecycle = str(
        component.get(
            "lifecycle",
            "Unknown"
        )
    ).strip().upper()

    if lifecycle == "EOL":

        obsolescence_status = "High"

    elif lifecycle == "NRND":

        obsolescence_status = "Elevated"

    elif lifecycle == "ACTIVE":

        obsolescence_status = "Low"

    else:

        obsolescence_status = "Unknown"

    try:

        lead_time = float(
            component.get(
                "lead_time",
                0
            )
        )

    except (ValueError, TypeError):

        lead_time = 0


    try:

        availability = float(
            component.get(
                "availability",
                0
            )
        )

    except (ValueError, TypeError):

        availability = 0


    if lead_time > 20:

        lead_time_status = "High"

    elif lead_time > 12:

        lead_time_status = "Elevated"

    else:

        lead_time_status = "Low"

    if availability < 5000:

        availability_status = "Low"

    elif availability < 15000:

        availability_status = "Moderate"

    else:

        availability_status = "Healthy"


    # Overall supply indicator

    if (
        lead_time_status == "High"
        or availability_status == "Low"
    ):

        supply_status = "High"

    elif (
        lead_time_status == "Elevated"
        or availability_status == "Moderate"
    ):

        supply_status = "Elevated"

    else:

        supply_status = "Low"

    second_source = component.get(
        "second_source",
        True
    )

    if second_source is False:

        single_source_status = "Single-source"

    else:

        single_source_status = "Multiple-source"


    criticality = str(
        component.get(
            "criticality",
            "Unknown"
        )
    ).strip().lower()

    if criticality == "high":

        criticality_status = "High"

    elif criticality == "medium":

        criticality_status = "Medium"

    elif criticality == "low":

        criticality_status = "Low"

    else:

        criticality_status = "Unknown"


    single_source_critical = (
        is_single_source_critical(
            component
        )
    )

    return {

        "obsolescence": {
            "value": lifecycle,
            "status": obsolescence_status
        },

        "supply": {
            "lead_time": lead_time,
            "availability": availability,
            "lead_time_status": lead_time_status,
            "availability_status": availability_status,
            "status": supply_status
        },

        "single_source": {
            "second_source": second_source,
            "status": single_source_status
        },

        "criticality": {
            "value": criticality_status,
            "status": criticality_status
        },

        "single_source_critical":
            single_source_critical
    }

def calculate_component_risk(component):

    specs = component.get(
        "electrical_specs",
        {}
    )

    voltage = parse_voltage(
        specs.get(
            "voltage",
            "0V"
        )
    )

    current = parse_current(
        specs.get(
            "current",
            "0mA"
        )
    )

    features = pd.DataFrame([{

        "category":
            component.get(
                "category",
                ""
            ),

        "package":
            component.get(
                "package",
                ""
            ),

        "voltage":
            voltage,

        "current":
            current,

        "criticality":
            component.get(
                "criticality",
                "Low"
            ),

        "second_source":
            component.get(
                "second_source",
                True
            ),

        "lifecycle":
            component.get(
                "lifecycle",
                "Active"
            ),

        "lead_time_weeks":
            component.get(
                "lead_time",
                0
            ),

        "availability":
            component.get(
                "availability",
                0
            )
    }])

    try:

        predicted_score = model.predict(
            features
        )[0]

        risk_score = round(
            float(predicted_score)
        )

    except Exception as e:

        print(
            "ML Prediction Error:",
            e
        )

        # Safe fallback

        risk_score = 50


    risk_score = max(
        0,
        min(
            100,
            risk_score
        )
    )


    risk_level = get_risk_level(
        risk_score
    )

    risk_indicators = calculate_risk_indicators(
        component
    )

    single_source_critical = (
        risk_indicators[
            "single_source_critical"
        ]
    )

    print("\nDEBUG COMPONENT:")
    print(component)

    print("\nDEBUG ML SCORE:")
    print(risk_score)

    print("\nDEBUG RISK LEVEL:")
    print(risk_level)

    print("\nDEBUG RISK INDICATORS:")
    print(risk_indicators)

    print("\nDEBUG SINGLE-SOURCE CRITICAL:")
    print(single_source_critical)

    return {

        "part_number":
            component.get(
                "part_number",
                "Unknown"
            ),

        "risk_score":
            risk_score,

        "risk_level":
            risk_level,

        # Independent evidence
        "risk_indicators":
            risk_indicators,

        "single_source_critical":
            single_source_critical,

        "engineering_validation_required":
            True
    }