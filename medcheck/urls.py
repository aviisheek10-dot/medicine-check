
from django.contrib import admin
from django.urls import path
from meds.views import search
from ai_assistant.views import chatbot_message

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", search, name="medicine_search"),
    path("chatbot/message/", chatbot_message, name="chatbot_message"),
]
