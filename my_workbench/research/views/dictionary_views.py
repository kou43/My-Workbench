import datetime
import os

from django.shortcuts import get_object_or_404, redirect
from django.shortcuts import render
from gensim import corpora

from . import views
from ..forms import DictionaryForm
from ..models import Dictionary


def dictionary_list(request):
    """
    dictionaryのリストを表示する

    Args:
        request: リクエストオブジェクト

    Returns:
        render
    """
    database_dictionary = Dictionary.objects.all().order_by('id')
    page_obj = views.paginate_query(request, database_dictionary, 15)

    dictionary = {}
    for name in os.listdir('research/static/data/dictionary'):
        stat_result = os.stat('research/static/data/dictionary/{}'.format(name))
        dictionary[name] = datetime.datetime.fromtimestamp(stat_result.st_mtime)

    d = {
        'database_dictionary': database_dictionary,
        'dictionary': dictionary,
        'page_obj': page_obj
    }
    return render(request, 'research/dictionary_list.html', d)


def dictionary_edit(request, database_dictionary_id=None):
    """
    dictionaryを編集する

    Args:
        request: リクエストオブジェクト
        database_dictionary_id: dictionaryのID

    Returns:
        render
    """
    if database_dictionary_id:
        database_dictionary = get_object_or_404(Dictionary, pk=database_dictionary_id)
    else:
        database_dictionary = Dictionary()
    if request.method == 'POST':
        form = DictionaryForm(request.POST, instance=database_dictionary)
        if form.is_valid():
            print('入ってるよね')
            database_dictionary = form.save(commit=False)
            database_dictionary.save()
            return redirect('research:dictionary_list')
    else:
        form = DictionaryForm(instance=database_dictionary)
    return render(request, 'research/dictionary_edit.html',
                  dict(form=form, selected_id=database_dictionary_id))


def dictionary_del(request, database_dictionary_id):
    """
    dictionaryを削除する

    Args:
        request: リクエストオブジェクト
        database_dictionary_id: dictionaryのID

    Returns:
        redirect
    """
    database_dictionary = get_object_or_404(Dictionary, pk=database_dictionary_id)
    database_dictionary.delete()
    return redirect('research:dictionary_list')


def dictionary_del_all(request):
    """
    dictionaryをすべて削除する

    Args:
        request: リクエストオブジェクト

    Returns:
        redirect
    """
    all_database_dictionary = Dictionary.objects.all().order_by('id')
    for database_dictionary in all_database_dictionary:
        database_dictionary.delete()
    return redirect('research:dictionary_list')


def dictionary_make(request):
    """
    dictionaryを作成する

    Args:
        request: リクエストオブジェクト

    Returns:
        redirect
    """
    dictionary = corpora.Dictionary.load_from_text('research/static/data/dictionary/smart_se_itss_dictionary.txt')
    itervalues = dictionary.itervalues()
    word_set = set()

    for value in itervalues:
        word_set.add(value)
    for word in word_set:
        try:
            print(word)
            database_dictionary = Dictionary()
            database_dictionary.lecture_id = 1
            database_dictionary.word = word
            database_dictionary.save()
        except Exception as e:
            print('error')

    return redirect('research:dictionary_list')
