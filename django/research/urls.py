from django.conf.urls import url
from django.urls import path

from research.views import views
from research.views.embed_view import EmbeddingView
from research.views.nlp_view import NlpView

urlpatterns = [
    url(r'^$', views.index, name='index'),
    url(r'^upload/$', views.upload, name="upload"),
    path('embed/', EmbeddingView.as_view(), name='embed'),
    path('nlp/', NlpView.as_view(), name='nlp'),
]
