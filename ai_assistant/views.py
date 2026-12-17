
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_protect
import json

from .services import ask_medicine_chatbot


def chatbot_page(request):
    return render(request, "ai_assistant/chatbot.html")


@require_POST
@csrf_protect
def chatbot_message(request):
    try:
        data = json.loads(request.body)

        question = data.get("message", "").strip()
        medicine_name = data.get("medicine_name", "").strip() or None

        if not question:
            return JsonResponse({
                "error": "Please enter a question."
            }, status=400)

        answer = ask_medicine_chatbot(
            question,
            medicine_name
        )

        return JsonResponse({
            "answer": answer
        })

    except json.JSONDecodeError:
        return JsonResponse({
            "error": "Invalid request."
        }, status=400)

    except Exception:
        return JsonResponse({
            "error": "Something went wrong. Please try again."
        }, status=500)
