from services.bom_parser import parse_bom
from services.enricher import enrich_bom
from services.analyzer import analyze_component


# ============================================================
# ACTION GENERATOR
# ============================================================

def generate_action(
    component,
    risk_analysis,
    recommendation
):

    risk_score = risk_analysis.get(
        "score",
        0
    )

    risk_level = str(
        risk_analysis.get(
            "level",
            "Low"
        )
    ).upper()

    # --------------------------------------------------------
    # SINGLE-SOURCE CRITICAL
    # --------------------------------------------------------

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

    single_source_critical = (
        second_source is False
        and criticality == "high"
    )

    # --------------------------------------------------------
    # SUBSTITUTE INFORMATION
    # --------------------------------------------------------

    alternative_type = str(
        recommendation.get(
            "alternative_type",
            "No Suitable Alternative"
        )
    )

    alternative = recommendation.get(
        "part_number"
    )

    # --------------------------------------------------------
    # CRITICAL
    # --------------------------------------------------------

    if (
        single_source_critical
        and risk_level == "HIGH"
    ):

        priority = "Critical"

        if alternative:

            action = (
                "Immediately validate the recommended "
                "substitute because this is a high-criticality "
                "single-source component."
            )

        else:

            action = (
                "Immediately identify alternate sourcing "
                "or begin redesign assessment because this "
                "is a high-criticality single-source component."
            )

    # --------------------------------------------------------
    # HIGH
    # --------------------------------------------------------

    elif risk_level == "HIGH":

        priority = "High"

        if alternative_type == "Exact Drop-in":

            action = (
                "Prioritize engineering validation of the "
                "recommended exact drop-in substitute."
            )

        elif alternative_type == "Minor Redesign":

            action = (
                "Evaluate the recommended substitute and "
                "assess required PCB or system modifications."
            )

        elif alternative_type == "Requires Redesign":

            action = (
                "Initiate redesign assessment and evaluate "
                "additional substitute candidates."
            )

        else:

            action = (
                "Investigate alternate sourcing and "
                "identify additional substitute candidates."
            )

    # --------------------------------------------------------
    # MEDIUM
    # --------------------------------------------------------

    elif risk_level == "MEDIUM":

        priority = "Medium"

        action = (
            "Monitor lifecycle and supply conditions "
            "and prepare an alternate sourcing strategy."
        )

    # --------------------------------------------------------
    # LOW
    # --------------------------------------------------------

    else:

        priority = "Low"

        action = (
            "Continue monitoring the component. "
            "No immediate redesign action is required."
        )

    return {
        "priority": priority,
        "recommended_action": action,
        "single_source_critical":
            single_source_critical,
        "engineering_validation_required": True
    }


# ============================================================
# MAIN BOM ANALYSIS
# ============================================================

def analyze_bom(bom_file):

    # --------------------------------------------------------
    # 1. Parse user's BOM
    # --------------------------------------------------------

    parsed_bom = parse_bom(
        bom_file
    )

    # --------------------------------------------------------
    # 2. Enrich parsed components
    # --------------------------------------------------------

    enriched_bom = enrich_bom(
        parsed_bom["components"]
    )

    # --------------------------------------------------------
    # 3. Analyze every enriched component
    # --------------------------------------------------------

    results = []

    for component in enriched_bom["components"]:

        result = analyze_component(
            component
        )

        # ----------------------------------------------------
        # Extract existing analysis results
        # ----------------------------------------------------

        risk_analysis = result.get(
            "risk_analysis",
            {}
        )

        recommendation = result.get(
            "substitute_recommendation",
            {}
        )

        # ----------------------------------------------------
        # Generate action / priority
        # ----------------------------------------------------

        action_details = generate_action(
            component=component,

            risk_analysis=risk_analysis,

            recommendation=recommendation
        )

        # ----------------------------------------------------
        # Add PS05 requirements to result
        # ----------------------------------------------------

        result[
            "single_source_critical"
        ] = action_details[
            "single_source_critical"
        ]

        result[
            "priority"
        ] = action_details[
            "priority"
        ]

        result[
            "recommended_action"
        ] = action_details[
            "recommended_action"
        ]

        result[
            "engineering_validation_required"
        ] = action_details[
            "engineering_validation_required"
        ]

        results.append(
            result
        )

    # --------------------------------------------------------
    # 4. Highest risk first
    # --------------------------------------------------------

    results = sorted(
        results,

        key=lambda x:
            x[
                "risk_analysis"
            ].get(
                "score",
                0
            ),

        reverse=True
    )

    # --------------------------------------------------------
    # 5. Return final analysis
    # --------------------------------------------------------

    return {

        "total_components":
            len(results),

        "risk_ranked_components":
            results,

        "engineering_validation_notice": (
            "Substitute recommendations are advisory. "
            "Electrical, mechanical, thermal, firmware "
            "and PCB compatibility must be validated by "
            "qualified engineering personnel before "
            "implementation."
        )
    }


# ============================================================
# LOCAL TEST
# ============================================================

if __name__ == "__main__":

    result = analyze_bom(
        "data/sample_bom.csv"
    )

    import json

    print(
        json.dumps(
            result,
            indent=2,
            ensure_ascii=False
        )
    )