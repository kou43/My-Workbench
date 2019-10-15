from django.urls import path

from study.views import MlView
from study.views import JsView

urlpatterns = [
    path('ml/', MlView.as_view(), name='ml'),
    path('js/', JsView.as_view(), name='js'),
]
