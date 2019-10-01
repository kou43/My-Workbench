from django.shortcuts import render
from django.http.response import HttpResponse

from pptx import Presentation


def index(request):
    return render(request, 'research/index.html')


def upload(request):
    # サーバ内での処理の例 アップロードされたファイルを保存
    try:
        req_file = request.FILES['file']
        destination = open('tmp/tmp.pptx', 'wb')
        for chunk in req_file.chunks():
            destination.write(chunk)
        prs = Presentation('tmp/tmp.pptx')

        # ファイルを返却
        # response = HttpResponse(open('.tmp.pptx', 'rb').read(), content_type='ファイルのMIME type')
        # response['Content-Disposition'] = 'attachment; filename="返却時のファイルの名称"'

        d = {
            'text': prs.slides[1].shapes[1].text
        }

        return render(request, 'research/upload.html', d)

    except(KeyError):
        print('key error')
        return render(request, 'research/upload.html')


def download(request, type=None):
    if type == 'documents':
        with open('tmp/documents.txt', 'r') as file:
            return HttpResponse(file)
    if type == 'texts':
        with open('tmp/texts.txt', 'r') as file:
            return HttpResponse(file)
    if type == 'pages':
        with open('tmp/pages.txt', 'r') as file:
            return HttpResponse(file)
    return HttpResponse('No file')

# Create your views here.
