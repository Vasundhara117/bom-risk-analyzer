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

    # Target component identity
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

    # Find substitute group
    target_group = ""

    target_match = component_db[
        component_db["part_number"].str.upper()
        == target_part.upper()
    ]

    if not target_match.empty:
        target_group = str(
            target_match.iloc[0]["substitute_group"]
        ).strip()
    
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
                float(current_value.replace("MA", ""))
                / 1000
            )

        elif current_value.endswith("A"):
            target_current = float(
                current_value.replace("A", "")
            )

        else:
            target_current = float(current_value)

    except (ValueError, TypeError):
        target_current = 0.0

    

    candidates = component_db.copy()

    candidates = candidates[
        candidates["part_number"].str.upper()
        != target_part.upper()
    ]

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
    print(candidates["part_number"].tolist())

    best_component = None
    best_score = -1

    for _, candidate in candidates.iterrows():

        similarity_scores = []
        reasons = []
        voltage_similarity = 0.0
        current_similarity = 0.0
        candidate_category = str(
            candidate["category"]
        ).strip()

        candidate_package = str(
            candidate["package"]
        ).strip()

        candidate_tolerance = str(
            candidate["tolerance"]
        ).strip()

        category_similarity = (
            1.0
            if candidate_category.lower()
            == target_category.lower()
            else 0.0
        )

        similarity_scores.append(category_similarity)

        if category_similarity == 1.0:
            reasons.append("Same category")

        package_similarity = (
            1.0
            if candidate_package.lower()
            == target_package.lower()
            else 0.0
        )

        similarity_scores.append(package_similarity)

        if package_similarity == 1.0:
            reasons.append("Same package")

        try:

            candidate_voltage = float(
                candidate["voltage"]
            )

            if target_voltage > 0:

                voltage_similarity = (
                    1
                    / (
                        1
                        + abs(
                            candidate_voltage
                            - target_voltage
                        )
                    )
                )

                similarity_scores.append(
                    voltage_similarity
                )

                if voltage_similarity == 1.0:
                    reasons.append(
                        "Matching voltage"
                    )

        except (ValueError, TypeError):
            pass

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
                        + current_difference
                        / target_current
                    )
                )

                similarity_scores.append(
                    current_similarity
                )

                if current_similarity == 1.0:
                    reasons.append(
                        "Matching current"
                    )

        except (ValueError, TypeError):
            pass

        tolerance_similarity = (
            1.0
            if candidate_tolerance
            == target_tolerance
            else 0.0
        )

        similarity_scores.append(
            tolerance_similarity
        )

        if tolerance_similarity == 1.0:
            reasons.append(
                "Matching tolerance"
            )

        if similarity_scores:

            similarity = (
                sum(similarity_scores)
                / len(similarity_scores)
            )

        else:

            similarity = 0.0

        score = round(
            similarity * 100,
            2
        )

        if score > best_score:

            best_score = score

            best_component = {

                "part_number":
                    candidate["part_number"],

                "score":
                    score,

                "reason":
                    ", ".join(reasons),

                "same_category":
                    category_similarity == 1.0,

                "same_package":
                    package_similarity == 1.0,

                "voltage_similarity":
                    voltage_similarity
                    if "voltage_similarity"
                    in locals()
                    else 0.0,

                "current_similarity":
                    current_similarity
                    if "current_similarity"
                    in locals()
                    else 0.0,

                "same_tolerance":
                    tolerance_similarity == 1.0
            }

    if best_component is None:

        return {

            "best_alternative":
                None,

            "compatibility_percentage":
                0,

            "alternative_type":
                "No Suitable Alternative",

            "reason":
                "No compatible substitute found.",

            "engineering_validation_required":
                True
        }


    potential_drop_in = (
        best_component.get("same_package", False)
        and best_component.get("voltage_compatible", False)
        and best_component.get("current_compatible", False)
        and best_component.get("same_tolerance", False)
        and best_score >= 90
    )

    if potential_drop_in:

        recommendation_type = (
            "Potential Drop-in Candidate"
        )

    elif best_score >= 70:

        recommendation_type = (
            "Minor Redesign Candidate"
        )

    elif best_score > 0:

        recommendation_type = (
            "Redesign Candidate"
        )

    else:

        recommendation_type = (
            "No Suitable Alternative"
        )

    
    return {

        "best_alternative":
            best_component[
                "part_number"
            ],

        "compatibility_percentage":
            best_score,

        "alternative_type":
            recommendation_type,

        "reason":
            best_component[
                "reason"
            ],

        "engineering_validation_required":
            True
    }