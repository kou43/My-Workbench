from django.conf.urls import url
from django.urls import path
from sample.views import views
from sample.views import book_views

urlpatterns = [
    url(r'^$', views.index, name='index'),
    url(r'^home/$', views.home, name='home'),

    url(r'^if/$', views.sample_if, name='sample_if'),
    url(r'^for/$', views.sample_for, name='sample_for'),
    url(r'^get/$', views.get_query, name='get_query'),
    url(r'^forms/$', views.form, name='form'),
    url(r'^form_samples/$', views.forms_samples, name='forms_samples'),

    url(r'^book/$', book_views.book_list, name='book_list'),
    url(r'^book/add/$', book_views.book_edit, name='book_add'),
    path('book/mod/<int:book_id>/', book_views.book_edit, name='book_mod'),
    path('book/del/<int:book_id>/', book_views.book_del, name='book_del'),
]
