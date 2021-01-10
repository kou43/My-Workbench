from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.shortcuts import redirect
from django.shortcuts import render
from openpyxl import load_workbook

from ..models import ITSS
from ..models import LearningStandard


# # 学習基準に関するもの
# ITSS
def itss_list(request):
    """
    ITSSのリストを表示する

    Args:
        request: リクエストオブジェクト

    Returns:
        render
    """
    itss_list = ITSS.objects.all().order_by('id')
    d = {
        'itss_list': itss_list,
    }
    return render(request, 'research/itss_list.html', d)


def itss_make(request):
    """
    ローカルのITSS(excel)を読み込んでITSSの大分類のテーブルを作成

    Args:
        request: リクエストオブジェクト

    Returns:
        redirect
    """
    wb = load_workbook('research/static/data/learning_standard/itss/ITSS+_skill.xlsx')
    ws = wb['大分類(13)']
    for row_num in range(1, ws.max_row + 1):
        itss = ITSS()
        itss.classification = 'category'
        itss.item = ws.cell(row=row_num, column=1).value
        itss.save()

    return redirect('research:itss_list')


def itss_del_all(request):
    """
    ITSSを全て削除

    Args:
        request: リクエストオブジェクト

    Returns:
        redirect
    """
    itss_list = ITSS.objects.all().order_by('id')
    for itss in itss_list:
        itss.delete()
    return redirect('research:itss_list')


def itss_sub_category_make(request):
    """
    ローカルのITSS(excel)を読み込んでITSSの中分類のテーブルを作成

    Args:
        request: リクエストオブジェクト

    Returns:
        redirect
    """
    wb = load_workbook('research/static/data/learning_standard/itss/ITSS+_skill.xlsx')
    ws = wb['中分類(31)']
    for row_num in range(1, ws.max_row + 1):
        itss = ITSS()
        itss.classification = 'sub_category'
        itss.item = ws.cell(row=row_num, column=1).value
        itss.save()

    return redirect('research:itss_list')


def learning_standard_list(request):
    learning_standard_list = LearningStandard.objects.all().order_by('id')

    d = {
        'learning_standard_list': learning_standard_list,
    }
    return render(request, 'research/learning_standard_list.html', d)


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
