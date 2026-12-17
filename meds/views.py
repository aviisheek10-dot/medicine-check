from django.shortcuts import render

from .models import Medicine
from .services import lookup
from ai_assistant.services import simplify_medicine_result


def search(request):
    query = request.GET.get("q", "").strip()[:100]
    result, error = None, ""
    if query:
        med = Medicine.objects.filter(name__iexact=query).first()
        if med:
            result = {"name": med.name, "source": med.source, "sections": {
                "Components": [med.components], "Purpose": [med.purpose],
                "Side effects": [med.side_effects], "Important warnings": [med.important],
            }}
        else:
            try:
                result = lookup(query)
                if result is None:
                    error = "No match found. Check the spelling or try the generic name on the pack."
            except (OSError, ValueError, KeyError):
                error = "Could not reach the drug database. Check your internet and try again."
        if result:
            result = simplify_medicine_result(result)
    return render(request, "ai_assistant/chatbot.html", {"query": query, "result": result, "error": error})
