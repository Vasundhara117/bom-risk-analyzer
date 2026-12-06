def analyze_supply_disruption(component, alternatives):
    """
    Analyze the potential impact if a BOM component becomes unavailable.

    This is a decision-support feature.
    It does NOT modify the existing BOM risk score.
    """

    part_number = str(
        component.get("part_number", "Unknown")
    ).strip()

    criticality = str(
        component.get("criticality", "Unknown")
    ).strip().lower()

    second_source = component.get(
        "second_source",
        True
    )

    # --------------------------------------------------------
    # Normalize alternatives
    # --------------------------------------------------------

    if alternatives is None:
        alternatives = []

    # --------------------------------------------------------
    # Determine supply dependency
    # --------------------------------------------------------

    single_source = (
        second_source is False
    )

    has_alternatives = (
        len(alternatives) > 0
    )

    # --------------------------------------------------------
    # Determine disruption impact
    # --------------------------------------------------------

    reasons = []

    if criticality == "high":
        reasons.append(
            "High component criticality"
        )

    if single_source:
        reasons.append(
            "Single-source dependency"
        )

    if not has_alternatives:
        reasons.append(
            "No alternative component identified"
        )

    # HIGH IMPACT
    if (
        criticality == "high"
        and single_source
        and not has_alternatives
    ):

        impact = "High"

        recommended_action = (
            "Qualify an alternative source "
            "or redesign the affected portion "
            "of the BOM."
        )

    # MEDIUM IMPACT
    elif (
        (
            criticality == "high"
            and single_source
        )
        or
        (
            criticality == "high"
            and has_alternatives
        )
        or
        (
            criticality == "medium"
            and single_source
        )
    ):

        impact = "Medium"

        if has_alternatives:

            recommended_action = (
                "Evaluate and qualify the identified "
                "alternative component."
            )

        else:

            recommended_action = (
                "Identify and qualify an alternative "
                "component or supplier."
            )

    # LOW IMPACT
    else:

        impact = "Low"

        recommended_action = (
            "Continue monitoring component "
            "availability and sourcing."
        )

    # --------------------------------------------------------
    # Return analysis
    # --------------------------------------------------------

    return {

        "component":
            part_number,

        "impact":
            impact,

        "reason":
            reasons,

        "alternatives":
            alternatives,

        "recommended_action":
            recommended_action,

        "engineering_validation_required":
            True
    }

if __name__ == "__main__":

    test_component = {
        "part_number": "STM32F103C8",
        "criticality": "High",
        "second_source": False
    }

    test_alternatives = [
        {
            "part_number": "STM32F103CBT6",
            "compatibility_percentage": 100
        },
        {
            "part_number": "GD32F103CBT6",
            "compatibility_percentage": 100
        }
    ]

    result = analyze_supply_disruption(
        test_component,
        test_alternatives
    )

    print("\nSUPPLY DISRUPTION TEST")
    print(result)