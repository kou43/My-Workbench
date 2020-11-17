# @login_required
import openpyxl
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.shortcuts import redirect
from django.shortcuts import render
from openpyxl import load_workbook

from research.models import MaterialPage, MaterialSentence, MaterialWord
from ..models import CorrectMap
from ..models import Material, ITSS


def home(request):
    """
    ホーム画面を表示する

    Args:
        request: リクエストオブジェクト

    Returns:
        render
    """
    return render(request, 'home.html')


def make_sub_category_correct_data(request):
    """
    重根さんが作った正解データ(評価項目の粒度)から中分類の正解データを作成する

    Args:
        request: リクエストオブジェクト

    Returns:
        redirect
    """
    excel_index = int(request.POST.get('excel_index'))
    number_of_column_item = int(request.POST.get('number_of_column_item'))

    correct_wb_shigene = load_workbook(
        'research/static/data/correct_data/smart_se/itss/all_label/K{}.xlsx'.format(excel_index))
    correct_ws_shigene = correct_wb_shigene.active

    new_wb = openpyxl.Workbook()
    sheet = new_wb.active
    sheet.title = '中分類(31)'
    for init_index in range(1, number_of_column_item + 1):
        sheet.cell(column=init_index + 1, row=1).value = init_index

    for column_num in range(6, 6 + number_of_column_item):
        index = 2
        for row_num in range(3, correct_ws_shigene.max_row + 1):
            if correct_ws_shigene.cell(column=2, row=row_num).value is not None:
                tmp_item = correct_ws_shigene.cell(column=2, row=row_num).value
                sheet.cell(column=1, row=index).value = tmp_item
                index += 1
            if correct_ws_shigene.cell(column=column_num, row=row_num).value is not None:
                sheet.cell(column=column_num - 4, row=index - 1).value = '○'
    new_wb.save(
        'research/static/data/correct_data/smart_se/itss/sub_category/K{}_sub_category_auto.xlsx'.format(excel_index))

    return redirect('research:home')


def make_syllabus_correct_data(request):
    """
    categoryやsub categoryの正解データを、スライドごとではなく講義ごとにまとめる

    Args:
        request: リクエストオブジェクト
    """

    # これはcategoryの話
    for i in range(4, 20):
        if i != 11:
            correct_wb = load_workbook(
                'research/static/data/correct_data/smart_se/itss/category/K{}_category.xlsx'.format(i))
            correct_ws = correct_wb.active

            new_wb = openpyxl.Workbook()
            sheet = new_wb.active
            sheet.title = '大分類(13)'
            sheet.cell(column=2, row=1).value = 'syllabus'

            for row_num in range(2, correct_ws.max_row + 1):
                sheet.cell(column=1, row=row_num).value = correct_ws.cell(column=1, row=row_num).value

            for column_num in range(2, correct_ws.max_column + 1):
                for row_num in range(2, correct_ws.max_row + 1):
                    if correct_ws.cell(column=column_num, row=row_num).value == '○':
                        sheet.cell(column=2, row=row_num).value = '○'
            new_wb.save(
                'research/static/data/correct_data/smart_se/itss/category_for_syllabus/K{}_category_for_syllabus.xlsx'.format(
                    i))

    # これはsub categoryの話
    for i in range(4, 20):
        if i != 11:
            correct_wb = load_workbook(
                'research/static/data/correct_data/smart_se/itss/sub_category/K{}_sub_category.xlsx'.format(i))
            correct_ws = correct_wb.active

            new_wb = openpyxl.Workbook()
            sheet = new_wb.active
            sheet.title = '中分類(31)'
            sheet.cell(column=2, row=1).value = 'syllabus'

            for row_num in range(2, correct_ws.max_row + 1):
                sheet.cell(column=1, row=row_num).value = correct_ws.cell(column=1, row=row_num).value

            for column_num in range(2, correct_ws.max_column + 1):
                for row_num in range(2, correct_ws.max_row + 1):
                    if correct_ws.cell(column=column_num, row=row_num).value == '○':
                        sheet.cell(column=2, row=row_num).value = '○'
            new_wb.save(
                'research/static/data/correct_data/smart_se/itss/sub_category_for_syllabus/K{}_sub_category_for_syllabus.xlsx'.format(
                    i))

    return redirect('research:home')


def delete_material(request):
    """
    materialとそれに関するwordまで削除

    Args:
        request: リクエストオブジェクト

    Returns:
        redirect
    """
    material_id = int(request.POST.get('material_id'))

    material_list = Material.objects.filter(id=material_id)
    material_list.delete()

    material_page_list = MaterialPage.objects.filter(material_id=material_id)
    material_page_list.delete()

    material_sentence_list = MaterialSentence.objects.filter(material_id=material_id)
    material_sentence_list.delete()

    material_word_list = MaterialWord.objects.filter(material_id=material_id)
    material_word_list.delete()

    return redirect('research:home')


def delete_hitachi_material(request):
    """
    日立に関するmaterial全般を削除

    Args:
        request: リクエストオブジェクト

    Returns:
        redirect
    """

    material_list = Material.objects.filter(department='hitachi')
    for material in material_list:
        material_id = material.id

        material_page_list = MaterialPage.objects.filter(material_id=material_id)
        material_page_list.delete()

        material_sentence_list = MaterialSentence.objects.filter(material_id=material_id)
        material_sentence_list.delete()

        material_word_list = MaterialWord.objects.filter(material_id=material_id)
        material_word_list.delete()
        material.delete()

    return redirect('research:home')


def delete_hitachi_correct_map(request):
    """
    日立に関するcorrect_mapを削除

    Args:
        request: リクエストオブジェクト

    Returns:
        redirect
    """
    correct_map_list = CorrectMap.objects.all().order_by('id')

    hitachi_category_list = ITSS.objects.filter(classification='hitachi_category')
    hitachi_sub_category_list = ITSS.objects.filter(classification='hitachi_sub_category')
    hitachi_category_id_list = [hitachi_category.id for hitachi_category in hitachi_category_list]
    hitachi_sub_category_id_list = [hitachi_sub_category.id for hitachi_sub_category in hitachi_sub_category_list]
    hitachi_learning_standard_id_list = hitachi_category_id_list + hitachi_sub_category_id_list
    for hitachi_learning_standard_id in hitachi_learning_standard_id_list:
        correct_map = correct_map_list.filter(learning_standard_id=hitachi_learning_standard_id)
        correct_map.delete()

    return redirect('research:home')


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
