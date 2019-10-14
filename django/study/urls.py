from django.urls import path

from study.views import MlView

urlpatterns = [
    path('ml/', MlView.as_view(), name='ml'),
]
