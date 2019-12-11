from django.conf.urls import url
from django.urls import path

from .views import views
from .views.mapping_view import MappingView
from .views.nlp_view import NlpView
from .views.evaluation_view import EvaluationView
from .views.ML_view import MLView

urlpatterns = [
    url(r'^$', views.index, name='index'),
    path('mapping/', MappingView.as_view(), name='mapping'),
    path('nlp/', NlpView.as_view(), name='nlp'),
    path('evaluation/', EvaluationView.as_view(), name='evaluation'),
    path('download/<str:kind>/', views.download, name="download"),
    path('embedding/', views.embedding, name='embedding'),
    path('ml/', MLView.as_view(), name='ml'),
]
