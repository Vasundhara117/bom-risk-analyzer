import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq(
    api_key=os.getenv("NEW_GROQ_API_KEY")
)


def generate_component_explanation(
    component,
    risk_result,
    recommendation
):

    prompt = f"""
You are an electronics supply-chain risk analyst.

Your job is ONLY to explain the supplied risk analysis.
Do NOT perform a new risk calculation.

========================
STRICT RULES
========================

1. The ML risk score is the authoritative overall risk score.
   Do not recalculate, modify, or question it.

2. The ML risk level is the authoritative risk level.
   Do not change it.

3. The four risk factors are completely separate:
   - obsolescence
   - supply
   - single_source
   - criticality

4. NEVER attribute one factor to another.

   Examples:
   - Do NOT say single-source status causes obsolescence risk.
   - Do NOT say criticality causes supply risk.
   - Do NOT say lack of a second source causes obsolescence.
   - Do NOT infer causes that are not explicitly provided.

5. Explain each factor ONLY using the information supplied
   in the Risk Analysis and Component data.

6. "Criticality" means the importance of the component to the
   system. High criticality does NOT automatically mean high
   overall risk.

7. Do not invent:
   - manufacturer history
   - market conditions
   - datasheet information
   - lifecycle announcements
   - technical behavior
   - electrical compatibility
   - mechanical compatibility
   - thermal compatibility
   - firmware compatibility

8. For substitute recommendations:
   - Use the recommendation exactly as supplied.
   - Do NOT change the compatibility percentage.
   - Do NOT call a candidate "verified".
   - Do NOT call specifications "identical".
   - "Potential Drop-in Candidate" must remain a candidate.
   - Engineering validation is still required.

9. Do not invent lead-time units.
   Use the supplied value as given.

10. The recommended engineering action must be consistent
    with the supplied risk level and recommendation.

========================
COMPONENT
========================

{component}

========================
RISK ANALYSIS
========================

{risk_result}

========================
ALTERNATIVE RECOMMENDATION
========================

{recommendation}

========================
OUTPUT FORMAT
========================

Generate exactly these three sections:

1. Risk Explanation

Briefly state:
- component
- ML risk score
- ML risk level

Do not recalculate the score.

2. Main Contributing Factors

List exactly these four factors:

- Obsolescence
- Supply
- Single Source
- Criticality

For each factor:
- state its supplied value
- briefly explain what the supplied data indicates
- do not connect it causally to another factor

3. Recommended Engineering Action

State the appropriate action based ONLY on the supplied
risk level, single-source-critical flag, and substitute
recommendation.

Mention engineering validation when a substitute is suggested.

Keep the response concise, factual, and technical.
"""


    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",

        messages=[
            {
                "role": "system",
                "content": (
                    "You are a strict electronics supply-chain "
                    "risk analysis assistant. "
                    "Never invent facts or causal relationships. "
                    "Use the supplied numerical risk analysis exactly."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],

        temperature=0.1
    )

    return response.choices[0].message.content