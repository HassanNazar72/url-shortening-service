from django.urls import path

from . import views

app_name = 'shortener'

urlpatterns = [
    path('', views.index, name='index'),
    path('shorten/<str:short_code>', views.api_short_url, name='api_short_url'),
    path('shorten/<str:short_code>/stats', views.api_stats, name='api_stats'),
    path('<str:short_code>', views.follow, name='follow'),
]
