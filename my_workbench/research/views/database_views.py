import numpy as np
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.shortcuts import get_object_or_404, redirect
from django.shortcuts import render
from gensim import corpora
from openpyxl import load_workbook

from ..forms import DictionaryForm
from ..forms import EmbedMappingForm
from ..forms import MlMappingForm
from ..models import Dictionary
from ..models import ITSSCategory
from ..models import ITSSCategoryLectureByML
from ..models import ITSSCategoryLectureByNLP
from ..models import SmartSELecture
from ..models import CorrectMap


def ITSS_category(request):
    categories = ITSSCategory.objects.all().order_by('id')
    d = {
        'test': categories,
    }
    return render(request, 'research/itss_category_list.html', d)


def result_by_machine_learning(request):
    results_by_machine_learning = ITSSCategoryLectureByML.objects.all().order_by('id')
    d = {
        'results_by_machine_learning': results_by_machine_learning,
    }
    return render(request, 'research/ml_mapping_list.html', d)


def result_by_embedding(request):
    results_by_embedding = ITSSCategoryLectureByNLP.objects.all().order_by('id')
    d = {
        'results_by_embedding': results_by_embedding,
    }
    return render(request, 'research/embed_mapping_list.html', d)


def ml_mapping_edit(request, result_by_machine_learning_id=None):
    if result_by_machine_learning_id:
        result_by_machine_learning = get_object_or_404(ITSSCategoryLectureByML, pk=result_by_machine_learning_id)
    else:
        result_by_machine_learning = ITSSCategoryLectureByML()
    if request.method == 'POST':
        form = MlMappingForm(request.POST, instance=result_by_machine_learning)
        if form.is_valid():
            result_by_machine_learning = form.save(commit=False)
            result_by_machine_learning.save()
            return redirect('research:result_by_machine_learning')
    else:
        form = MlMappingForm(instance=result_by_machine_learning)
    return render(request, 'research/ml_mapping_edit.html',
                  dict(form=form, selected_id=result_by_machine_learning_id))


def ml_mapping_del(request, result_by_machine_learning_id):
    result_by_machine_learning = get_object_or_404(ITSSCategoryLectureByML, pk=result_by_machine_learning_id)
    result_by_machine_learning.delete()
    return redirect('research:result_by_machine_learning')


def ml_mapping_del_all(request):
    result_by_machine_learning = ITSSCategoryLectureByML.objects.all().order_by('id')
    for result in result_by_machine_learning:
        result.delete()
    return redirect('research:result_by_machine_learning')


def embed_mapping_edit(request, result_by_embedding_id=None):
    if result_by_embedding_id:
        result_by_embedding = get_object_or_404(ITSSCategoryLectureByNLP, pk=result_by_embedding_id)
    else:
        result_by_embedding = ITSSCategoryLectureByNLP()
    if request.method == 'POST':
        form = EmbedMappingForm(request.POST, instance=result_by_embedding)
        if form.is_valid():
            result_by_embedding = form.save(commit=False)
            result_by_embedding.save()
            return redirect('research:result_by_embedding')
    else:
        form = EmbedMappingForm(instance=result_by_embedding)
    return render(request, 'research/embed_mapping_edit.html',
                  dict(form=form, selected_id=result_by_embedding_id))


def embed_mapping_del(request, result_by_embedding_id):
    result_by_embedding = get_object_or_404(ITSSCategoryLectureByNLP, pk=result_by_embedding_id)
    result_by_embedding.delete()
    return redirect('research:result_by_embedding')


def embed_mapping_del_all(request):
    result_by_embedding = ITSSCategoryLectureByNLP.objects.all().order_by('id')
    for result in result_by_embedding:
        result.delete()
    return redirect('research:result_by_embedding')


def lecture_list(request):
    lectures = SmartSELecture.objects.all().order_by('id')
    d = {
        'lectures': lectures,
    }
    return render(request, 'research/lecture_list.html', d)


def dictionary_list(request):
    database_dictionary = Dictionary.objects.all().order_by('id')
    page_obj = paginate_query(request, database_dictionary, 15)
    d = {
        'database_dictionary': database_dictionary,
        'page_obj': page_obj
    }
    return render(request, 'research/dictionary_list.html', d)


def dictionary_edit(request, database_dictionary_id=None):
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
    database_dictionary = get_object_or_404(Dictionary, pk=database_dictionary_id)
    database_dictionary.delete()
    return redirect('research:dictionary_list')


def dictionary_del_all(request):
    all_database_dictionary = Dictionary.objects.all().order_by('id')
    for database_dictionary in all_database_dictionary:
        database_dictionary.delete()
    return redirect('research:dictionary_list')


def dictionary_make(request):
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


def paginate_query(request, queryset, count):
    paginator = Paginator(queryset, count)
    page = request.GET.get('page')
    try:
        page_obj = paginator.page(page)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)
    return page_obj


def correct_map_list(request):
    all_correct_map = CorrectMap.objects.all().order_by('id')
    page_obj = paginate_query(request, all_correct_map, 15)
    d = {
        "all_correct_map": all_correct_map,
        "page_obj": page_obj,
    }
    return render(request, 'research/correct_map.html', d)


# def correct_map_edit(request, correct_map_id=None):
#     if correct_map_id:
#         correct_map = get_object_or_404(Dictionary, pk=correct_map_id)
#     else:
#         correct_map = CorrectMap()
#     if request.method == 'POST':
#         form = CorrectMapForm(request.POST, instance=correct_map)
#         if form.is_valid():
#             correct_map = form.save(commit=False)
#             correct_map.save()
#             return redirect('research:correct_map_list')
#     else:
#         form = CorrectMapFOrm(instance=correct_map)
#     return render(request, 'research/correctmap_edit_html', dict(form=form, selected_id=correct_map_id))


# def correct_map_del(request, correct_map_id):


def correct_map_make(request):
    # ls_service = excel_service.LearningStandardService("research/static/data/xlsx/ITSS+_skill.xlsx",
    #                                         "research/static/data/xlsx/ITSS+_correct_mine.xlsx")
    # correct_wb = ls_service.get_correct_wb()

    ## トレインのデータの部分を作る処理と、トレインのラベルの部分を作る(持ってくる)処理は別でまとめた方がよさそう

    # 学習のために正解のラベル作成
    # correct_wb = self.ls_service.get_correct_wb()
    # correct_ws = correct_wb['大分類(13)']

    # 投げやりだけどk4からk10について
    k4_correct_wb = load_workbook('research/static/data/xlsx/correct_label/K4_category.xlsx')
    # k5_correct_wb = load_workbook('research/static/data/xlsx/correct_label/K5_category.xlsx')
    k6_correct_wb = load_workbook('research/static/data/xlsx/correct_label/K6_category.xlsx')
    k7_correct_wb = load_workbook('research/static/data/xlsx/correct_label/K7_category.xlsx')
    k8_correct_wb = load_workbook('research/static/data/xlsx/correct_label/K8_category.xlsx')
    k9_correct_wb = load_workbook('research/static/data/xlsx/correct_label/K9_category.xlsx')
    k10_correct_wb = load_workbook('research/static/data/xlsx/correct_label/K10_category.xlsx')

    k12_correct_wb = load_workbook('research/static/data/xlsx/correct_label/K12_category.xlsx')
    k13_correct_wb = load_workbook('research/static/data/xlsx/correct_label/K13_category.xlsx')
    k14_correct_wb = load_workbook('research/static/data/xlsx/correct_label/K14_category.xlsx')
    k15_correct_wb = load_workbook('research/static/data/xlsx/correct_label/K15_category.xlsx')
    k16_correct_wb = load_workbook('research/static/data/xlsx/correct_label/K16_category.xlsx')
    k17_correct_wb = load_workbook('research/static/data/xlsx/correct_label/K17_category.xlsx')
    k18_correct_wb = load_workbook('research/static/data/xlsx/correct_label/K18_category.xlsx')
    k19_correct_wb = load_workbook('research/static/data/xlsx/correct_label/K19_category.xlsx')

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

    # print(k4_correct_ws.max_column)
    # print(k4_correct_ws.max_row)
    # print(k6_correct_ws.max_column)
    # print(k6_correct_ws.max_row)
    # print(k7_correct_ws.max_column)
    # print(k7_correct_ws.max_row)
    # print(k8_correct_ws.max_column)
    # print(k8_correct_ws.max_row)
    # print(k9_correct_ws.max_column)
    # print(k9_correct_ws.max_row)
    # print(k10_correct_ws.max_column)
    # print(k10_correct_ws.max_row)

    # for column_num in range(2, correct_ws.max_column + 1):
    #     label = []
    #     for row_num in range(1, correct_ws.max_row + 1):
    #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
    #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
    #         if correct_ws.cell(row=row_num, column=column_num).value is None:
    #             label.append(0)
    #         else:
    #             label.append(1)
    #     label_list.append(label)

    # ひどいけどk4~k10まで同じ処理を書いておきます
    # k4について
    for column_num in range(2, k4_correct_ws.max_column + 1):
        label = []
        for row_num in range(2, k4_correct_ws.max_row + 1):
            # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
            #                                               correct_ws.cell(row=row_num, column=column_num).value))
            if k4_correct_ws.cell(row=row_num, column=column_num).value is None:
                label.append(0)
            else:
                label.append(1)
        label_list.append(label)

    # k5についてはやらないよ
    # k6について
    for column_num in range(2, k6_correct_ws.max_column + 1):
        label = []
        for row_num in range(2, k6_correct_ws.max_row + 1):
            # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
            #                                               correct_ws.cell(row=row_num, column=column_num).value))
            if k6_correct_ws.cell(row=row_num, column=column_num).value is None:
                label.append(0)
            else:
                label.append(1)
        label_list.append(label)

    # k7について
    for column_num in range(2, k7_correct_ws.max_column + 1):
        label = []
        for row_num in range(2, k7_correct_ws.max_row + 1):
            # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
            #                                               correct_ws.cell(row=row_num, column=column_num).value))
            if k7_correct_ws.cell(row=row_num, column=column_num).value is None:
                label.append(0)
            else:
                label.append(1)
        label_list.append(label)

    # k8について
    for column_num in range(2, k8_correct_ws.max_column + 1):
        label = []
        for row_num in range(2, k8_correct_ws.max_row + 1):
            # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
            #                                               correct_ws.cell(row=row_num, column=column_num).value))
            if k8_correct_ws.cell(row=row_num, column=column_num).value is None:
                label.append(0)
            else:
                label.append(1)
        label_list.append(label)

    # k9について
    for column_num in range(2, k9_correct_ws.max_column + 1):
        label = []
        for row_num in range(2, k9_correct_ws.max_row + 1):
            # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
            #                                               correct_ws.cell(row=row_num, column=column_num).value))
            if k9_correct_ws.cell(row=row_num, column=column_num).value is None:
                label.append(0)
            else:
                label.append(1)
        label_list.append(label)

    # k10について
    for column_num in range(2, k10_correct_ws.max_column + 1):
        label = []
        for row_num in range(2, k10_correct_ws.max_row + 1):
            # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
            #                                               correct_ws.cell(row=row_num, column=column_num).value))
            if k10_correct_ws.cell(row=row_num, column=column_num).value is None:
                label.append(0)
            else:
                label.append(1)
        label_list.append(label)

    # k12について
    for column_num in range(2, k12_correct_ws.max_column + 1):
        label = []
        for row_num in range(2, k12_correct_ws.max_row + 1):
            # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
            #                                               correct_ws.cell(row=row_num, column=column_num).value))
            if k12_correct_ws.cell(row=row_num, column=column_num).value is None:
                label.append(0)
            else:
                label.append(1)
        label_list.append(label)

    # k13について
    for column_num in range(2, k13_correct_ws.max_column + 1):
        label = []
        for row_num in range(2, k13_correct_ws.max_row + 1):
            # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
            #                                               correct_ws.cell(row=row_num, column=column_num).value))
            if k13_correct_ws.cell(row=row_num, column=column_num).value is None:
                label.append(0)
            else:
                label.append(1)
        label_list.append(label)

    # k14について
    for column_num in range(2, k14_correct_ws.max_column + 1):
        label = []
        for row_num in range(2, k14_correct_ws.max_row + 1):
            # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
            #                                               correct_ws.cell(row=row_num, column=column_num).value))
            if k14_correct_ws.cell(row=row_num, column=column_num).value is None:
                label.append(0)
            else:
                label.append(1)
        label_list.append(label)

    # k15について
    for column_num in range(2, k15_correct_ws.max_column + 1):
        label = []
        for row_num in range(2, k15_correct_ws.max_row + 1):
            # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
            #                                               correct_ws.cell(row=row_num, column=column_num).value))
            if k15_correct_ws.cell(row=row_num, column=column_num).value is None:
                label.append(0)
            else:
                label.append(1)
        label_list.append(label)

    # k16について
    for column_num in range(2, k16_correct_ws.max_column + 1):
        label = []
        for row_num in range(2, k16_correct_ws.max_row + 1):
            # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
            #                                               correct_ws.cell(row=row_num, column=column_num).value))
            if k16_correct_ws.cell(row=row_num, column=column_num).value is None:
                label.append(0)
            else:
                label.append(1)
        label_list.append(label)

    # k17について
    for column_num in range(2, k17_correct_ws.max_column + 1):
        label = []
        for row_num in range(2, k17_correct_ws.max_row + 1):
            # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
            #                                               correct_ws.cell(row=row_num, column=column_num).value))
            if k17_correct_ws.cell(row=row_num, column=column_num).value is None:
                label.append(0)
            else:
                label.append(1)
        label_list.append(label)

    # k18について
    for column_num in range(2, k18_correct_ws.max_column + 1):
        label = []
        for row_num in range(2, k18_correct_ws.max_row + 1):
            # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
            #                                               correct_ws.cell(row=row_num, column=column_num).value))
            if k18_correct_ws.cell(row=row_num, column=column_num).value is None:
                label.append(0)
            else:
                label.append(1)
        label_list.append(label)

    # k19について
    for column_num in range(2, k19_correct_ws.max_column + 1):
        label = []
        for row_num in range(2, k19_correct_ws.max_row + 1):
            # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
            #                                               correct_ws.cell(row=row_num, column=column_num).value))
            if k19_correct_ws.cell(row=row_num, column=column_num).value is None:
                label.append(0)
            else:
                label.append(1)
        label_list.append(label)

    np_label_list = np.array(label_list)
    np.save('tmp/np_label_list.npy', np_label_list)
    new_label_list = np.load('tmp/np_label_list.npy').tolist()

    # ここで最終的に答え(label)を決定
    label_train = new_label_list

    ###ここからがmakeの追記

    all_lecture = SmartSELecture.objects.all().order_by('id')

    for index_l, lecture in enumerate(all_lecture):
        for index_c, cell_flg in enumerate(label_train[index_l]):
            # print('index_l:{0}, index_c:{1}, label_train[index_l]:{2}, cell_flg:{3}'.format(index_l, index_c,
            #                                                                                 label_train[index_l],
            #                                                                                 cell_flg))
            if cell_flg is 1:
                try:
                    correct_map = CorrectMap()
                    correct_map.lecture_id = lecture.id
                    correct_map.itss_category_id = index_c + 1
                    correct_map.save()
                except Exception as e:
                    print('正解マップ作成時のエラーです')

    return redirect('research:correct_map')


def correct_map_del_all(request):
    all_correct_map = CorrectMap.objects.all().order_by('id')
    for correct_map in all_correct_map:
        correct_map.delete()
    return redirect('research:correct_map')
