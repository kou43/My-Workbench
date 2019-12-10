from django.urls import path

from .views import MlView
from .views import JsView
from .views import ScrapingView

urlpatterns = [
    path('ml/', MlView.as_view(), name='ml'),
    path('js/', JsView.as_view(), name='js'),
    path('scraping/', ScrapingView.as_view(), name='scraping'),
]
