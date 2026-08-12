import joblib
import pandas as pd
from pathlib import Path


# ============================================================
# MODEL CONFIGURATION
# ============================================================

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


# ============================================================
# VALUE PARSERS
# ============================================================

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


# ============================================================
# RISK LEVEL
# ============================================================

def get_risk_level(score):

    if score >= 70:
        return "High"

    elif score >= 40:
        return "Medium"

    return "Low"


# ============================================================
# SINGLE-SOURCE CRITICAL CHECK
# ============================================================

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


# ============================================================
# ACTION GENERATOR
# ============================================================

def generate_action(
    component,
    risk_level,
    risk_score,
    recommendation
):

    single_source_critical = (
        is_single_source_critical(
            component
        )
    )

    alternative_type = str(
        recommendation.get(
            "alternative_type",
            "No Suitable Alternative"
        )
    )

    # --------------------------------------------------------
    # CRITICAL PRIORITY
    # --------------------------------------------------------

    if (
        single_source_critical
        and risk_level == "High"
    ):

        return {
            "priority": "Critical",

            "action": (
                "Immediately validate an alternate "
                "source or substitute component. "
                "This component is both high-criticality "
                "and single-source."
            )
        }

    # --------------------------------------------------------
    # HIGH RISK
    # --------------------------------------------------------

    if risk_level == "High":

        if alternative_type == "Exact Drop-in":

            action = (
                "Prioritize engineering validation of "
                "the recommended exact drop-in substitute."
            )

        elif alternative_type == "Minor Redesign":

            action = (
                "Begin engineering evaluation of the "
                "recommended substitute and assess the "
                "required PCB or system changes."
            )

        else:

            action = (
                "Initiate redesign assessment and "
                "evaluate additional substitute candidates."
            )

        return {
            "priority": "High",
            "action": action
        }

    # --------------------------------------------------------
    # MEDIUM RISK
    # --------------------------------------------------------

    if risk_level == "Medium":

        return {
            "priority": "Medium",

            "action": (
                "Monitor lifecycle and supply conditions "
                "and prepare an alternate sourcing strategy."
            )
        }

    # --------------------------------------------------------
    # LOW RISK
    # --------------------------------------------------------

    return {
        "priority": "Low",

        "action": (
            "Continue monitoring the component. "
            "No immediate redesign action is required."
        )
    }


# ============================================================
# MAIN RISK CALCULATION
# ============================================================

def calculate_component_risk(component):

    specs = component.get(
        "electrical_specs",
        {}
    )

    # --------------------------------------------------------
    # Parse electrical specifications
    # --------------------------------------------------------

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

    # --------------------------------------------------------
    # Prepare ML features
    # --------------------------------------------------------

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

    # --------------------------------------------------------
    # ML Prediction
    # --------------------------------------------------------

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

    # Keep score between 0 and 100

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

    # ========================================================
    # RISK FACTOR BREAKDOWN
    # ========================================================
    # ========================================================
    # RISK FACTOR BREAKDOWN
    # ========================================================
    #
    # These are first calculated as raw risk indicators.
    # They are then normalized to the ML-predicted score
    # so that the displayed contributions add up exactly
    # to the final ML score.
    #

    raw_factors = {

        "obsolescence": 0,

        "supply": 0,

        "single_source": 0,

        "criticality": 0
    }

    # --------------------------------------------------------
    # Obsolescence indicator
    # --------------------------------------------------------

    lifecycle = str(
        component.get(
            "lifecycle",
            ""
        )
    ).upper()

    if lifecycle == "EOL":

        raw_factors[
            "obsolescence"
        ] = 60

    elif lifecycle == "NRND":

        raw_factors[
            "obsolescence"
        ] = 35

    elif lifecycle == "ACTIVE":

        raw_factors[
            "obsolescence"
        ] = 5

    # --------------------------------------------------------
    # Supply risk indicator
    # --------------------------------------------------------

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

        raw_factors[
            "supply"
        ] += 20

    elif lead_time > 12:

        raw_factors[
            "supply"
        ] += 10

    if availability < 5000:

        raw_factors[
            "supply"
        ] += 20

    elif availability < 15000:

        raw_factors[
            "supply"
        ] += 10

    # --------------------------------------------------------
    # Single-source risk indicator
    # --------------------------------------------------------

    if component.get(
        "second_source"
    ) is False:

        raw_factors[
            "single_source"
        ] = 10

    # --------------------------------------------------------
    # Criticality indicator
    # --------------------------------------------------------

    criticality = str(
        component.get(
            "criticality",
            ""
        )
    ).strip().lower()

    if criticality == "high":

        raw_factors[
            "criticality"
        ] = 15

    elif criticality == "medium":

        raw_factors[
            "criticality"
        ] = 8

    # ========================================================
    # NORMALIZE FACTORS TO ML SCORE
    # ========================================================

    raw_total = sum(
        raw_factors.values()
    )

    if raw_total > 0:

        breakdown = {

            key: round(
                (
                    value
                    / raw_total
                )
                * risk_score
            )

            for key, value
            in raw_factors.items()
        }

        # ----------------------------------------------------
        # Correct rounding difference
        # ----------------------------------------------------

        difference = (
            risk_score
            - sum(
                breakdown.values()
            )
        )

        if difference != 0:

            largest_factor = max(
                breakdown,
                key=breakdown.get
            )

            breakdown[
                largest_factor
            ] += difference

    else:

        breakdown = {

            key: 0

            for key
            in raw_factors
        }
        # ========================================================
    # SINGLE-SOURCE CRITICAL
    # ========================================================

    single_source_critical = (
        is_single_source_critical(component)
    )

    # ========================================================
    # DEBUG
    # ========================================================

    print("\nDEBUG COMPONENT:")
    print(component)

    print("\nDEBUG ML SCORE:")
    print(risk_score)

    print("\nDEBUG RISK LEVEL:")
    print(risk_level)

    print("\nDEBUG RAW FACTORS:")
    print(raw_factors)

    print("\nDEBUG NORMALIZED BREAKDOWN:")
    print(breakdown)

    print("\nDEBUG SINGLE-SOURCE CRITICAL:")
    print(single_source_critical)

    # ========================================================
    # RETURN RESULT
    # ========================================================

    return {
        "part_number": component.get(
            "part_number",
            "Unknown"
        ),

        "risk_score": risk_score,

        "risk_level": risk_level,

        "risk_breakdown": breakdown,

        "single_source_critical":
            single_source_critical,

        "engineering_validation_required":
            True
    }

    