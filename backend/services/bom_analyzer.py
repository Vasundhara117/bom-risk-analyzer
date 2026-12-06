from services.bom_parser import parse_bom
from services.enricher import enrich_bom
from services.analyzer import analyze_component
from services.disruption_analyzer import analyze_supply_disruption


def generate_action(
    component,
    risk_analysis,
    recommendation
):

    risk_score = risk_analysis.get(
        "risk_score",
        0
    )

    risk_level = str(
        risk_analysis.get(
            "risk_level",
            "Low"
        )
    ).upper()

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

    alternative_type = str(
        recommendation.get(
            "alternative_type",
            "No Suitable Alternative"
        )
    )

    alternative = recommendation.get(
        "part_number"
    )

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

    elif risk_level == "HIGH":

        priority = "High"

        if alternative_type == "Potential Drop-in Candidate":

            action = (
                "Prioritize engineering validation of the "
                "recommended potential drop-in candidate. "
                "Compatibility has not been verified."
            )

        elif alternative_type == "Minor Redesign Candidate":

            action = (
                "Evaluate the recommended substitute and "
                "assess required PCB or system modifications."
            )

        elif alternative_type == "Redesign Candidate":

            action = (
                "Initiate redesign assessment and evaluate "
                "additional substitute candidates."
            )

        else:

            action = (
                "Investigate alternate sourcing and "
                "identify additional substitute candidates."
            )

    elif risk_level == "MEDIUM":

        priority = "Medium"

        action = (
            "Monitor lifecycle and supply conditions "
            "and prepare an alternate sourcing strategy."
        )

    else:

        priority = "Low"

        action = (
            "Continue monitoring the component. "
            "No immediate redesign action is required."
        )

    print("\nDEBUG ACTION:")
    print("Risk score:", risk_score)
    print("Risk level:", risk_level)
    print("Priority:", priority)
    print("Action:", action)

    return {
        "priority": priority,
        "recommended_action": action,
        "single_source_critical":
            single_source_critical,
        "engineering_validation_required": True
    }


def analyze_bom(bom_file):

    parsed_bom = parse_bom(
        bom_file
    )

    enriched_bom = enrich_bom(
        parsed_bom["components"]
    )

    results = []

    for component in enriched_bom["components"]:

        result = analyze_component(
            component
        )

        risk_analysis = result.get(
            "risk_analysis",
            {}
        )

        recommendation = result.get(
            "substitute_recommendation",
            {}
        )

        alternatives = []

        best_alternative = recommendation.get(
            "part_number"
        )

        compatibility = recommendation.get(
            "compatibility_percentage",
            0
        )

        if best_alternative:

            alternatives.append({
                "part_number":
                    best_alternative,

                "compatibility_percentage":
                    compatibility
            })

        disruption_analysis = analyze_supply_disruption(
            component,
            alternatives
        )

        result[
            "supply_disruption"
        ] = disruption_analysis

        action_details = generate_action(
            component=component,
            risk_analysis=risk_analysis,
            recommendation=recommendation
        )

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

    risk_priority = {
        "HIGH": 3,
        "MEDIUM": 2,
        "LOW": 1
    }

    results = sorted(
        results,
        key=lambda x: risk_priority.get(
            str(
                x.get("risk_analysis", {}).get(
                    "risk_level",
                    "LOW"
                )
            ).upper(),
            0
        ),
        reverse=True
    )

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