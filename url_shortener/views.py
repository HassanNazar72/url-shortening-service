from django.shortcuts import render, redirect
import uuid
from .models import URL


def shorten_url(request):
    if request.method == 'POST':
        original_url = request.POST['original_url']
        short_url = str(uuid.uuid4())[:6]
        URL.objects.create(original_url=original_url, short_url=short_url)

