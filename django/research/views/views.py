from django.shortcuts import render
from django.http.response import HttpResponse

from research.my_api import application


def index(request):
    return render(request, 'research/index.html')


def start(request):
    my_app = application.Application()
    my_app.main()
    return HttpResponse('Start Application!')


def mapping1(request):
    my_app = application.Application()
    my_app.mapping1()
    return HttpResponse('mapping 1')


def mapping2(request):
    my_app = application.Application()
    my_app.mapping2()
    return HttpResponse('mapping 2')


def mapping3(request):
    my_app = application.Application()
    my_app.mapping3()
    return HttpResponse('mapping 3')


def mapping4(request):
    my_app = application.Application()
    my_app.mapping4()
    return HttpResponse('mapping 4')


def mapping5(request):
    my_app = application.Application()
    my_app.mapping5()
    return HttpResponse('mapping 5')


def mapping6(request):
    my_app = application.Application()
    my_app.mapping6()
    return HttpResponse('mapping 6')


def sample(request):
    return render(request, 'sample.html')

# Create your views here.
