import json

from django.db.models import F
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_http_methods

from .forms import ShortURLForm
from .models import ShortURL


# ---------- Web page ----------

def index(request):
    if request.method == 'POST':
        form = ShortURLForm(request.POST)
        if form.is_valid():
            short_url = form.save()
            # Redirect after POST so refreshing the page doesn't create a duplicate.
            return redirect(f"{reverse('shortener:index')}?new={short_url.short_code}")
    else:
        form = ShortURLForm()

    new_link = None
    new_code = request.GET.get('new')
    if new_code:
        new_link = ShortURL.objects.filter(short_code=new_code).first()

    return render(request, 'shortener/index.html', {
        'form': form,
        'new_link': new_link,
        'recent_links': ShortURL.objects.all()[:10],
    })


def follow(request, short_code):
    short_url = get_object_or_404(ShortURL, short_code=short_code)
    # F() updates the counter in the database, so simultaneous clicks are all counted.
    ShortURL.objects.filter(pk=short_url.pk).update(clicks=F('clicks') + 1)
    return redirect(short_url.original_url)


# ---------- JSON API ----------

def serialize(link, include_stats=False):
    data = {
        'id': link.id,
        'url': link.original_url,
        'shortCode': link.short_code,
        'createdAt': link.created_at,
        'updatedAt': link.updated_at,
    }
    if include_stats:
        data['accessCount'] = link.clicks
    return data


def not_found():
    return JsonResponse({'error': 'Short URL not found.'}, status=404)


# csrf_exempt: these endpoints are meant to be called by API clients (curl, Postman, JS),
# which don't have Django's CSRF cookie. Anyone may edit or delete, so there is no
# logged-in session for CSRF to protect.
@csrf_exempt
@require_http_methods(['GET', 'PUT', 'DELETE'])
def api_short_url(request, short_code):
    link = ShortURL.objects.filter(short_code=short_code).first()
    if link is None:
        return not_found()

    if request.method == 'GET':
        return JsonResponse(serialize(link))

    if request.method == 'DELETE':
        link.delete()
        return HttpResponse(status=204)

    # PUT: body must be JSON like {"url": "https://new-destination.com"}
    try:
        body = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({'error': 'Request body must be valid JSON.'}, status=400)
    if not isinstance(body, dict) or 'url' not in body:
        return JsonResponse({'error': 'Field "url" is required.'}, status=400)

    form = ShortURLForm({'original_url': body['url']}, instance=link)
    if not form.is_valid():
        return JsonResponse({'error': form.errors['original_url'][0]}, status=400)
    link = form.save()
    return JsonResponse(serialize(link))


@require_GET
def api_stats(request, short_code):
    link = ShortURL.objects.filter(short_code=short_code).first()
    if link is None:
        return not_found()
    return JsonResponse(serialize(link, include_stats=True))
