import os

import openpyxl
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.shortcuts import get_object_or_404
from django.shortcuts import render, redirect
from gensim import corpora
from openpyxl import load_workbook

from research.models import Material, LearningStandard, CorrectMap
from ..forms import DictionaryForm, MappingEditForm
from ..models import Dictionary
from ..models import LearningStandard
from ..models import Mapping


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
    itss_list = LearningStandard.objects.all().order_by('id')
    d = {
        'itss_list': itss_list,
    }
    return render(request, 'research/learning_standard_list.html', d)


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
        itss = LearningStandard()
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
    itss_list = LearningStandard.objects.all().order_by('id')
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
        itss = LearningStandard()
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


# # マッピング結果に関するもの
def mapping_list(request):
    """
    マッピング結果のリストを表示する

    Args:
        request: リクエストオブジェク

    Returns:
        render
    """
    mapping_list = Mapping.objects.all().order_by('id')
    page_obj = paginate_query(request, mapping_list, 10)
    d = {
        'mapping_list': mapping_list,
        'page_obj': page_obj,
    }
    return render(request, 'research/mapping_list.html', d)


def mapping_edit(request, mapping_id=None):
    """
    マッピング結果の編集

    Args:
        request: リクエストオブジェクト
        mapping_id: マッピング結果のID

    Returns:
        render
    """
    if mapping_id:
        mapping_list = get_object_or_404(Mapping, pk=mapping_id)
    else:
        mapping_list = Mapping()
    if request.method == 'POST':
        form = MappingEditForm(request.POST, instance=mapping_list)
        if form.is_valid():
            mapping_list = form.save(commit=False)
            mapping_list.save()
            return redirect('research:mapping_list')
    else:
        form = MappingEditForm(instance=mapping_list)
    return render(request, 'research/mapping_edit.html',
                  dict(form=form, selected_id=mapping_id))


def mapping_del(request, mapping_id):
    """
    マッピング結果の削除

    Args:
        request: リクエストオブジェクト
        mapping_id: マッピング結果のID

    Returns:
        redirect
    """
    mapping = get_object_or_404(Mapping, pk=mapping_id)
    mapping.delete()
    return redirect('research:mapping_list')


def mapping_del_all(request):
    """
    マッピング結果を全て削除

    Args:
        request: リクエストオブジェクト

    Returns:
        redirect
    """
    mapping_list = Mapping.objects.all().order_by('id')
    for mapping in mapping_list:
        mapping.delete()
    return redirect('research:mapping_list')


# 正解データに関するもの
def correct_map_list(request):
    """
    正解のマッピングリストを表示する

    Args:
        request: リクエストオブジェクト

    Returns:
        render
    """
    correct_map_list = CorrectMap.objects.all().order_by('id')
    page_obj = paginate_query(request, correct_map_list, 10)
    d = {
        "correct_map_list": correct_map_list,
        "page_obj": page_obj,
    }
    return render(request, 'research/correct_map.html', d)


def make_category_correct_map(request):
    """
    所定の場所にある正解マップ(excel)を読み込んで大分類の正解マップ(slide)を作成する

    Args:
        request: リクエストオブジェクト

    Returns:
        redirect
    """

    k4_correct_wb = load_workbook('research/static/data/correct_data/smart_se/itss/category/K4_category.xlsx')
    # k5_correct_wb = load_workbook('research/static/data/correct_data/smart_se/itss/category/K5_category.xlsx')
    k6_correct_wb = load_workbook('research/static/data/correct_data/smart_se/itss/category/K6_category.xlsx')
    k7_correct_wb = load_workbook('research/static/data/correct_data/smart_se/itss/category/K7_category.xlsx')
    k8_correct_wb = load_workbook('research/static/data/correct_data/smart_se/itss/category/K8_category.xlsx')
    k9_correct_wb = load_workbook('research/static/data/correct_data/smart_se/itss/category/K9_category.xlsx')
    k10_correct_wb = load_workbook('research/static/data/correct_data/smart_se/itss/category/K10_category.xlsx')

    k12_correct_wb = load_workbook('research/static/data/correct_data/smart_se/itss/category/K12_category.xlsx')
    k13_correct_wb = load_workbook('research/static/data/correct_data/smart_se/itss/category/K13_category.xlsx')
    k14_correct_wb = load_workbook('research/static/data/correct_data/smart_se/itss/category/K14_category.xlsx')
    k15_correct_wb = load_workbook('research/static/data/correct_data/smart_se/itss/category/K15_category.xlsx')
    k16_correct_wb = load_workbook('research/static/data/correct_data/smart_se/itss/category/K16_category.xlsx')
    k17_correct_wb = load_workbook('research/static/data/correct_data/smart_se/itss/category/K17_category.xlsx')
    k18_correct_wb = load_workbook('research/static/data/correct_data/smart_se/itss/category/K18_category.xlsx')
    k19_correct_wb = load_workbook('research/static/data/correct_data/smart_se/itss/category/K19_category.xlsx')

    k4_correct_ws = k4_correct_wb['大分類(13)']
    # k5_correct_ws = k5_correct_wb['大分類(13)']
    k6_correct_ws = k6_correct_wb['大分類(13)']
    k7_correct_ws = k7_correct_wb['大分類(13)']
    k8_correct_ws = k8_correct_wb['大分類(13)']
    k9_correct_ws = k9_correct_wb['大分類(13)']
    k10_correct_ws = k10_correct_wb['大分類(13)']

    k12_correct_ws = k12_correct_wb['大分類(13)']
    k13_correct_ws = k13_correct_wb['大分類(13)']
    k14_correct_ws = k14_correct_wb['大分類(13)']
    k15_correct_ws = k15_correct_wb['大分類(13)']
    k16_correct_ws = k16_correct_wb['大分類(13)']
    k17_correct_ws = k17_correct_wb['大分類(13)']
    k18_correct_ws = k18_correct_wb['大分類(13)']
    k19_correct_ws = k19_correct_wb['大分類(13)']

    label_list = []

    # k4について
    for column_num in range(2, k4_correct_ws.max_column + 1):
        label = []
        for row_num in range(2, k4_correct_ws.max_row + 1):
            if k4_correct_ws.cell(row=row_num, column=column_num).value is None:
                label.append(0)
            else:
                label.append(1)
        label_list.append(label)

    # k6について
    for column_num in range(2, k6_correct_ws.max_column + 1):
        label = []
        for row_num in range(2, k6_correct_ws.max_row + 1):
            if k6_correct_ws.cell(row=row_num, column=column_num).value is None:
                label.append(0)
            else:
                label.append(1)
        label_list.append(label)

    # k7について
    for column_num in range(2, k7_correct_ws.max_column + 1):
        label = []
        for row_num in range(2, k7_correct_ws.max_row + 1):
            if k7_correct_ws.cell(row=row_num, column=column_num).value is None:
                label.append(0)
            else:
                label.append(1)
        label_list.append(label)

    # k8について
    for column_num in range(2, k8_correct_ws.max_column + 1):
        label = []
        for row_num in range(2, k8_correct_ws.max_row + 1):
            if k8_correct_ws.cell(row=row_num, column=column_num).value is None:
                label.append(0)
            else:
                label.append(1)
        label_list.append(label)

    # k9について
    for column_num in range(2, k9_correct_ws.max_column + 1):
        label = []
        for row_num in range(2, k9_correct_ws.max_row + 1):
            if k9_correct_ws.cell(row=row_num, column=column_num).value is None:
                label.append(0)
            else:
                label.append(1)
        label_list.append(label)

    # k10について
    for column_num in range(2, k10_correct_ws.max_column + 1):
        label = []
        for row_num in range(2, k10_correct_ws.max_row + 1):
            if k10_correct_ws.cell(row=row_num, column=column_num).value is None:
                label.append(0)
            else:
                label.append(1)
        label_list.append(label)

    # k12について
    for column_num in range(2, k12_correct_ws.max_column + 1):
        label = []
        for row_num in range(2, k12_correct_ws.max_row + 1):
            if k12_correct_ws.cell(row=row_num, column=column_num).value is None:
                label.append(0)
            else:
                label.append(1)
        label_list.append(label)

    # k13について
    for column_num in range(2, k13_correct_ws.max_column + 1):
        label = []
        for row_num in range(2, k13_correct_ws.max_row + 1):
            if k13_correct_ws.cell(row=row_num, column=column_num).value is None:
                label.append(0)
            else:
                label.append(1)
        label_list.append(label)

    # k14について
    for column_num in range(2, k14_correct_ws.max_column + 1):
        label = []
        for row_num in range(2, k14_correct_ws.max_row + 1):
            if k14_correct_ws.cell(row=row_num, column=column_num).value is None:
                label.append(0)
            else:
                label.append(1)
        label_list.append(label)

    # k15について
    for column_num in range(2, k15_correct_ws.max_column + 1):
        label = []
        for row_num in range(2, k15_correct_ws.max_row + 1):
            if k15_correct_ws.cell(row=row_num, column=column_num).value is None:
                label.append(0)
            else:
                label.append(1)
        label_list.append(label)

    # k16について
    for column_num in range(2, k16_correct_ws.max_column + 1):
        label = []
        for row_num in range(2, k16_correct_ws.max_row + 1):
            if k16_correct_ws.cell(row=row_num, column=column_num).value is None:
                label.append(0)
            else:
                label.append(1)
        label_list.append(label)

    # k17について
    for column_num in range(2, k17_correct_ws.max_column + 1):
        label = []
        for row_num in range(2, k17_correct_ws.max_row + 1):
            if k17_correct_ws.cell(row=row_num, column=column_num).value is None:
                label.append(0)
            else:
                label.append(1)
        label_list.append(label)

    # k18について
    for column_num in range(2, k18_correct_ws.max_column + 1):
        label = []
        for row_num in range(2, k18_correct_ws.max_row + 1):
            if k18_correct_ws.cell(row=row_num, column=column_num).value is None:
                label.append(0)
            else:
                label.append(1)
        label_list.append(label)

    # k19について
    for column_num in range(2, k19_correct_ws.max_column + 1):
        label = []
        for row_num in range(2, k19_correct_ws.max_row + 1):
            if k19_correct_ws.cell(row=row_num, column=column_num).value is None:
                label.append(0)
            else:
                label.append(1)
        label_list.append(label)

    # np_label_list = numerical_value.array(label_list)
    # numerical_value.save('tmp/np_label_list.npy', np_label_list)
    # new_label_list = numerical_value.load('tmp/np_label_list.npy').tolist()

    smart_se_list = Material.objects.filter(department='smart_se', type='slide').order_by('id')
    print('len(smart_se_list): {}'.format(len(smart_se_list)))
    print('len(label_list): {}'.format(len(label_list)))
    print('idを手動で合わせている処理です、注意してください。')
    itss_category_list = LearningStandard.objects.filter(classification='category').order_by('id')
    learning_standard_base_id = itss_category_list[0].id
    for smart_se_index, smart_se in enumerate(smart_se_list):
        for flg_index, flg in enumerate(label_list[smart_se_index]):
            if flg == 1:
                try:
                    correct_map = CorrectMap()
                    correct_map.material_id = smart_se.id
                    correct_map.learning_standard_id = flg_index + learning_standard_base_id
                    correct_map.save()
                except Exception as e:
                    print('正解マップ作成時のエラーです')

    return redirect('research:correct_map_list')


def make_sub_category_correct_map(request):
    """
    所定の場所にある正解マップ(excel)を読み込んで中分類の正解マップ(slide)を作成する

    Args:
        request: リクエストオブジェクト

    Returns:
        redirect
    """

    label_list = []

    for index in range(4, 20):
        if index == 5 or index == 11:
            continue
        correct_wb = load_workbook(
            'research/static/data/correct_data/smart_se/itss/sub_category/K{}_sub_category.xlsx'.format(index))
        correct_ws = correct_wb['中分類(31)']

        for column_num in range(2, correct_ws.max_column + 1):
            label = []
            for row_num in range(2, correct_ws.max_row + 1):
                if correct_ws.cell(row=row_num, column=column_num).value is None:
                    label.append(0)
                else:
                    label.append(1)
            label_list.append(label)

    smart_se_syllabus_list = Material.objects.filter(department='smart_se', type='slide').order_by('id')
    print('len(smart_se_syllabus_list): {}'.format(len(smart_se_syllabus_list)))
    print('len(label_list): {}'.format(len(label_list)))
    print('idを手動で合わせている処理です、注意してください。')
    itss_sub_category_list = LearningStandard.objects.filter(classification='sub_category').order_by('id')
    learning_standard_base_id = itss_sub_category_list[0].id
    for smart_se_syllabus_index, smart_se_syllabus in enumerate(smart_se_syllabus_list):
        for flg_index, flg in enumerate(label_list[smart_se_syllabus_index]):
            if flg == 1:
                try:
                    correct_map = CorrectMap()
                    correct_map.material_id = smart_se_syllabus.id
                    correct_map.learning_standard_id = flg_index + learning_standard_base_id
                    correct_map.save()
                except Exception as e:
                    print('正解マップ作成時のエラーです')

    return redirect('research:correct_map_list')


def make_category_correct_map_syllabus(request):
    """
    所定の場所にある正解マップ(excel)を読み込んで大分類の正解マップ(syllabus)を作成する

    Args:
        request: リクエストオブジェクト

    Returns:
        redirect
    """
    label_list = []

    for index in range(4, 20):
        if index == 5 or index == 11:
            continue
        correct_wb = load_workbook(
            'research/static/data/correct_data/smart_se/itss/category_for_syllabus/K{}_category_for_syllabus.xlsx'.format(
                index))
        correct_ws = correct_wb['大分類(13)']

        label = []
        for row_num in range(2, correct_ws.max_row + 1):
            if correct_ws.cell(row=row_num, column=2).value is None:
                label.append(0)
            else:
                label.append(1)
        label_list.append(label)

    smart_se_syllabus_list = Material.objects.filter(department='smart_se', type='syllabus').order_by('id')
    print('len(smart_se_syllabus_list): {}'.format(len(smart_se_syllabus_list)))
    print('len(label_list): {}'.format(len(label_list)))
    print('idを手動で合わせている処理です、注意してください。')
    itss_category_list = LearningStandard.objects.filter(classification='category').order_by('id')
    learning_standard_base_id = itss_category_list[0].id
    for smart_se_syllabus_index, smart_se_syllabus in enumerate(smart_se_syllabus_list):
        for flg_index, flg in enumerate(label_list[smart_se_syllabus_index]):
            if flg == 1:
                try:
                    correct_map = CorrectMap()
                    correct_map.material_id = smart_se_syllabus.id
                    correct_map.learning_standard_id = flg_index + learning_standard_base_id
                    correct_map.save()
                except Exception as e:
                    print('正解マップ作成時のエラーです')

    return redirect('research:correct_map_list')


def make_sub_category_correct_map_syllabus(request):
    """
    所定の場所にある正解マップ(excel)を読み込んで中分類の正解マップ(syllabus)を作成する

    Args:
        request: リクエストオブジェクト

    Returns:
        redirect
    """
    label_list = []

    for index in range(4, 20):
        if index == 5 or index == 11:
            continue
        correct_wb = load_workbook(
            'research/static/data/correct_data/smart_se/itss/sub_category_for_syllabus/K{}_sub_category_for_syllabus.xlsx'.format(
                index))
        correct_ws = correct_wb.active

        label = []
        for row_num in range(2, correct_ws.max_row + 1):
            if correct_ws.cell(row=row_num, column=2).value is None:
                label.append(0)
            else:
                label.append(1)
        label_list.append(label)

    smart_se_syllabus_list = Material.objects.filter(department='smart_se', type='syllabus').order_by('id')
    print('len(smart_se_syllabus_list): {}'.format(len(smart_se_syllabus_list)))
    print('len(label_list): {}'.format(len(label_list)))
    print('idを手動で合わせている処理です、注意してください。')
    itss_sub_category_list = LearningStandard.objects.filter(classification='sub_category').order_by('id')
    learning_standard_base_id = itss_sub_category_list[0].id
    for smart_se_syllabus_index, smart_se_syllabus in enumerate(smart_se_syllabus_list):
        for flg_index, flg in enumerate(label_list[smart_se_syllabus_index]):
            if flg == 1:
                try:
                    correct_map = CorrectMap()
                    correct_map.material_id = smart_se_syllabus.id
                    correct_map.learning_standard_id = flg_index + learning_standard_base_id
                    correct_map.save()
                except Exception as e:
                    print('正解マップ作成時のエラーです')

    return redirect('research:correct_map_list')


def correct_map_del_all(request):
    """
    正解のマッピングを全て削除する

    Args:
        request: リクエストオブジェクト

    Returns:
        redirect
    """
    all_correct_map = CorrectMap.objects.all().order_by('id')
    for correct_map in all_correct_map:
        correct_map.delete()
    return redirect('research:correct_map_list')


# 学習モデルのためのdictionaryに関するもの
def dictionary_list(request):
    """
    dictionaryのリストを表示する

    Args:
        request: リクエストオブジェクト

    Returns:
        render
    """
    database_dictionary = Dictionary.objects.all().order_by('id')
    page_obj = paginate_query(request, database_dictionary, 10)

    class StaticData:
        np = []
        embedding_model = []
        machine_learning_model = []
        dictionary = []

    static_data = StaticData()
    static_data.np = os.listdir('research/static/data/numerical_value')
    static_data.embedding_model = os.listdir('research/static/data/model/embedding_model')
    static_data.machine_learning_model = os.listdir('research/static/data/model/machine_learning_model')
    static_data.dictionary = os.listdir('research/static/data/dictionary')

    d = {
        'database_dictionary': database_dictionary,
        'static_data': static_data,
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
    dictionary = corpora.Dictionary.load_from_text('tmp/txt/dictionary.txt')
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


def delete_hitachi_correct_map(request):
    """
    日立に関するcorrect_mapを削除

    Args:
        request: リクエストオブジェクト

    Returns:
        redirect
    """
    correct_map_list = CorrectMap.objects.all().order_by('id')

    hitachi_category_list = LearningStandard.objects.filter(classification='hitachi_category')
    hitachi_sub_category_list = LearningStandard.objects.filter(classification='hitachi_sub_category')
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
