import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATASET_PATH = BASE_DIR / "data" / "component_master.csv"

if not DATASET_PATH.exists():
    raise FileNotFoundError(
        f"Component master file not found:\n{DATASET_PATH}"
    )

component_db = pd.read_csv(DATASET_PATH)

component_db.columns = (
    component_db.columns
    .str.strip()
    .str.lower()
)

component_db["part_number"] = (
    component_db["part_number"]
    .astype(str)
    .str.strip()
)


def find_best_substitute(component):

    specs = component.get("electrical_specs", {})

    target_part = str(
        component.get("part_number", "")
    ).strip()

    target_category = str(
        component.get("category", "")
    ).strip()

    target_package = str(
        component.get("package", "")
    ).strip()

    target_tolerance = str(
        specs.get("tolerance", "")
    ).strip()

    # ---------------------------------------------------------
    # Parse target electrical specifications
    # ---------------------------------------------------------

    try:
        target_voltage = float(
            str(specs.get("voltage", "0V"))
            .replace("V", "")
            .strip()
        )
    except (ValueError, TypeError):
        target_voltage = 0.0

    try:

        current_value = (
            str(specs.get("current", "0mA"))
            .strip()
            .upper()
        )

        if current_value.endswith("MA"):

            target_current = (
                float(
                    current_value.replace("MA", "")
                )
                / 1000
            )

        elif current_value.endswith("A"):

            target_current = float(
                current_value.replace("A", "")
            )

        else:

            target_current = float(
                current_value
            )

    except (ValueError, TypeError):

        target_current = 0.0

    target_group = ""

    target_match = component_db[
        component_db["part_number"].str.upper()
        == target_part.upper()
    ]

    if not target_match.empty:

        target_group = str(
            target_match.iloc[0]["substitute_group"]
        ).strip()

    candidates = component_db.copy()

    # Remove original component
    candidates = candidates[
        candidates["part_number"].str.upper()
        != target_part.upper()
    ]

    # Restrict to same substitute group
    if target_group:

        candidates = candidates[
            candidates["substitute_group"]
            .astype(str)
            .str.strip()
            .str.lower()
            == target_group.lower()
        ]

    print("\nDEBUG SUBSTITUTE GROUP:")
    print(target_group)

    print("DEBUG CANDIDATES:")
    print(
        candidates["part_number"].tolist()
    )

    ranked_alternatives = []

    for _, candidate in candidates.iterrows():

        reasons = []

        candidate_category = str(
            candidate["category"]
        ).strip()

        candidate_package = str(
            candidate["package"]
        ).strip()

        candidate_tolerance = str(
            candidate["tolerance"]
        ).strip()

        same_category = (
            candidate_category.lower()
            == target_category.lower()
        )

        package_match = (
            candidate_package.upper()
            == target_package.upper()
        )

        voltage_compatible = False
        voltage_similarity = 0.0

        try:

            candidate_voltage = float(
                candidate["voltage"]
            )

            if target_voltage > 0:

                voltage_difference = abs(
                    candidate_voltage
                    - target_voltage
                )

                voltage_similarity = (
                    1.0
                    if voltage_difference <= 0.5
                    else 0.0
                )

                voltage_compatible = (
                    voltage_difference <= 0.5
                )

        except (ValueError, TypeError):

            pass

        current_compatible = False
        current_similarity = 0.0

        try:

            candidate_current = float(
                candidate["current"]
            )

            if target_current > 0:

                current_difference = abs(
                    candidate_current
                    - target_current
                )

                current_similarity = (
                    1
                    / (
                        1
                        + (
                            current_difference
                            / target_current
                        )
                    )
                )

                current_compatible = (
                    current_difference
                    <= target_current * 0.10
                )

        except (ValueError, TypeError):

            pass

        same_tolerance = (
            candidate_tolerance
            == target_tolerance
        )

        electrical_points = 0
        electrical_total = 0

        if voltage_compatible:

            electrical_points += 1

        electrical_total += 1

        if current_compatible:

            electrical_points += 1

        electrical_total += 1

        if same_tolerance:

            electrical_points += 1

        electrical_total += 1

        if electrical_total > 0:

            electrical_score = (
                electrical_points
                / electrical_total
            )

        else:

            electrical_score = 0.0

        if package_match:

            physical_score = 1.0

            final_score = round(
                electrical_score * 100,
                1
            )

            if electrical_score >= 0.90:

                alternative_type = (
                    "Exact Drop-In"
                )

            else:

                alternative_type = (
                    "Minor Spec Adjustment Required"
                )

            reasons.append(
                f"Exact package match ({target_package})"
            )

        else:

            physical_score = 0.0

            final_score = min(
                round(
                    electrical_score * 100,
                    1
                ),
                50.0
            )

            alternative_type = (
                "Requires PCB Redesign"
            )

            reasons.append(
                f"Package mismatch "
                f"({target_package} vs "
                f"{candidate_package})"
            )

        if voltage_compatible:

            reasons.append(
                "Matching voltage"
            )

        if current_compatible:

            reasons.append(
                "Matching current"
            )

        if same_tolerance:

            reasons.append(
                "Matching tolerance"
            )

        if same_category:

            reasons.append(
                "Same category"
            )

        ranked_alternatives.append({

            "part_number":
                candidate["part_number"],

            "compatibility_percentage":
                final_score,

            "electrical_compatibility":
                round(
                    electrical_score * 100,
                    1
                ),

            "physical_compatibility":
                round(
                    physical_score * 100,
                    1
                ),

            "alternative_type":
                alternative_type,

            "reason":
                ", ".join(reasons),

            "why_recommended":
                ", ".join(reasons),

            "same_category":
                same_category,

            "same_package":
                package_match,

            "voltage_compatible":
                voltage_compatible,

            "current_compatible":
                current_compatible,

            "same_tolerance":
                same_tolerance,

            "engineering_validation_required":
                True
        })

    if not ranked_alternatives:

        return {

            "best_alternative":
                None,

            "compatibility_percentage":
                0,

            "alternative_type":
                "Architecture Pivot / Redesign Required",

            "reason":
                "No pin-compatible or functional alternative found.",

            "why_recommended":
                "No pin-compatible or functional alternative found.",

            "ranked_alternatives":
                [],

            "engineering_validation_required":
                True
        }

    ranked_alternatives.sort(
        key=lambda x: (
            x["compatibility_percentage"],
            x["same_package"],
            x["electrical_compatibility"]
        ),
        reverse=True
    )

    best_component = (
        ranked_alternatives[0]
    )

    return {

        "best_alternative":
            best_component[
                "part_number"
            ],

        "part_number":
            best_component[
                "part_number"
            ],

        "compatibility_percentage":
            best_component[
                "compatibility_percentage"
            ],

        "alternative_type":
            best_component[
                "alternative_type"
            ],

        "reason":
            best_component[
                "reason"
            ],

        "why_recommended":
            best_component[
                "why_recommended"
            ],

        "electrical_compatibility":
            best_component[
                "electrical_compatibility"
            ],

        "physical_compatibility":
            best_component[
                "physical_compatibility"
            ],

        "ranked_alternatives":
            ranked_alternatives,

        "engineering_validation_required":
            True
    }