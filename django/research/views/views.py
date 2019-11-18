from django.http.response import HttpResponse, HttpResponseRedirect
from django.shortcuts import render


# from django.contrib.auth.decorators import login_required


# @login_required
def index(request):
    return render(request, 'research/index.html')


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


def embedding(request):

    return render(request, 'research/embedding.html', d)
