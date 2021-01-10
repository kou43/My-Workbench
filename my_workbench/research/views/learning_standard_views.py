from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.shortcuts import redirect
from django.shortcuts import render
from openpyxl import load_workbook

from ..models import LearningStandard


# # 学習基準に関するもの
# ITSS
def learning_standard_list(request):
    """
    ITSSのリストを表示する

    Args:
        request: リクエストオブジェクト

    Returns:
        render
    """
    learning_standard_list = LearningStandard.objects.all().order_by('id')
    d = {
        'learning_standard_list': learning_standard_list,
    }
    return render(request, 'research/learning_standard_list.html', d)


def itss_category_make(request):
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
        learning_standard = LearningStandard()
        learning_standard.classification = 'category'
        learning_standard.item = ws.cell(row=row_num, column=1).value
        learning_standard.save()

    return redirect('research:learning_standard_list')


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
        learning_standard = LearningStandard()
        learning_standard.classification = 'sub_category'
        learning_standard.item = ws.cell(row=row_num, column=1).value
        learning_standard.save()

    return redirect('research:learning_standard_list')


def icd_category_and_sub_category_make(request):
    """
    日立用の大分類と中分類をitssテーブルに保存する

    Args:
        request: リクエストオブジェクト

    Returns:
        redirect
    """
    wb = load_workbook('research/static/data/correct_data/hitachi/itss_20k.xlsx')
    ws = wb.active
    hitachi_category_set = set()
    hitachi_sub_category_set = set()
    for row_num in range(2, ws.max_row + 1):
        print('row_num / max_row: {0} / {1}'.format(row_num, ws.max_row))
        hitachi_category_set.add(ws.cell(column=4, row=row_num).value)
        hitachi_sub_category_set.add(ws.cell(column=5, row=row_num).value)

    for hitachi_category in hitachi_category_set:
        learning_standard = LearningStandard()
        learning_standard.classification = 'hitachi_category'
        learning_standard.item = hitachi_category
        learning_standard.save()

    for hitachi_sub_category in hitachi_sub_category_set:
        learning_standard = LearningStandard()
        learning_standard.classification = 'hitachi_sub_category'
        learning_standard.item = hitachi_sub_category
        learning_standard.save()

    return redirect('research:learning_standard_list')


def learning_standard_del_all(request):
    """
    ITSSを全て削除

    Args:
        request: リクエストオブジェクト

    Returns:
        redirect
    """
    learning_standard_list = LearningStandard.objects.all().order_by('id')
    for learning_standard in learning_standard_list:
        learning_standard.delete()
    return redirect('research:learning_standard_list')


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
