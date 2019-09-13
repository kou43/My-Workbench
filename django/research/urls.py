from django.conf.urls import url

from research.views import views


urlpatterns = [
	url(r'^$', views.index, name='index'),
	url(r'^1/$', views.mapping1, name='mapping1'),
	url(r'^2/$', views.mapping2, name='mapping2'),
	url(r'^3/$', views.mapping3, name='mapping3'),
	url(r'^4/$', views.mapping4, name='mapping4'),
	url(r'^5/$', views.mapping5, name='mapping5'),
	url(r'^6/$', views.mapping6, name='mapping6'),
]