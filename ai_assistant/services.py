import json
import os
from google import genai
from meds.models import Medicine



# Existing database retrieval function
def get_medicine_information(medicine_name):
    medicine = Medicine.objects.filter(
        name__iexact=medicine_name
    ).first()

    if not medicine:
        return {
            "success": False,
            "message": "Medicine not found in our database."
        }

    return {
        "success": True,
        "medicine": {
            "name": medicine.name,
            "components": medicine.components,
            "purpose": medicine.purpose,
            "side_effects": medicine.side_effects,
            "important": medicine.important,
            "source": medicine.source,
        }
    }


# New Gemini chatbot function
def ask_medicine_chatbot(question, medicine_name=None):

    question = question.strip()

    if not question:
        return "Please enter a question."

    if len(question) > 2000:
        return "Please keep your question under 2000 characters."

    medicine_context = "No specific medicine was selected."

    if medicine_name:
        result = get_medicine_information(medicine_name)

        if result["success"]:
            medicine_context = str(result["medicine"])
        else:
            medicine_context = (
                "The requested medicine was not found "
                "in our verified database."
            )

    client = genai.Client(
        api_key=os.environ["GEMINI_API_KEY"]
    )

    prompt = f"""
You are MedCheck, a medicine information assistant.

Answer in simple, understandable English.

IMPORTANT SAFETY RULES:
1. Use the provided medicine information as your source
   for medicine-specific claims.
2. Do not invent medical facts or sources.
3. If information is missing, clearly say so.
4. Do not prescribe medicines or dosages.
5. Do not diagnose diseases.
6. Explain possible side effects and warnings carefully.
7. Encourage users to consult a qualified doctor or pharmacist
   before starting, stopping, or changing medicines.
8. Distinguish officially listed uses from claims that a medicine
   cures a disease.

DATABASE INFORMATION:
{medicine_context}

USER QUESTION:
{question}
"""

    try:
        response = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=prompt
        )

        return response.text or "Sorry, I could not generate an answer."

    except Exception:
        return (
            "Sorry, the chatbot could not respond right now. "
            "Please try again later."
        )


#hehe
def simplify_medicine_result(result):
    """
    Convert medicine-label information into simple bullet points.
    If Gemini fails, return the original information.
    """

    if not result or not result.get("sections"):
        return result

    try:
        client = genai.Client(
            api_key=os.environ["GEMINI_API_KEY"]
        )

        original_sections = result["sections"]

        prompt = f"""
You are a medicine information simplification assistant.

Your task is to rewrite the following official medicine-label
information into simple English for ordinary people.

STRICT RULES:
1. Use short, easy-to-understand sentences.
2. Return bullet-point information as JSON arrays of strings.
3. Keep the exact original section names.
4. Do not invent medical facts or information.
5. Do not remove important side effects, warnings,
   contraindications, or drug interactions.
6. Do not recommend doses or prescribe medicines.
7. Do not claim that a medicine cures a disease unless
   the source explicitly states that use.
8. If a medical term is necessary, explain it simply.
9. If the source is unclear, keep its meaning without guessing.
10. Do not add information from your own knowledge.

Return ONLY valid JSON in this format:

{{
    "Components": ["Simple point 1", "Simple point 2"],
    "Purpose": ["Simple point 1"],
    "Side effects": ["Simple point 1"],
    "Important warnings": ["Simple point 1"]
}}

ORIGINAL MEDICINE INFORMATION:
{json.dumps(original_sections, ensure_ascii=False)}
"""

        response = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=prompt
        )

        simplified = json.loads(response.text)

        if not isinstance(simplified, dict):
            return result

        new_sections = {}

        for section, original_items in original_sections.items():

            ai_items = simplified.get(section)

            if (
                isinstance(ai_items, list)
                and len(ai_items) > 0
                and all(isinstance(item, str) for item in ai_items)
            ):
                new_sections[section] = ai_items
            else:
                new_sections[section] = original_items

        return {
            **result,
            "sections": new_sections,
            "ai_simplified": True
        }

    except Exception as error:
        print("Medicine simplification failed:", error)
        return result
