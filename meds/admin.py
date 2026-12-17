from django.contrib import admin
from .models import Medicine

admin.site.register(Medicine, search_fields=["name", "components"])
