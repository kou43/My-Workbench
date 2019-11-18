from django.urls import path

from study.views import MlView
from study.views import JsView
from study.views import ScrapingView

urlpatterns = [
    path('ml/', MlView.as_view(), name='ml'),
    path('js/', JsView.as_view(), name='js'),
    path('scraping/', ScrapingView.as_view(), name='scraping'),
]
