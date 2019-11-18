from django.conf.urls import url
from django.urls import path

from research.views import views
from research.views.mapping_view import MappingView
from research.views.nlp_view import NlpView
from research.views.evaluation_view import EvaluationView

urlpatterns = [
    url(r'^$', views.index, name='index'),
    path('mapping/', MappingView.as_view(), name='mapping'),
    path('nlp/', NlpView.as_view(), name='nlp'),
    path('evaluation/', EvaluationView.as_view(), name='evaluation'),
    path('download/<str:kind>/', views.download, name="download"),
    path('embedding/', views.embedding, name='embedding'),
]
