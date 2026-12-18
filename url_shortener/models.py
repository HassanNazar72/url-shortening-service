from django.db import models

class URL(models.Model):
    id = models.AutoField(primary_key=True)
    original_url = models.URLField()
    short_url = models.CharField(max_length=6, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    access_count = models.PositiveIntegerField(default=0)
    
    def __str__(self):
        return f"{self.original_url} -> {self.short_url}"