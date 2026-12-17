from django.db import models


class Medicine(models.Model):
    name = models.CharField(max_length=120, unique=True)
    components = models.TextField()
    purpose = models.TextField()
    side_effects = models.TextField()
    important = models.TextField(help_text="Warnings, who should not take it, interactions")
    source = models.CharField(max_length=200, help_text="Where you checked this information")

    def __str__(self):
        return self.name
