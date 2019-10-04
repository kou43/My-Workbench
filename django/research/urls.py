from django.conf.urls import url
from django.urls import path

from research.views import views
from research.views.embed_view import EmbeddingView
from research.views.nlp_view import NlpView
from research.views.evaluate_view import EvaluateView

urlpatterns = [
    url(r'^$', views.index, name='index'),
    path('embed/', EmbeddingView.as_view(), name='embed'),
    path('nlp/', NlpView.as_view(), name='nlp'),
    path('evaluate/', EvaluateView.as_view(), name='evaluate'),
    path('download/<str:type>/', views.download, name="download"),
]
