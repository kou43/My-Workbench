from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db import models
from django.shortcuts import get_object_or_404, redirect
from django.shortcuts import render

from ..forms import MaterialWordForm, MaterialWordSearchForm
from ..models import Material, MaterialWord
from ..models import MaterialPage, MaterialSentence


def material_page_list(request):
    """
    教材のページのリストを表示する

    Args:
        request: リクエストオブジェクト

    Returns:
        render
    """

    material_page_list = MaterialPage.objects.all().order_by('id')
    material_dictionary = {}
    for material_page in material_page_list:
        material_dictionary[material_page.material_id] = Material.objects.filter(id=material_page.material_id)[0]
    page_obj = paginate_query(request, material_page_list, 10)
    d = {
        'material_page_list': material_page_list,
        'material_dictionary': material_dictionary,
        'page_ojb': page_obj,
    }
    return render(request, 'research/material_page_list.html', d)


def material_page_del_all(request):
    """
    教材のページを全て削除する

    Args:
        request: リクエストオブジェクト

    Returns:
        redirect
    """
    material_page_list = MaterialPage.objects.all().order_by('id')
    for material_page in material_page_list:
        material_page.delete()
    return redirect('research:material_page_list')


# # 教材に関するもの
def material_sentence_list(request):
    """
    教材の文章のリストを表示する

    Args:
        request: リクエストオブジェクト

    Returns:
        render
    """
    material_sentence_list = MaterialSentence.objects.all().order_by('id')[0:100]
    page_obj = paginate_query(request, material_sentence_list, 10)
    d = {
        'material_sentence_list': material_sentence_list,
        'page_ojb': page_obj,
    }
    return render(request, 'research/material_sentence_list.html', d)


def material_sentence_del_all(request):
    """
    教材の文章を全て削除する

    Args:
        request: リクエストオブジェクト

    Returns:
        redirect
    """
    material_sentence_list = MaterialSentence.objects.all().order_by('id')
    for material_sentence in material_sentence_list:
        material_sentence.delete()
    return redirect('research:material_sentence_list')


def material_word_list(request):
    """
    教材に含まれる単語のリストを表示する

    Args:
        request: リクエストオブジェクト

    Returns:
        render
    """

    class MaterialWordDto(models.Model):
        department = models.CharField('所属', max_length=255, null=True, blank=True)
        material_id = models.IntegerField('教材のID')
        material_page_id = models.IntegerField('ページのID')
        material_sentence_id = models.IntegerField('文章のID')
        word = models.CharField('単語', max_length=255)
        word_style = models.CharField('単語のスタイル', max_length=255, null=True, blank=True)

    if request.GET.get('material_id'):
        material_word_list = MaterialWord.objects.filter(material_id=request.GET.get('material_id')).order_by('id')
    else:
        material_word_list = MaterialWord.objects.all().order_by('id')[0:100]
    material_word_dto_list = []
    for material_word in material_word_list:
        material_word_dto = MaterialWordDto()
        material_word_dto.id = material_word.id
        if Material.objects.filter(id=material_word.material_id):
            material_word_dto.department = Material.objects.filter(id=material_word.material_id)[0].department
        material_word_dto.material_id = material_word.material_id
        material_word_dto.material_page_id = material_word.material_page_id
        material_word_dto.material_sentence_id = material_word.material_sentence_id
        material_word_dto.word = material_word.word
        material_word_dto.word_style = material_word.word_style
        material_word_dto_list.append(material_word_dto)

    page_obj = paginate_query(request, material_word_dto_list, 10)
    material_word_search_form = MaterialWordSearchForm()
    d = {
        'material_word_dto_list': material_word_dto_list,
        'page_obj': page_obj,
        'material_word_search_form': material_word_search_form,
    }
    return render(request, 'research/material_word_list.html', d)


def material_word_edit(request, material_word_id=None):
    """
    教材に含まれる単語を編集する

    Args:
        request: リクエストオブジェクト
        material_word_id: 単語のID

    Returns:
        render
    """
    if material_word_id:
        material_word = get_object_or_404(MaterialWord, pk=material_word_id)
    else:
        material_word = MaterialWord()
    if request.method == 'POST':
        form = MaterialWordForm(request.POST, instance=material_word)
        if form.is_valid():
            print('入ってるよね')
            material_word = form.save(commit=False)
            material_word.save()
            return redirect('research:material_word_list')
    else:
        form = MaterialWordForm(instance=material_word)
    return render(request, 'research/material_word_edit.html',
                  dict(form=form, selected_id=material_word_id))


def material_word_del(request, material_word_id):
    """
    教材に含まれる単語を削除する

    Args:
        request: リクエストオブジェクト
        material_word_id: 単語のiD

    Returns:
        redirect
    """
    material_word = get_object_or_404(MaterialWord, pk=material_word_id)
    material_word.delete()
    return redirect('research:material_word_list')


def material_word_del_all(request):
    """
    教材に含まれる単語を全て削除する

    Args:
        request: リクエストオブジェクト

    Returns:
        redirect
    """
    material_word_list = MaterialWord.objects.all().order_by('id')
    for material_word in material_word_list:
        material_word.delete()
    return redirect('research:material_word_list')


# ページネーションのメソッド
def paginate_query(request, queryset, count):
    """
    ページネーションを行うための処理

    Args:
        request: リクエストオブジェクト
        queryset: 対象のリスト
        count: ページネーションのサイズ

    Returns:
        ページネーションされたオブジェクト
    """
    paginator = Paginator(queryset, count)
    page = request.GET.get('page')
    try:
        page_obj = paginator.page(page)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)
    return page_obj
