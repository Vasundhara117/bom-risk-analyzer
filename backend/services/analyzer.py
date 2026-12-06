from services.risk_engine import calculate_component_risk
from services.recommender import find_best_substitute
from services.llm_service import generate_component_explanation


def analyze_component(component):

    # 1. Calculate ML-based risk
    risk_result = calculate_component_risk(component)

    # 2. Find the best substitute candidate
    recommendation = find_best_substitute(component)

    # 3. Generate AI explanation using Groq
    explanation = generate_component_explanation(
        component,
        risk_result,
        recommendation
    )

    # 4. Combine all results
    return {
        "component": {
            "part_number": component.get("part_number"),
            "category": component.get("category"),
            "criticality": component.get("criticality")
        },

        "risk_analysis": {
    "score": risk_result.get("risk_score"),
    "level": risk_result.get("risk_level"),
    "indicators": risk_result.get("risk_indicators"),
    "single_source_critical": risk_result.get(
        "single_source_critical"
    )
},

        "substitute_recommendation": {
            "part_number": recommendation.get(
                "best_alternative"
            ),
            "compatibility_percentage": recommendation.get(
                "compatibility_percentage"
            ),
            "alternative_type": recommendation.get(
                "alternative_type"
            ),
            "reason": recommendation.get(
                "reason"
            )
        },

        "ai_explanation": explanation
    }