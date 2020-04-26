from django.http.response import HttpResponse

# @login_required
from django.shortcuts import render


def home(request):
    return render(request, 'home.html')


def download(kind=None):
    if kind == 'documents':
        with open('tmp/documents.txt', 'r') as file:
            return HttpResponse(file)
    if kind == 'texts':
        with open('tmp/texts.txt', 'r') as file:
            return HttpResponse(file)
    if kind == 'pages':
        with open('tmp/pages.txt', 'r') as file:
            return HttpResponse(file)
    return HttpResponse('No file')
