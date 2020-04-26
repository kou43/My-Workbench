from django.shortcuts import render

from ..forms import SampleForm
from ..forms import SampleForm2


def index(request):
    return render(request, 'sample/index.html')


def home(request):
    return render(request, 'sample/home.html')


def get_query(request):
    d = {
        'your_name': request.GET.get('your_name')
    }
    return render(request, 'sample/get_query.html', d)


def sample_if(request):
    d = {
        'is_visible': False,
        'empty_str': '',
    }
    return render(request, 'sample/if.html', d)


def sample_for(request):
    d = {
        'objects': range(10),
    }
    return render(request, 'sample/for.html', d)


def form(request):
    sample_form = SampleForm(request.GET or None)
    if sample_form.is_valid():
        message = 'データ検証に成功しました'
    else:
        message = 'データ検証に失敗しました'
    d = {
        'form': sample_form,
        'message': message,
    }
    return render(request, 'sample/form.html', d)


def forms_samples(request):
    d = {
        'form': SampleForm2(),
    }
    return render(request, 'sample/form_samples.html', d)


def home(request):
    return render(request, 'sample/home.html')
