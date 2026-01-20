from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('image-proxy/', views.proxy_image, name='image_proxy'),
    path('api/translate/', views.translate_image_api, name='translate_api'),
]