from django.shortcuts import redirect
from django.shortcuts import render
from openpyxl import load_workbook

from . import views
from ..models import CorrectMap
from ..models import Material, ITSS


def correct_map_list(request):
    """
    正解のマッピングリストを表示する

    Args:
        request: リクエストオブジェクト

    Returns:
        render
    """
    correct_map_list = CorrectMap.objects.all().order_by('id')
    page_obj = views.paginate_query(request, correct_map_list, 15)
    d = {
        "correct_map_list": correct_map_list,
        "page_obj": page_obj,
    }
    return render(request, 'research/correct_map.html', d)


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
    itss_category_list = ITSS.objects.filter(classification='category').order_by('id')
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
    itss_sub_category_list = ITSS.objects.filter(classification='sub_category').order_by('id')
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
    itss_category_list = ITSS.objects.filter(classification='category').order_by('id')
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
    itss_sub_category_list = ITSS.objects.filter(classification='sub_category').order_by('id')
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
