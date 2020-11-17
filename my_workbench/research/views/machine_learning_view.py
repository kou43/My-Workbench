import datetime
import os

from django.shortcuts import render
from django.views import View

from research.forms import MachineLearningForm
from research.service import machine_learning_service

ml_service = machine_learning_service.MachineLearningService()


class MachineLearningView(View):
    def get(self, request):
        machine_learning_form = MachineLearningForm()

        class StaticData:
            numerical_value = {}
            machine_learning_model = {}

        static_data = StaticData()
        for name in os.listdir('research/static/data/numerical_value'):
            stat_result = os.stat('research/static/data/numerical_value/{}'.format(name))
            static_data.numerical_value[name] = datetime.datetime.fromtimestamp(stat_result.st_mtime)
        for name in os.listdir('research/static/data/model/machine_learning_model'):
            stat_result = os.stat('research/static/data/model/machine_learning_model/{}'.format(name))
            static_data.machine_learning_model[name] = datetime.datetime.fromtimestamp(stat_result.st_mtime)

        d = {
            'machine_learning_form': machine_learning_form,
            'static_data': static_data,
        }
        return render(request, 'research/machine_learning.html', d)

    def post(self, request):
        if request.POST.get('model_kind') == 'bow':
            learned_material_id_bow_list = ml_service.make_bow_itss_model()
            print(learned_material_id_bow_list)
        elif request.POST.get('model_kind') == 'embedding_learned':
            learned_material_id_embedding_list = ml_service.make_embedding_itss_model()
            print(learned_material_id_embedding_list)
        machine_learning_form = MachineLearningForm()

        class StaticData:
            numerical_value = {}
            machine_learning_model = {}

        static_data = StaticData()
        for name in os.listdir('research/static/data/numerical_value'):
            stat_result = os.stat('research/static/data/numerical_value/{}'.format(name))
            static_data.numerical_value[name] = datetime.datetime.fromtimestamp(stat_result.st_mtime)
        for name in os.listdir('research/static/data/model/machine_learning_model'):
            stat_result = os.stat('research/static/data/model/machine_learning_model/{}'.format(name))
            static_data.machine_learning_model[name] = datetime.datetime.fromtimestamp(stat_result.st_mtime)

        d = {
            'machine_learning_form': machine_learning_form,
            'static_data': static_data,
        }
        return render(request, 'research/machine_learning.html', d)

# def vec_average_ml(request):
#     if not os.path.exists('tmp/numerical_value/data_train_embed_all.npy') or not os.path.exists(
#             'tmp/numerical_value/label_train_all.npy'):
#         data_train = make_data_train_by_embed(trained_model)
#         np_data_train = np.array(data_train)
#         np.save('tmp/numerical_value/data_train_embed_all.npy', np_data_train)
#
#         ### ここまでがdata_trainの話、この後がlabel_trainの話
#
#         k4_correct_wb = load_workbook('research/static/data/xlsx/itss/K4_category.xlsx')
#         # k5_correct_wb = load_workbook('research/static/data/xlsx/itss/K5_category.xlsx')
#         k6_correct_wb = load_workbook('research/static/data/xlsx/itss/K6_category.xlsx')
#         k7_correct_wb = load_workbook('research/static/data/xlsx/itss/K7_category.xlsx')
#         k8_correct_wb = load_workbook('research/static/data/xlsx/itss/K8_category.xlsx')
#         k9_correct_wb = load_workbook('research/static/data/xlsx/itss/K9_category.xlsx')
#         k10_correct_wb = load_workbook('research/static/data/xlsx/itss/K10_category.xlsx')
#         # k11_correct_wb = load_workbook('research/static/data/xlsx/itss/K11_category.xlsx')
#         k12_correct_wb = load_workbook('research/static/data/xlsx/itss/K12_category.xlsx')
#         k13_correct_wb = load_workbook('research/static/data/xlsx/itss/K13_category.xlsx')
#         k14_correct_wb = load_workbook('research/static/data/xlsx/itss/K14_category.xlsx')
#         k15_correct_wb = load_workbook('research/static/data/xlsx/itss/K15_category.xlsx')
#         k16_correct_wb = load_workbook('research/static/data/xlsx/itss/K16_category.xlsx')
#         k17_correct_wb = load_workbook('research/static/data/xlsx/itss/K17_category.xlsx')
#         k18_correct_wb = load_workbook('research/static/data/xlsx/itss/K18_category.xlsx')
#         k19_correct_wb = load_workbook('research/static/data/xlsx/itss/K19_category.xlsx')
#
#         k4_correct_ws = k4_correct_wb['大分類(13)']
#         # k5_correct_ws = k5_correct_wb['大分類(13)']
#         k6_correct_ws = k6_correct_wb['大分類(13)']
#         k7_correct_ws = k7_correct_wb['大分類(13)']
#         k8_correct_ws = k8_correct_wb['大分類(13)']
#         k9_correct_ws = k9_correct_wb['大分類(13)']
#         k10_correct_ws = k10_correct_wb['大分類(13)']
#         # k11_correct_ws = k11_correct_wb['大分類(13)']
#         k12_correct_ws = k12_correct_wb['大分類(13)']
#         k13_correct_ws = k13_correct_wb['大分類(13)']
#         k14_correct_ws = k14_correct_wb['大分類(13)']
#         k15_correct_ws = k15_correct_wb['大分類(13)']
#         k16_correct_ws = k16_correct_wb['大分類(13)']
#         k17_correct_ws = k17_correct_wb['大分類(13)']
#         k18_correct_ws = k18_correct_wb['大分類(13)']
#         k19_correct_ws = k19_correct_wb['大分類(13)']
#
#         label_list = []
#         # k4について
#         for column_num in range(2, k4_correct_ws.max_column + 1):
#             label = []
#             for row_num in range(2, k4_correct_ws.max_row + 1):
#                 # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
#                 #                                               correct_ws.cell(row=row_num, column=column_num).value))
#                 if k4_correct_ws.cell(row=row_num, column=column_num).value is None:
#                     label.append(0)
#                 else:
#                     label.append(1)
#             label_list.append(label)
#         # k5についてはやらないよ
#         # k6について
#         for column_num in range(2, k6_correct_ws.max_column + 1):
#             label = []
#             for row_num in range(2, k6_correct_ws.max_row + 1):
#                 # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
#                 #                                               correct_ws.cell(row=row_num, column=column_num).value))
#                 if k6_correct_ws.cell(row=row_num, column=column_num).value is None:
#                     label.append(0)
#                 else:
#                     label.append(1)
#             label_list.append(label)
#         # k7について
#         for column_num in range(2, k7_correct_ws.max_column + 1):
#             label = []
#             for row_num in range(2, k7_correct_ws.max_row + 1):
#                 # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
#                 #                                               correct_ws.cell(row=row_num, column=column_num).value))
#                 if k7_correct_ws.cell(row=row_num, column=column_num).value is None:
#                     label.append(0)
#                 else:
#                     label.append(1)
#             label_list.append(label)
#         # k8について
#         for column_num in range(2, k8_correct_ws.max_column + 1):
#             label = []
#             for row_num in range(2, k8_correct_ws.max_row + 1):
#                 # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
#                 #                                               correct_ws.cell(row=row_num, column=column_num).value))
#                 if k8_correct_ws.cell(row=row_num, column=column_num).value is None:
#                     label.append(0)
#                 else:
#                     label.append(1)
#             label_list.append(label)
#         # k9について
#         for column_num in range(2, k9_correct_ws.max_column + 1):
#             label = []
#             for row_num in range(2, k9_correct_ws.max_row + 1):
#                 # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
#                 #                                               correct_ws.cell(row=row_num, column=column_num).value))
#                 if k9_correct_ws.cell(row=row_num, column=column_num).value is None:
#                     label.append(0)
#                 else:
#                     label.append(1)
#             label_list.append(label)
#         # k10について
#         for column_num in range(2, k10_correct_ws.max_column + 1):
#             label = []
#             for row_num in range(2, k10_correct_ws.max_row + 1):
#                 # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
#                 #                                               correct_ws.cell(row=row_num, column=column_num).value))
#                 if k10_correct_ws.cell(row=row_num, column=column_num).value is None:
#                     label.append(0)
#                 else:
#                     label.append(1)
#             label_list.append(label)
#         # k11についてもやらないよ
#         # k12について
#         for column_num in range(2, k12_correct_ws.max_column + 1):
#             label = []
#             for row_num in range(2, k12_correct_ws.max_row + 1):
#                 # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
#                 #                                               correct_ws.cell(row=row_num, column=column_num).value))
#                 if k12_correct_ws.cell(row=row_num, column=column_num).value is None:
#                     label.append(0)
#                 else:
#                     label.append(1)
#             label_list.append(label)
#         # k13について
#         for column_num in range(2, k13_correct_ws.max_column + 1):
#             label = []
#             for row_num in range(2, k13_correct_ws.max_row + 1):
#                 # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
#                 #                                               correct_ws.cell(row=row_num, column=column_num).value))
#                 if k13_correct_ws.cell(row=row_num, column=column_num).value is None:
#                     label.append(0)
#                 else:
#                     label.append(1)
#             label_list.append(label)
#         # k14について
#         for column_num in range(2, k14_correct_ws.max_column + 1):
#             label = []
#             for row_num in range(2, k14_correct_ws.max_row + 1):
#                 # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
#                 #                                               correct_ws.cell(row=row_num, column=column_num).value))
#                 if k14_correct_ws.cell(row=row_num, column=column_num).value is None:
#                     label.append(0)
#                 else:
#                     label.append(1)
#             label_list.append(label)
#         # k15について
#         for column_num in range(2, k15_correct_ws.max_column + 1):
#             label = []
#             for row_num in range(2, k15_correct_ws.max_row + 1):
#                 # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
#                 #                                               correct_ws.cell(row=row_num, column=column_num).value))
#                 if k15_correct_ws.cell(row=row_num, column=column_num).value is None:
#                     label.append(0)
#                 else:
#                     label.append(1)
#             label_list.append(label)
#         # k16について
#         for column_num in range(2, k16_correct_ws.max_column + 1):
#             label = []
#             for row_num in range(2, k16_correct_ws.max_row + 1):
#                 # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
#                 #                                               correct_ws.cell(row=row_num, column=column_num).value))
#                 if k16_correct_ws.cell(row=row_num, column=column_num).value is None:
#                     label.append(0)
#                 else:
#                     label.append(1)
#             label_list.append(label)
#         # k17について
#         for column_num in range(2, k17_correct_ws.max_column + 1):
#             label = []
#             for row_num in range(2, k17_correct_ws.max_row + 1):
#                 if k17_correct_ws.cell(row=row_num, column=column_num).value is None:
#                     label.append(0)
#                 else:
#                     label.append(1)
#             label_list.append(label)
#         # k18について
#         for column_num in range(2, k18_correct_ws.max_column + 1):
#             label = []
#             for row_num in range(2, k18_correct_ws.max_row + 1):
#                 if k18_correct_ws.cell(row=row_num, column=column_num).value is None:
#                     label.append(0)
#                 else:
#                     label.append(1)
#             label_list.append(label)
#
#         # k19について
#         for column_num in range(2, k19_correct_ws.max_column + 1):
#             label = []
#             for row_num in range(2, k19_correct_ws.max_row + 1):
#                 if k19_correct_ws.cell(row=row_num, column=column_num).value is None:
#                     label.append(0)
#                 else:
#                     label.append(1)
#             label_list.append(label)
#
#         ### label_listを保存しているけど、ここまでの処理はいらない本当は
#         np_label_list = np.array(label_list)
#         np.save('tmp/numerical_value/label_train_all.npy', np_label_list)
#
#         label_train = np.load('tmp/numerical_value/label_train_all.npy').tolist()
#
#     else:
#         # dictionary = corpora.Dictionary.load_from_text('tmp/txt/k4_k19_dictionary.txt')
#         # dictionary = corpora.Dictionary.load_from_text('tmp/txt/k4_k6_dictionary.txt')
#         # # data_train = numerical_value.load('tmp/np_dense_list.npy').tolist()
#         # label_train = numerical_value.load('tmp/np_label_list_k46.npy').tolist()
#         label_train = np.load('tmp/numerical_value/label_train_all.npy').tolist()
#         data_train = np.load('tmp/numerical_value/data_train_embed_all.npy').tolist()
#
#     # X_train, X_test, y_train, y_test = train_test_split(data_train, label_train, random_state=0, test_size=0.1)
#     X_train, X_test, y_train, y_test = train_test_split(data_train, label_train, test_size=0.1)
#
#     data_train_number = list(range(0, len(data_train)))
#     label_train_number = list(range(0, len(label_train)))
#
#     # これはランダム用
#     # X_train_number, X_test_number, y_train_number, y_test_number = train_test_split(data_train_number, label_train_number, test_size=0.1)
#     # これはランダム用
#
#     # これは固定用
#     test_number = [40, 9, 56, 19, 43, 45, 29, 32, 15, 20]
#     X_test_number = test_number
#     y_test_number = test_number
#     X_train_number = list(range(0, len(data_train)))
#     y_train_number = list(range(0, len(data_train)))
#     for number in test_number:
#         X_train_number.remove(number)
#     for number in test_number:
#         y_train_number.remove(number)
#     # これは固定用
#
#     new_X_train = []
#     new_X_test = []
#     new_y_train = []
#     new_y_test = []
#
#     for number in X_train_number:
#         new_X_train.append(data_train[number])
#     for number in X_test_number:
#         new_X_test.append(data_train[number])
#     for number in y_train_number:
#         new_y_train.append(label_train[number])
#     for number in y_test_number:
#         new_y_test.append(label_train[number])
#
#     print(len(new_X_train), len(new_y_train), len(new_X_test), len(new_y_test))
#     print('テストに使っているスライドのindex(0始まり)は、{}'.format(X_test_number))
#
#     ## ここからnewと入れ替えてみる
#     estimator = RandomForestClassifier(random_state=0)
#     estimator.fit(new_X_train, new_y_train)
#     print('学習しました')
#
#     tn_all, fp_all, fn_all, tp_all = 0, 0, 0, 0
#
#     number_count = 0
#
#     predict_list = estimator.predict(new_X_test)
#     for predict, correct_result in zip(predict_list, new_y_test):
#         number_count += 1
#         tn, fp, fn, tp = confusion_matrix(correct_result, predict).ravel()
#         tn_all += tn
#         fp_all += fp
#         fn_all += fn
#         tp_all += tp
#
#         for index, cell in enumerate(predict):
#             if cell == 1:
#                 ml_result_model = ITSSCategoryLectureByML()
#                 ml_result_model.lecture_id = y_test_number[number_count - 1] + 9
#                 ml_result_model.itss_category_id = index + 1
#                 ml_result_model.save()
#
#     if tp_all + fp_all != 0:
#         precision = tp_all / (tp_all + fp_all)  # precision 打った正解予想のうち当たっている率、正確性
#     else:
#         precision = 0
#     if tp_all + fn_all != 0:
#         recall = tp_all / (tp_all + fn_all)  # 本当はマークされるべき部分のうち、実際に指摘できた率、再現性
#     else:
#         recall = 0
#     if recall + precision != 0:
#         f_measure = 2 * recall * precision / (recall + precision)  # f値はprecisionとrecallのバランスを表す指標
#     else:
#         f_measure = 0
#
#     print('tn:{0}, fp:{1}, fn:{2}, tp:{3}'.format(tn_all, fp_all, fn_all, tp_all))
#     print('precision:{0}, recall:{1}, f_measure:{2}'.format(precision, recall, f_measure))
#
#     mapping_form = MappingForm()
#
#     d = {
#         'form': mapping_form,
#         'ml_kind': 'embedによるML',
#         'tn': tn_all,
#         'fp': fp_all,
#         'fn': fn_all,
#         'tp': tp_all,
#         'precision': precision,
#         'recall': recall,
#         'f_measure': f_measure,
#     }
#
#     return render(request, 'research/mapping.html', d)
#
#
# def make_embed_ml(request):
#     if not os.path.exists('tmp/txt/all_words.txt') or not os.path.exists('tmp/numerical_value/data_train_make_embed_all.npy'):
#         k4_documents_list = prepro_service.load_directory('research/static/data/pptx/K4')
#         # k5_documents_list = prepro_service.load_directory('research/static/data/pptx/K5')
#         k6_documents_list = prepro_service.load_directory('research/static/data/pptx/K6')
#         k7_documents_list = prepro_service.load_directory('research/static/data/pptx/K7')
#         k8_documents_list = prepro_service.load_directory('research/static/data/pptx/K8')
#         k9_documents_list = prepro_service.load_directory('research/static/data/pptx/K9')
#         k10_documents_list = prepro_service.load_directory('research/static/data/pptx/K10')
#         # k11_documents_list = prepro_service.load_directory('research/static/data/pptx/K11')
#         k12_documents_list = prepro_service.load_directory('research/static/data/pptx/K12')
#         k13_documents_list = prepro_service.load_directory('research/static/data/pptx/K13')
#         k14_documents_list = prepro_service.load_directory('research/static/data/pptx/K14')
#         k15_documents_list = prepro_service.load_directory('research/static/data/pptx/K15')
#         k16_documents_list = prepro_service.load_directory('research/static/data/pptx/K16')
#         k17_documents_list = prepro_service.load_directory('research/static/data/pptx/K17')
#         k18_documents_list = prepro_service.load_directory('research/static/data/pptx/K18')
#         k19_documents_list = prepro_service.load_directory('research/static/data/pptx/K19')
#
#         all_documents_list = k4_documents_list + k6_documents_list + k7_documents_list + k8_documents_list \
#                              + k9_documents_list + k10_documents_list + k12_documents_list + k13_documents_list \
#                              + k14_documents_list + k15_documents_list + k16_documents_list + k17_documents_list + \
#                              k18_documents_list + k19_documents_list
#
#         all_texts_list = []
#         for documents in all_documents_list:
#             texts = preprocessing(documents)
#             all_texts_list.append(texts)
#
#         with open('tmp/txt/all_words.txt', 'w') as f:
#             for texts in all_texts_list:
#                 words = [word for text in texts for word in text]
#                 f.write(' '.join(words))
#
#         sentences = word2vec.Text8Corpus('tmp/txt/all_words.txt')
#         new_model = word2vec.Word2Vec(sentences, size=300, window=50, workers=4)
#
#         data_train = make_data_train_by_embed(new_model)
#         np_data_train = np.array(data_train)
#         np.save('tmp/numerical_value/data_train_make_embed_all.npy', np_data_train)
#         label_train = np.load('tmp/numerical_value/label_train_all.npy').tolist()
#
#     else:
#         data_train = np.load('tmp/numerical_value/data_train_make_embed_all.npy').tolist()
#         label_train = np.load('tmp/numerical_value/label_train_all.npy').tolist()
#
#     # X_train, X_test, y_train, y_test = train_test_split(data_train, label_train, random_state=0, test_size=0.1)
#     # X_train, X_test, y_train, y_test = train_test_split(new_data_train, label_train, test_size=0.1)
#
#     # これは固定用
#     test_number = [40, 9, 56, 19, 43, 45, 29, 32, 15, 20]
#     X_test_number = test_number
#     y_test_number = test_number
#     X_train_number = list(range(0, len(data_train)))
#     y_train_number = list(range(0, len(data_train)))
#     for number in test_number:
#         X_train_number.remove(number)
#     for number in test_number:
#         y_train_number.remove(number)
#     # これは固定用
#
#     new_X_train = []
#     new_X_test = []
#     new_y_train = []
#     new_y_test = []
#
#     for number in X_train_number:
#         new_X_train.append(data_train[number])
#     for number in X_test_number:
#         new_X_test.append(data_train[number])
#     for number in y_train_number:
#         new_y_train.append(label_train[number])
#     for number in y_test_number:
#         new_y_test.append(label_train[number])
#
#     print(len(new_X_train), len(new_y_train), len(new_X_test), len(new_y_test))
#     print('テストに使っているスライドのindex(0始まり)は、{}'.format(X_test_number))
#
#     ## ここからnewと入れ替えてみる
#     estimator = RandomForestClassifier(random_state=0)
#     estimator.fit(new_X_train, new_y_train)
#     print('学習しました')
#
#     tn_all, fp_all, fn_all, tp_all = 0, 0, 0, 0
#
#     number_count = 0
#     predict_list = estimator.predict(new_X_test)
#     for predict, correct_result in zip(predict_list, new_y_test):
#         number_count += 1
#         tn, fp, fn, tp = confusion_matrix(correct_result, predict).ravel()
#         tn_all += tn
#         fp_all += fp
#         fn_all += fn
#         tp_all += tp
#
#         for index, cell in enumerate(predict):
#             if cell == 1:
#                 ml_result_model = ITSSCategoryLectureByML()
#                 ml_result_model.lecture_id = y_test_number[number_count - 1] + 9
#                 ml_result_model.itss_category_id = index + 1
#                 ml_result_model.save()
#
#     if tp_all + fp_all != 0:
#         precision = tp_all / (tp_all + fp_all)  # precision 打った正解予想のうち当たっている率、正確性
#     else:
#         precision = 0
#     if tp_all + fn_all != 0:
#         recall = tp_all / (tp_all + fn_all)  # 本当はマークされるべき部分のうち、実際に指摘できた率、再現性
#     else:
#         recall = 0
#     if recall + precision != 0:
#         f_measure = 2 * recall * precision / (recall + precision)  # f値はprecisionとrecallのバランスを表す指標
#     else:
#         f_measure = 0
#
#     print('tn:{0}, fp:{1}, fn:{2}, tp:{3}'.format(tn_all, fp_all, fn_all, tp_all))
#     print('precision:{0}, recall:{1}, f_measure:{2}'.format(precision, recall, f_measure))
#
#     mapping_form = MappingForm()
#
#     d = {
#         'form': mapping_form,
#         'ml_kind': 'embedによるML',
#         'tn': tn_all,
#         'fp': fp_all,
#         'fn': fn_all,
#         'tp': tp_all,
#         'precision': precision,
#         'recall': recall,
#         'f_measure': f_measure,
#     }
#     return render(request, 'research/mapping.html', d)
#
#
# def add_embed_ml(request):
#     if not os.path.exists('tmp/numerical_value/data_train_add_embed_all.npy'):
#         # k4_documents_list = prepro_service.load_directory('research/static/data/pptx/K4')
#         # # k5_documents_list = prepro_service.load_directory('research/static/data/pptx/K5')
#         # k6_documents_list = prepro_service.load_directory('research/static/data/pptx/K6')
#         # k7_documents_list = prepro_service.load_directory('research/static/data/pptx/K7')
#         # k8_documents_list = prepro_service.load_directory('research/static/data/pptx/K8')
#         # k9_documents_list = prepro_service.load_directory('research/static/data/pptx/K9')
#         # k10_documents_list = prepro_service.load_directory('research/static/data/pptx/K10')
#         # # k11_documents_list = prepro_service.load_directory('research/static/data/pptx/K11')
#         # k12_documents_list = prepro_service.load_directory('research/static/data/pptx/K12')
#         # k13_documents_list = prepro_service.load_directory('research/static/data/pptx/K13')
#         # k14_documents_list = prepro_service.load_directory('research/static/data/pptx/K14')
#         # k15_documents_list = prepro_service.load_directory('research/static/data/pptx/K15')
#         # k16_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K16')
#         # k17_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K17')
#         # k18_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K18')
#         # k19_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K19')
#         #
#         # all_documents_list = k4_documents_list + k6_documents_list + k7_documents_list + k8_documents_list \
#         #                      + k9_documents_list + k10_documents_list + k12_documents_list + k13_documents_list \
#         #                      + k14_documents_list + k15_documents_list + k16_documents_list + k17_documents_list + \
#         #                      k18_documents_list + k19_documents_list
#         #
#         # all_texts_list = []
#         # for documents in all_documents_list:
#         #     texts = preprocessing(documents)
#         #     all_texts_list.append(texts)
#         #
#         # with open('tmp/txt/all_words.txt', 'w', encoding='utf_8') as f:
#         #     word_list = []
#         #     for texts in all_texts_list:
#         #         words = [word for text in texts for word in text]
#         #         word_list += words
#         #         f.write(' '.join(words))
#
#         ####いまだけね#####
#         with open('tmp/txt/all_words.txt', 'r', encoding='utf_8') as f:
#             document = f.read()
#             word_list = list(set(document.split()))
#         ####いまだけね#####
#
#         # 学習の方法は要検討
#         sentences = word2vec.Text8Corpus('tmp/txt/all_words.txt')
#         made_model = word2vec.Word2Vec(sentences, size=300, window=50, workers=4)
#         made_model.save('tmp/model/made_model.model')
#
#         made_word_vec_model = made_model.wv
#         made_word_vec_model.save_word2vec_format('tmp/model/made_vec_model.vec')
#         for index, word in enumerate(word_list):
#             print('{0} / {1}'.format(index, len(word_list)))
#             try:
#                 trained_model.add(word, made_word_vec_model[word])
#             except Exception as e:
#                 pass
#                 # print(word)
#         mixed_vec_model = trained_model
#         mixed_vec_model.save('tmp/model/mixed_vec_model.vec')
#         # mixed_vec_model = gensim.models.KeyedVectors.load_word2vec_format('tmp/model/mixed_vec_model.vec')
#
#         data_train = make_data_train_by_embed(mixed_vec_model)
#         np_data_train = np.array(data_train)
#         np.save('tmp/numerical_value/data_train_add_embed_all.npy', np_data_train)
#         label_train = np.load('tmp/numerical_value/label_train_all.npy').tolist()
#
#     else:
#         data_train = np.load('tmp/numerical_value/data_train_add_embed_all.npy').tolist()
#         label_train = np.load('tmp/numerical_value/label_train_all.npy').tolist()
#
#     # X_train, X_test, y_train, y_test = train_test_split(data_train, label_train, random_state=0, test_size=0.1)
#     # X_train, X_test, y_train, y_test = train_test_split(new_data_train, label_train, test_size=0.1)
#
#     # これは固定用
#     test_number = [40, 9, 56, 19, 43, 45, 29, 32, 15, 20]
#     X_test_number = test_number
#     y_test_number = test_number
#     X_train_number = list(range(0, len(data_train)))
#     y_train_number = list(range(0, len(data_train)))
#     for number in test_number:
#         X_train_number.remove(number)
#     for number in test_number:
#         y_train_number.remove(number)
#     # これは固定用
#
#     new_X_train = []
#     new_X_test = []
#     new_y_train = []
#     new_y_test = []
#
#     for number in X_train_number:
#         new_X_train.append(data_train[number])
#     for number in X_test_number:
#         new_X_test.append(data_train[number])
#     for number in y_train_number:
#         new_y_train.append(label_train[number])
#     for number in y_test_number:
#         new_y_test.append(label_train[number])
#
#     print(len(new_X_train), len(new_y_train), len(new_X_test), len(new_y_test))
#     print('テストに使っているスライドのindex(0始まり)は、{}'.format(X_test_number))
#
#     ## ここからnewと入れ替えてみる
#     estimator = RandomForestClassifier(random_state=0)
#     estimator.fit(new_X_train, new_y_train)
#     print('学習しました')
#
#     tn_all, fp_all, fn_all, tp_all = 0, 0, 0, 0
#
#     number_count = 0
#     predict_list = estimator.predict(new_X_test)
#     for predict, correct_result in zip(predict_list, new_y_test):
#         number_count += 1
#         tn, fp, fn, tp = confusion_matrix(correct_result, predict).ravel()
#         tn_all += tn
#         fp_all += fp
#         fn_all += fn
#         tp_all += tp
#
#         for index, cell in enumerate(predict):
#             if cell == 1:
#                 ml_result_model = ITSSCategoryLectureByML()
#                 ml_result_model.lecture_id = y_test_number[number_count - 1] + 9
#                 ml_result_model.itss_category_id = index + 1
#                 ml_result_model.save()
#
#     if tp_all + fp_all != 0:
#         precision = tp_all / (tp_all + fp_all)  # precision 打った正解予想のうち当たっている率、正確性
#     else:
#         precision = 0
#     if tp_all + fn_all != 0:
#         recall = tp_all / (tp_all + fn_all)  # 本当はマークされるべき部分のうち、実際に指摘できた率、再現性
#     else:
#         recall = 0
#     if recall + precision != 0:
#         f_measure = 2 * recall * precision / (recall + precision)  # f値はprecisionとrecallのバランスを表す指標
#     else:
#         f_measure = 0
#
#     print('tn:{0}, fp:{1}, fn:{2}, tp:{3}'.format(tn_all, fp_all, fn_all, tp_all))
#     print('precision:{0}, recall:{1}, f_measure:{2}'.format(precision, recall, f_measure))
#
#     mapping_form = MappingForm()
#
#     d = {
#         'form': mapping_form,
#         'ml_kind': 'embedによるML',
#         'tn': tn_all,
#         'fp': fp_all,
#         'fn': fn_all,
#         'tp': tp_all,
#         'precision': precision,
#         'recall': recall,
#         'f_measure': f_measure,
#     }
#
#     return render(request, 'research/mapping.html', d)


# def make_data_train_by_embed(model):
#     k4_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K4')
#     # k5_documents_list = self.prepro_service.load_by_directory('research/static/data/pptx/K5')
#     k6_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K6')
#     k7_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K7')
#     k8_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K8')
#     k9_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K9')
#     k10_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K10')
#     # k11_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K11')
#     k12_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K12')
#     k13_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K13')
#     k14_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K14')
#     k15_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K15')
#     k16_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K16')
#     k17_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K17')
#     k18_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K18')
#     k19_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K19')
#
#     all_documents_list = k4_documents_list + k6_documents_list + k7_documents_list + k8_documents_list \
#                          + k9_documents_list + k10_documents_list + k12_documents_list + k13_documents_list \
#                          + k14_documents_list + k15_documents_list + k16_documents_list + k17_documents_list + k18_documents_list + k19_documents_list
#
#     all_texts_list = []
#     for documents in all_documents_list:
#         texts = preprocessing(documents)
#         all_texts_list.append(texts)
#
#     # all_texts = [text for texts in all_texts_list for text in texts]
#
#     # dictionary = corpora.Dictionary(all_texts)
#     # dictionary.save_as_text('tmp/txt/k4_k19_dictionary.txt')
#
#     ###ここまでの処理で出てきたdictionaryとall_texts_listは出力してあるので毎回実行する必要はない###
#
#     # dictionary = corpora.Dictionary.load_from_text('tmp/txt/k4_k19_dictionary.txt')
#     # all_texts_list = yomikomi
#     # all_texts_listは3次元のリスト、41個のスライドについて、それぞれが持っている文章の数だけのリストがあり、最終的な要素は単語(名詞)
#
#     dense_list = []
#
#     slide_list = [[word for text in texts for word in text] for texts in all_texts_list]
#
#     print(slide_list)
#
#     # for texts_list in all_texts_list:
#
#     # for slide in slide_list:
#     #     print(len(slide))
#
#     words_max = max([len(slide) for slide in slide_list])
#
#     print('maxは{}です'.format(words_max))
#
#     slide_vector_list = []
#     for slide in slide_list:
#         vector_list = []
#         for word in slide:
#             vector_list.append(char_service_learned.word_2_vec(word, model).tolist())
#         slide_vector_list.append(vector_list)
#
#     print('92 = {}'.format(len(slide_vector_list)))
#     print('1000 = {}'.format(len(slide_vector_list[0])))
#     print('300 = {}'.format(len(slide_vector_list[0][0])))
#     # print('ベクトル = {}'.format(slide_vector_list[0][0]))
#     # print(slide_vector_list)
#
#     ###ここまでは正しい
#
#     np_slide_vector_list = np.array(slide_vector_list)
#     np.save('tmp/np_slide_vector_list', np_slide_vector_list)
#
#     # print(all_texts_list)
#
#     # all_texts_vector_list = []
#     # for texts in all_texts_list:
#     #     texts_vector_list = []
#     #     for text in texts:
#     #         for word in text:
#     #             # print(word)
#     #             texts_vector_list.append(self.char_service.word_2_vec(word))
#     #     all_texts_vector_list.append(texts_vector_list)
#     #
#     # np_all_texts_vector_list = numerical_value.array(all_texts_vector_list)
#     # numerical_value.save('tmp/np_all_texts_vector_list.npy', np_all_texts_vector_list)
#     #
#     # print(np_all_texts_vector_list)
#     #
#     # sleep(10)
#
#     # np_slide_vector_list = numerical_value.array(slide_vector_list)
#     # print(np_slide_vector_list)
#     # numerical_value.save('tmp/np_slide_vector_list.npy', np_slide_vector_list)
#
#     padded_slide_vector_list = []
#     for slide in slide_vector_list:
#         padded_slide_vector = slide
#         for i in range(0, words_max - len(slide)):
#             zero_vec = np.zeros(300, dtype="float32")
#             padded_slide_vector.append(zero_vec)
#         padded_slide_vector_list.append(padded_slide_vector)
#
#     for padded_slide_vector in padded_slide_vector_list:
#         print('92回maxと同じ数字が出てくると良い')
#         print(len(padded_slide_vector))
#
#     np_padded_slide_vector_list = np.array(padded_slide_vector_list)
#     np.save('tmp/np_padded_slide_vector_list', np_padded_slide_vector_list)
#     # np_padded_slide_vector_list = numerical_value.array(map(lambda x: x + [0] * (words_max - len(x)), slide_vector_list))
#     # numerical_value.save('tmp/np_padded_slide_vector_list.npy', np_padded_slide_vector_list)
#
#     # padded_slide_vector_list = np_padded_slide_vector_list.tolist()
#     # print('14 = {}'.format(len(padded_slide_vector_list)))
#     # print('')
#
#     # l = max(map(len, all_texts_vector_list))
#     # np_padded_all_texts_vector_list = numerical_value.array(map(lambda x: x + [0] * (l - len(x)), all_texts_vector_list))
#
#     # numerical_value.save('tmp/np_padded_all_texts_vector_list.npy', np_padded_all_texts_vector_list)
#     #
#     # print(np_padded_all_texts_vector_list)
#
#     ###all_texts_listは日本語を含んでいるのでnpにはできない、しかしall_texts_listは92の長さの正しいリストなので
#     ###これを元にベクトル化して、そしたらnpとして保存しよう
#
#     # np_all_texts_list = numerical_value.array(all_texts_list)
#     # numerical_value.save('tmp/np_all_texts_list.npy', np_all_texts_list)
#     # for texts in all_texts_list:
#     #     words = [word for text in texts for word in text]
#     #     dense = list(matutils.corpus2dense([dictionary.doc2bow(words)], num_terms=len(dictionary)).T[0])
#     #     dense_list.append(dense)
#
#     # else:
#     #     # all_texts_list = numerical_value.load('tmp/np_all_texts_list.npy', allow_pickle=True).tolist()
#     #     # print(all_texts_list)
#     #     print('check')
#     #     all_texts_vector_list = numerical_value.load('tmp/np_slide_vector_list.npy').tolist()
#     #     print(all_texts_vector_list)
#     #     # padded_all_texts_vector_list = numerical_value.load('tmp/np_padded_all_texts_vector_list.npy').tolist()
#     #     # print(padded_all_texts_vector_list)
#
#     # 多次元listをsaveしてみる
#     # np_dense_list = numerical_value.array(dense_list)
#     # numerical_value.save('tmp/np_dense_list.npy', np_dense_list)
#     # new_dense_list = numerical_value.load('tmp/np_dense_list.npy').tolist()
#
#     feature_vec_list = []
#     for slide_vector in slide_vector_list:
#         feature_vec = np.zeros(300, dtype='float32')
#         word_count = 0
#         for vec in slide_vector:
#             word_count += 1
#             feature_vec = np.add(feature_vec, np.array(vec))
#         feature_vec = np.divide(feature_vec, word_count)
#         feature_vec_list.append(feature_vec)
#
#     data_train = feature_vec_list
#     return data_train
#
#
# def predict_with_trained_embed_model(texts):
#     """
#
#     Args:
#         texts: マッピングするtexts(2次元のlist)
#
#     Returns:
#
#     """
#     dictionary = corpora.Dictionary(texts)
#     # textsをbowしたコーパスを作成、保存
#     corpus = list(map(dictionary.doc2bow, texts))
#     # tf_idf modelの生成
#     model = models.TfidfModel(corpus)
#     # corpusへのモデル適用
#     corpus_tf_idf = model[corpus]
#
#     # id->単語へ変換
#     texts_tf_idf = []
#     for doc in corpus_tf_idf:
#         text_tf_idf = []
#         for word in doc:
#             text_tf_idf.append([dictionary[word[0]], word[1]])
#         texts_tf_idf.append(text_tf_idf)
#
#     words_with_tfidf = [flatter for inner in texts_tf_idf for flatter in inner]
#
#     categories = ITSS.objects.all().order_by('id')
#
#     predict_list = [0] * 13
#     for category in categories:
#         print("row_num: {0} / {1}".format(category.id, 13))
#         similar_count = 0
#         skill_document = category.category
#         skill_text = prepro_service.preprocess_document(skill_document)
#
#         # 1つのスキルの単語で回す
#         for skill_word in skill_text:
#             skill_vec = char_service_learned.word_2_vec(skill_word, trained_model)
#             if np.allclose(skill_vec, np.zeros(300, dtype="float32")):
#                 continue
#             # 1つのスライドの全ての単語で回す
#             for word_with_tfidf in words_with_tfidf:
#                 prs_vec = char_service_learned.word_2_vec(word_with_tfidf[0], trained_model)
#                 if np.allclose(prs_vec, np.zeros(300, dtype="float32")):
#                     continue
#                 similarity = 1 - spatial.distance.cosine(skill_vec, prs_vec)
#
#                 if 0.70 <= similarity:
#                     # similar_count += word_with_tfidf[1] * similarity
#                     similar_count += 1
#
#         if similar_count >= 15:
#             predict_list[category.id - 1] = 1
#
#     return predict_list


# def one_hot_ml_with_wighting(request):
#     if not os.path.exists('tmp/numerical_value/data_train_bow_all_pptx.npy'):
#         k4_documents_list = prepro_service.load_directory_with_bold('research/static/data/pptx/K4')
#         k6_documents_list = prepro_service.load_directory_with_bold('research/static/data/pptx/K6')
#         # k5_documents_list = self.prepro_service.load_directory('research/static/data/pptx/K5')
#         k7_documents_list = prepro_service.load_directory_with_bold('research/static/data/pptx/K7')
#         k8_documents_list = prepro_service.load_directory_with_bold('research/static/data/pptx/K8')
#         k9_documents_list = prepro_service.load_directory_with_bold('research/static/data/pptx/K9')
#         k10_documents_list = prepro_service.load_directory_with_bold('research/static/data/pptx/K10')
#         # k11_documents_list = prepro_service.load_directory('research/static/data/pptx/K11')
#         k12_documents_list = prepro_service.load_directory_with_bold('research/static/data/pptx/K12')
#         k13_documents_list = prepro_service.load_directory_with_bold('research/static/data/pptx/K13')
#         k14_documents_list = prepro_service.load_directory_with_bold('research/static/data/pptx/K14')
#         k15_documents_list = prepro_service.load_directory_with_bold('research/static/data/pptx/K15')
#         k16_documents_list = prepro_service.load_directory_with_bold('research/static/data/pptx/K16')
#         k17_documents_list = prepro_service.load_directory_with_bold('research/static/data/pptx/K17')
#         k18_documents_list = prepro_service.load_directory_with_bold('research/static/data/pptx/K18')
#         k19_documents_list = prepro_service.load_directory_with_bold('research/static/data/pptx/K19')
#
#         all_documents_list = k4_documents_list + k6_documents_list + k7_documents_list + k8_documents_list \
#                              + k9_documents_list + k10_documents_list + k12_documents_list + k13_documents_list \
#                              + k14_documents_list + k15_documents_list + k16_documents_list + k17_documents_list + \
#                              k18_documents_list + k19_documents_list
#
#         train_documents_list = k4_documents_list + k6_documents_list + k7_documents_list + k8_documents_list \
#                                + k9_documents_list + k10_documents_list + k12_documents_list + k13_documents_list \
#                                + k14_documents_list + k15_documents_list + k16_documents_list + k17_documents_list + k18_documents_list + k19_documents_list
#
#         test_documents_list = k18_documents_list + k19_documents_list
#
#         ### スライド中の全ての単語でdictionaryを作成
#         all_texts_list = []
#         for documents in all_documents_list:
#             texts = preprocessing(documents)
#             all_texts_list.append(texts)
#         all_texts = [text for texts in all_texts_list for text in texts]
#         dictionary = corpora.Dictionary(all_texts)
#         # dictionary.save_as_text('tmp/dictionary.txt')
#
#         ### 学習用のdense_list作成
#         train_texts_list = []
#         for documents in train_documents_list:
#             texts = preprocessing(documents)
#             train_texts_list.append(texts)
#         data_train = []
#         for texts in train_texts_list:
#             words = [word for text in texts for word in text]
#             train_dense = list(matutils.corpus2dense([dictionary.doc2bow(words)], num_terms=len(dictionary)).T[0])
#             data_train.append(train_dense)
#
#         ### 手動テスト用のdense list作成
#         test_texts_list = []
#         for documents in test_documents_list:
#             texts = preprocessing(documents)
#             test_texts_list.append(texts)
#         data_test_dictionary = {}
#         data_test = []
#         for index, texts in enumerate(test_texts_list):
#             words = [word for text in texts for word in text]
#             test_dense = list(matutils.corpus2dense([dictionary.doc2bow(words)], num_terms=len(dictionary)).T[0])
#             data_test.append(test_dense)
#             data_test_dictionary[index + 91] = test_dense
#
#         # 学習用、手動テスト用、どちらも保存
#         np_data_train = np.array(data_train)
#         np_data_test = np.array(data_test)
#         np.save('tmp/numerical_value/data_train_bow_all_pptx.npy', np_data_train)
#
#         # with open('tmp/txt/all_words.txt', 'w') as f:
#         #     for texts in all_texts_list:
#         #         words = [word for text in texts for word in text]
#         #         f.write(' '.join(words))
#
#         ### ここまでがdata_trainの話、この後がlabel_trainの話
#
#         # k4_correct_wb = load_workbook('research/static/data/xlsx/itss/K4_category.xlsx')
#         # # k5_correct_wb = load_workbook('research/static/data/xlsx/itss/K5_category.xlsx')
#         # k6_correct_wb = load_workbook('research/static/data/xlsx/itss/K6_category.xlsx')
#         # k7_correct_wb = load_workbook('research/static/data/xlsx/itss/K7_category.xlsx')
#         # k8_correct_wb = load_workbook('research/static/data/xlsx/itss/K8_category.xlsx')
#         # k9_correct_wb = load_workbook('research/static/data/xlsx/itss/K9_category.xlsx')
#         # k10_correct_wb = load_workbook('research/static/data/xlsx/itss/K10_category.xlsx')
#         # # k11_correct_wb = load_workbook('research/static/data/xlsx/itss/K11_category.xlsx')
#         # k12_correct_wb = load_workbook('research/static/data/xlsx/itss/K12_category.xlsx')
#         # k13_correct_wb = load_workbook('research/static/data/xlsx/itss/K13_category.xlsx')
#         # k14_correct_wb = load_workbook('research/static/data/xlsx/itss/K14_category.xlsx')
#         # k15_correct_wb = load_workbook('research/static/data/xlsx/itss/K15_category.xlsx')
#         # k16_correct_wb = load_workbook('research/static/data/xlsx/itss/K16_category.xlsx')
#         # k17_correct_wb = load_workbook('research/static/data/xlsx/itss/K17_category.xlsx')
#         # # k18_correct_wb = load_workbook('research/static/data/xlsx/itss/K18_category.xlsx')
#         # # k19_correct_wb = load_workbook('research/static/data/xlsx/itss/K19_category.xlsx')
#         #
#         # k4_correct_ws = k4_correct_wb['大分類(13)']
#         # # k5_correct_ws = k5_correct_wb['大分類(13)']
#         # k6_correct_ws = k6_correct_wb['大分類(13)']
#         # k7_correct_ws = k7_correct_wb['大分類(13)']
#         # k8_correct_ws = k8_correct_wb['大分類(13)']
#         # k9_correct_ws = k9_correct_wb['大分類(13)']
#         # k10_correct_ws = k10_correct_wb['大分類(13)']
#         # # k11_correct_ws = k11_correct_wb['大分類(13)']
#         # k12_correct_ws = k12_correct_wb['大分類(13)']
#         # k13_correct_ws = k13_correct_wb['大分類(13)']
#         # k14_correct_ws = k14_correct_wb['大分類(13)']
#         # k15_correct_ws = k15_correct_wb['大分類(13)']
#         # k16_correct_ws = k16_correct_wb['大分類(13)']
#         # k17_correct_ws = k17_correct_wb['大分類(13)']
#         # # k18_correct_ws = k18_correct_wb['大分類(13)']
#         # # k19_correct_ws = k19_correct_wb['大分類(13)']
#         #
#         # label_list = []
#         # # k4について
#         # for column_num in range(2, k4_correct_ws.max_column + 1):
#         #     label = []
#         #     for row_num in range(2, k4_correct_ws.max_row + 1):
#         #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
#         #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
#         #         if k4_correct_ws.cell(row=row_num, column=column_num).value is None:
#         #             label.append(0)
#         #         else:
#         #             label.append(1)
#         #     label_list.append(label)
#         # # k5についてはやらないよ
#         # # k6について
#         # for column_num in range(2, k6_correct_ws.max_column + 1):
#         #     label = []
#         #     for row_num in range(2, k6_correct_ws.max_row + 1):
#         #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
#         #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
#         #         if k6_correct_ws.cell(row=row_num, column=column_num).value is None:
#         #             label.append(0)
#         #         else:
#         #             label.append(1)
#         #     label_list.append(label)
#         # # k7について
#         # for column_num in range(2, k7_correct_ws.max_column + 1):
#         #     label = []
#         #     for row_num in range(2, k7_correct_ws.max_row + 1):
#         #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
#         #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
#         #         if k7_correct_ws.cell(row=row_num, column=column_num).value is None:
#         #             label.append(0)
#         #         else:
#         #             label.append(1)
#         #     label_list.append(label)
#         # # k8について
#         # for column_num in range(2, k8_correct_ws.max_column + 1):
#         #     label = []
#         #     for row_num in range(2, k8_correct_ws.max_row + 1):
#         #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
#         #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
#         #         if k8_correct_ws.cell(row=row_num, column=column_num).value is None:
#         #             label.append(0)
#         #         else:
#         #             label.append(1)
#         #     label_list.append(label)
#         # # k9について
#         # for column_num in range(2, k9_correct_ws.max_column + 1):
#         #     label = []
#         #     for row_num in range(2, k9_correct_ws.max_row + 1):
#         #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
#         #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
#         #         if k9_correct_ws.cell(row=row_num, column=column_num).value is None:
#         #             label.append(0)
#         #         else:
#         #             label.append(1)
#         #     label_list.append(label)
#         # # k10について
#         # for column_num in range(2, k10_correct_ws.max_column + 1):
#         #     label = []
#         #     for row_num in range(2, k10_correct_ws.max_row + 1):
#         #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
#         #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
#         #         if k10_correct_ws.cell(row=row_num, column=column_num).value is None:
#         #             label.append(0)
#         #         else:
#         #             label.append(1)
#         #     label_list.append(label)
#         # # k11についてもやらないよ
#         # # k12について
#         # for column_num in range(2, k12_correct_ws.max_column + 1):
#         #     label = []
#         #     for row_num in range(2, k12_correct_ws.max_row + 1):
#         #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
#         #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
#         #         if k12_correct_ws.cell(row=row_num, column=column_num).value is None:
#         #             label.append(0)
#         #         else:
#         #             label.append(1)
#         #     label_list.append(label)
#         # # k13について
#         # for column_num in range(2, k13_correct_ws.max_column + 1):
#         #     label = []
#         #     for row_num in range(2, k13_correct_ws.max_row + 1):
#         #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
#         #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
#         #         if k13_correct_ws.cell(row=row_num, column=column_num).value is None:
#         #             label.append(0)
#         #         else:
#         #             label.append(1)
#         #     label_list.append(label)
#         # # k14について
#         # for column_num in range(2, k14_correct_ws.max_column + 1):
#         #     label = []
#         #     for row_num in range(2, k14_correct_ws.max_row + 1):
#         #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
#         #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
#         #         if k14_correct_ws.cell(row=row_num, column=column_num).value is None:
#         #             label.append(0)
#         #         else:
#         #             label.append(1)
#         #     label_list.append(label)
#         # # k15について
#         # for column_num in range(2, k15_correct_ws.max_column + 1):
#         #     label = []
#         #     for row_num in range(2, k15_correct_ws.max_row + 1):
#         #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
#         #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
#         #         if k15_correct_ws.cell(row=row_num, column=column_num).value is None:
#         #             label.append(0)
#         #         else:
#         #             label.append(1)
#         #     label_list.append(label)
#         # # k16について
#         # for column_num in range(2, k16_correct_ws.max_column + 1):
#         #     label = []
#         #     for row_num in range(2, k16_correct_ws.max_row + 1):
#         #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
#         #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
#         #         if k16_correct_ws.cell(row=row_num, column=column_num).value is None:
#         #             label.append(0)
#         #         else:
#         #             label.append(1)
#         #     label_list.append(label)
#         # # k17について
#         # for column_num in range(2, k17_correct_ws.max_column + 1):
#         #     label = []
#         #     for row_num in range(2, k17_correct_ws.max_row + 1):
#         #         if k17_correct_ws.cell(row=row_num, column=column_num).value is None:
#         #             label.append(0)
#         #         else:
#         #             label.append(1)
#         #     label_list.append(label)
#         # # # k18について
#         # # for column_num in range(2, k18_correct_ws.max_column + 1):
#         # #     label = []
#         # #     for row_num in range(2, k18_correct_ws.max_row + 1):
#         # #         if k18_correct_ws.cell(row=row_num, column=column_num).value is None:
#         # #             label.append(0)
#         # #         else:
#         # #             label.append(1)
#         # #     label_list.append(label)
#         # #
#         # # # k19について
#         # # for column_num in range(2, k19_correct_ws.max_column + 1):
#         # #     label = []
#         # #     for row_num in range(2, k19_correct_ws.max_row + 1):
#         # #         if k19_correct_ws.cell(row=row_num, column=column_num).value is None:
#         # #             label.append(0)
#         # #         else:
#         # #             label.append(1)
#         # #     label_list.append(label)
#         #
#         # ### label_listを保存しているけど、ここまでの処理はいらない本当は
#         # np_label_list = numerical_value.array(label_list)
#         # numerical_value.save('tmp/numerical_value/label_train_k4_k17.npy', np_label_list)
#
#         label_list = np.load('tmp/numerical_value/label_train_all.npy').tolist()
#
#         # ここで最終的に答え(label)を決定
#         label_train = label_list
#
#         print('{0} = {1}'.format(len(data_train), len(data_test)))
#
#     else:
#         # dictionary = corpora.Dictionary.load_from_text('tmp/dictionary.txt')
#         data_train = np.load('tmp/numerical_value/data_train_bow_all_pptx.npy').tolist()
#         label_train = np.load('tmp/numerical_value/label_train_all.npy').tolist()
#
#     data_train_number = list(range(0, len(data_train)))
#     label_train_number = list(range(0, len(label_train)))
#
#     # X_train_number, X_test_number, y_train_number, y_test_number = train_test_split(data_train_number,
#     #                                                                                 label_train_number, test_size=0.1)
#
#     test_number = [40, 9, 56, 19, 43, 45, 29, 32, 15, 20]
#     X_test_number = test_number
#     y_test_number = test_number
#
#     X_train_number = list(range(0, len(data_train)))
#     y_train_number = list(range(0, len(data_train)))
#     for number in test_number:
#         X_train_number.remove(number)
#     for number in test_number:
#         y_train_number.remove(number)
#
#     ## ランダムでやって結果が良かったものを使っています。
#     new_X_train = []
#     new_X_test = []
#     new_y_train = []
#     new_y_test = []
#
#     for number in X_train_number:
#         new_X_train.append(data_train[number])
#     for number in X_test_number:
#         new_X_test.append(data_train[number])
#     for number in y_train_number:
#         new_y_train.append(label_train[number])
#     for number in y_test_number:
#         new_y_test.append(label_train[number])
#
#     print(len(new_X_train), len(new_y_train), len(new_X_test), len(new_y_test))
#     print('テストに使っているスライドのindex(0始まり)は、{}'.format(X_test_number))
#
#     ## ここからnewと入れ替えてみる
#     estimator = RandomForestClassifier(random_state=0)
#     estimator.fit(new_X_train, new_y_train)
#     print('学習しました')
#
#     tn_all, fp_all, fn_all, tp_all = 0, 0, 0, 0
#
#     number_count = 0
#     predict_list = estimator.predict(new_X_test)
#     for predict, correct_result in zip(predict_list, new_y_test):
#         number_count += 1
#         print(correct_result)
#         print(predict)
#         tn, fp, fn, tp = confusion_matrix(correct_result, predict).ravel()
#         tn_all += tn
#         fp_all += fp
#         fn_all += fn
#         tp_all += tp
#         print('tn:{0}, fp:{1}, fn:{2}, tp:{3}'.format(tn, fp, fn, tp))
#         print('all_tn:{0}, all_fp:{1}, all_fn:{2}, all_tp:{3}'.format(tn_all, fp_all, fn_all, tp_all))
#
#         for index, cell in enumerate(predict):
#             if cell == 1:
#                 ml_result_model = ITSSCategoryLectureByML()
#                 ml_result_model.lecture_id = y_test_number[number_count - 1] + 9
#                 ml_result_model.itss_category_id = index + 1
#                 ml_result_model.save()
#
#     if tp_all + fp_all != 0:
#         precision = tp_all / (tp_all + fp_all)  # precision 打った正解予想のうち当たっている率、正確性
#     else:
#         precision = 0
#     if tp_all + fn_all != 0:
#         recall = tp_all / (tp_all + fn_all)  # 本当はマークされるべき部分のうち、実際に指摘できた率、再現性
#     else:
#         recall = 0
#     if recall + precision != 0:
#         f_measure = 2 * recall * precision / (recall + precision)  # f値はprecisionとrecallのバランスを表す指標
#     else:
#         f_measure = 0
#
#     print('tn:{0}, fp:{1}, fn:{2}, tp:{3}'.format(tn_all, fp_all, fn_all, tp_all))
#     print('precision:{0}, recall:{1}, f_measure:{2}'.format(precision, recall, f_measure))
#
#     mapping_form = MappingForm()
#
#     d = {
#         'form': mapping_form,
#         'ml_kind': 'BoWによるML',
#         'tn': tn_all,
#         'fp': fp_all,
#         'fn': fn_all,
#         'tp': tp_all,
#         'precision': precision,
#         'recall': recall,
#         'f_measure': f_measure,
#     }
#
#     return render(request, 'research/mapping.html', d)
#
#
# def vec_average_ml_with_wighting(request):
#     if not os.path.exists('tmp/numerical_value/data_train_embed_all_pptx.npy') or not os.path.exists(
#             'tmp/numerical_value/label_train_all.npy'):
#         data_train = make_data_train_by_embed(trained_model)
#         np_data_train = np.array(data_train)
#         np.save('tmp/numerical_value/data_train_embed_all_pptx.npy', np_data_train)
#
#         ### ここまでがdata_trainの話、この後がlabel_trainの話
#
#         # k4_correct_wb = load_workbook('research/static/data/xlsx/itss/K4_category.xlsx')
#         # # k5_correct_wb = load_workbook('research/static/data/xlsx/itss/K5_category.xlsx')
#         # k6_correct_wb = load_workbook('research/static/data/xlsx/itss/K6_category.xlsx')
#         # k7_correct_wb = load_workbook('research/static/data/xlsx/itss/K7_category.xlsx')
#         # k8_correct_wb = load_workbook('research/static/data/xlsx/itss/K8_category.xlsx')
#         # k9_correct_wb = load_workbook('research/static/data/xlsx/itss/K9_category.xlsx')
#         # k10_correct_wb = load_workbook('research/static/data/xlsx/itss/K10_category.xlsx')
#         # # k11_correct_wb = load_workbook('research/static/data/xlsx/itss/K11_category.xlsx')
#         # k12_correct_wb = load_workbook('research/static/data/xlsx/itss/K12_category.xlsx')
#         # k13_correct_wb = load_workbook('research/static/data/xlsx/itss/K13_category.xlsx')
#         # k14_correct_wb = load_workbook('research/static/data/xlsx/itss/K14_category.xlsx')
#         # k15_correct_wb = load_workbook('research/static/data/xlsx/itss/K15_category.xlsx')
#         # k16_correct_wb = load_workbook('research/static/data/xlsx/itss/K16_category.xlsx')
#         # k17_correct_wb = load_workbook('research/static/data/xlsx/itss/K17_category.xlsx')
#         # k18_correct_wb = load_workbook('research/static/data/xlsx/itss/K18_category.xlsx')
#         # k19_correct_wb = load_workbook('research/static/data/xlsx/itss/K19_category.xlsx')
#         #
#         # k4_correct_ws = k4_correct_wb['大分類(13)']
#         # # k5_correct_ws = k5_correct_wb['大分類(13)']
#         # k6_correct_ws = k6_correct_wb['大分類(13)']
#         # k7_correct_ws = k7_correct_wb['大分類(13)']
#         # k8_correct_ws = k8_correct_wb['大分類(13)']
#         # k9_correct_ws = k9_correct_wb['大分類(13)']
#         # k10_correct_ws = k10_correct_wb['大分類(13)']
#         # # k11_correct_ws = k11_correct_wb['大分類(13)']
#         # k12_correct_ws = k12_correct_wb['大分類(13)']
#         # k13_correct_ws = k13_correct_wb['大分類(13)']
#         # k14_correct_ws = k14_correct_wb['大分類(13)']
#         # k15_correct_ws = k15_correct_wb['大分類(13)']
#         # k16_correct_ws = k16_correct_wb['大分類(13)']
#         # k17_correct_ws = k17_correct_wb['大分類(13)']
#         # k18_correct_ws = k18_correct_wb['大分類(13)']
#         # k19_correct_ws = k19_correct_wb['大分類(13)']
#         #
#         # label_list = []
#         # # k4について
#         # for column_num in range(2, k4_correct_ws.max_column + 1):
#         #     label = []
#         #     for row_num in range(2, k4_correct_ws.max_row + 1):
#         #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
#         #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
#         #         if k4_correct_ws.cell(row=row_num, column=column_num).value is None:
#         #             label.append(0)
#         #         else:
#         #             label.append(1)
#         #     label_list.append(label)
#         # # k5についてはやらないよ
#         # # k6について
#         # for column_num in range(2, k6_correct_ws.max_column + 1):
#         #     label = []
#         #     for row_num in range(2, k6_correct_ws.max_row + 1):
#         #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
#         #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
#         #         if k6_correct_ws.cell(row=row_num, column=column_num).value is None:
#         #             label.append(0)
#         #         else:
#         #             label.append(1)
#         #     label_list.append(label)
#         # # k7について
#         # for column_num in range(2, k7_correct_ws.max_column + 1):
#         #     label = []
#         #     for row_num in range(2, k7_correct_ws.max_row + 1):
#         #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
#         #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
#         #         if k7_correct_ws.cell(row=row_num, column=column_num).value is None:
#         #             label.append(0)
#         #         else:
#         #             label.append(1)
#         #     label_list.append(label)
#         # # k8について
#         # for column_num in range(2, k8_correct_ws.max_column + 1):
#         #     label = []
#         #     for row_num in range(2, k8_correct_ws.max_row + 1):
#         #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
#         #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
#         #         if k8_correct_ws.cell(row=row_num, column=column_num).value is None:
#         #             label.append(0)
#         #         else:
#         #             label.append(1)
#         #     label_list.append(label)
#         # # k9について
#         # for column_num in range(2, k9_correct_ws.max_column + 1):
#         #     label = []
#         #     for row_num in range(2, k9_correct_ws.max_row + 1):
#         #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
#         #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
#         #         if k9_correct_ws.cell(row=row_num, column=column_num).value is None:
#         #             label.append(0)
#         #         else:
#         #             label.append(1)
#         #     label_list.append(label)
#         # # k10について
#         # for column_num in range(2, k10_correct_ws.max_column + 1):
#         #     label = []
#         #     for row_num in range(2, k10_correct_ws.max_row + 1):
#         #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
#         #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
#         #         if k10_correct_ws.cell(row=row_num, column=column_num).value is None:
#         #             label.append(0)
#         #         else:
#         #             label.append(1)
#         #     label_list.append(label)
#         # # k11についてもやらないよ
#         # # k12について
#         # for column_num in range(2, k12_correct_ws.max_column + 1):
#         #     label = []
#         #     for row_num in range(2, k12_correct_ws.max_row + 1):
#         #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
#         #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
#         #         if k12_correct_ws.cell(row=row_num, column=column_num).value is None:
#         #             label.append(0)
#         #         else:
#         #             label.append(1)
#         #     label_list.append(label)
#         # # k13について
#         # for column_num in range(2, k13_correct_ws.max_column + 1):
#         #     label = []
#         #     for row_num in range(2, k13_correct_ws.max_row + 1):
#         #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
#         #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
#         #         if k13_correct_ws.cell(row=row_num, column=column_num).value is None:
#         #             label.append(0)
#         #         else:
#         #             label.append(1)
#         #     label_list.append(label)
#         # # k14について
#         # for column_num in range(2, k14_correct_ws.max_column + 1):
#         #     label = []
#         #     for row_num in range(2, k14_correct_ws.max_row + 1):
#         #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
#         #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
#         #         if k14_correct_ws.cell(row=row_num, column=column_num).value is None:
#         #             label.append(0)
#         #         else:
#         #             label.append(1)
#         #     label_list.append(label)
#         # # k15について
#         # for column_num in range(2, k15_correct_ws.max_column + 1):
#         #     label = []
#         #     for row_num in range(2, k15_correct_ws.max_row + 1):
#         #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
#         #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
#         #         if k15_correct_ws.cell(row=row_num, column=column_num).value is None:
#         #             label.append(0)
#         #         else:
#         #             label.append(1)
#         #     label_list.append(label)
#         # # k16について
#         # for column_num in range(2, k16_correct_ws.max_column + 1):
#         #     label = []
#         #     for row_num in range(2, k16_correct_ws.max_row + 1):
#         #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
#         #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
#         #         if k16_correct_ws.cell(row=row_num, column=column_num).value is None:
#         #             label.append(0)
#         #         else:
#         #             label.append(1)
#         #     label_list.append(label)
#         # # k17について
#         # for column_num in range(2, k17_correct_ws.max_column + 1):
#         #     label = []
#         #     for row_num in range(2, k17_correct_ws.max_row + 1):
#         #         if k17_correct_ws.cell(row=row_num, column=column_num).value is None:
#         #             label.append(0)
#         #         else:
#         #             label.append(1)
#         #     label_list.append(label)
#         # # k18について
#         # for column_num in range(2, k18_correct_ws.max_column + 1):
#         #     label = []
#         #     for row_num in range(2, k18_correct_ws.max_row + 1):
#         #         if k18_correct_ws.cell(row=row_num, column=column_num).value is None:
#         #             label.append(0)
#         #         else:
#         #             label.append(1)
#         #     label_list.append(label)
#         #
#         # # k19について
#         # for column_num in range(2, k19_correct_ws.max_column + 1):
#         #     label = []
#         #     for row_num in range(2, k19_correct_ws.max_row + 1):
#         #         if k19_correct_ws.cell(row=row_num, column=column_num).value is None:
#         #             label.append(0)
#         #         else:
#         #             label.append(1)
#         #     label_list.append(label)
#         #
#         # ### label_listを保存しているけど、ここまでの処理はいらない本当は
#         # np_label_list = numerical_value.array(label_list)
#         # numerical_value.save('tmp/numerical_value/label_train_all.npy', np_label_list)
#
#         label_train = np.load('tmp/numerical_value/label_train_all.npy').tolist()
#
#     else:
#         # dictionary = corpora.Dictionary.load_from_text('tmp/txt/k4_k19_dictionary.txt')
#         # dictionary = corpora.Dictionary.load_from_text('tmp/txt/k4_k6_dictionary.txt')
#         # # data_train = numerical_value.load('tmp/np_dense_list.npy').tolist()
#         # label_train = numerical_value.load('tmp/np_label_list_k46.npy').tolist()
#         label_train = np.load('tmp/numerical_value/label_train_all.npy').tolist()
#         data_train = np.load('tmp/numerical_value/data_train_embed_all_pptx.npy').tolist()
#
#     # X_train, X_test, y_train, y_test = train_test_split(data_train, label_train, random_state=0, test_size=0.1)
#     X_train, X_test, y_train, y_test = train_test_split(data_train, label_train, test_size=0.1)
#
#     data_train_number = list(range(0, len(data_train)))
#     label_train_number = list(range(0, len(label_train)))
#
#     # これはランダム用
#     # X_train_number, X_test_number, y_train_number, y_test_number = train_test_split(data_train_number, label_train_number, test_size=0.1)
#     # これはランダム用
#
#     # これは固定用
#     test_number = [40, 9, 56, 19, 43, 45, 29, 32, 15, 20]
#     X_test_number = test_number
#     y_test_number = test_number
#     X_train_number = list(range(0, len(data_train)))
#     y_train_number = list(range(0, len(data_train)))
#     for number in test_number:
#         X_train_number.remove(number)
#     for number in test_number:
#         y_train_number.remove(number)
#     # これは固定用
#
#     new_X_train = []
#     new_X_test = []
#     new_y_train = []
#     new_y_test = []
#
#     for number in X_train_number:
#         new_X_train.append(data_train[number])
#     for number in X_test_number:
#         new_X_test.append(data_train[number])
#     for number in y_train_number:
#         new_y_train.append(label_train[number])
#     for number in y_test_number:
#         new_y_test.append(label_train[number])
#
#     print(len(new_X_train), len(new_y_train), len(new_X_test), len(new_y_test))
#     print('テストに使っているスライドのindex(0始まり)は、{}'.format(X_test_number))
#
#     ## ここからnewと入れ替えてみる
#     estimator = RandomForestClassifier(random_state=0)
#     estimator.fit(new_X_train, new_y_train)
#     print('学習しました')
#
#     tn_all, fp_all, fn_all, tp_all = 0, 0, 0, 0
#
#     number_count = 0
#
#     predict_list = estimator.predict(new_X_test)
#     for predict, correct_result in zip(predict_list, new_y_test):
#         number_count += 1
#         tn, fp, fn, tp = confusion_matrix(correct_result, predict).ravel()
#         tn_all += tn
#         fp_all += fp
#         fn_all += fn
#         tp_all += tp
#
#         for index, cell in enumerate(predict):
#             if cell == 1:
#                 ml_result_model = ITSSCategoryLectureByML()
#                 ml_result_model.lecture_id = y_test_number[number_count - 1] + 9
#                 ml_result_model.itss_category_id = index + 1
#                 ml_result_model.save()
#
#     if tp_all + fp_all != 0:
#         precision = tp_all / (tp_all + fp_all)  # precision 打った正解予想のうち当たっている率、正確性
#     else:
#         precision = 0
#     if tp_all + fn_all != 0:
#         recall = tp_all / (tp_all + fn_all)  # 本当はマークされるべき部分のうち、実際に指摘できた率、再現性
#     else:
#         recall = 0
#     if recall + precision != 0:
#         f_measure = 2 * recall * precision / (recall + precision)  # f値はprecisionとrecallのバランスを表す指標
#     else:
#         f_measure = 0
#
#     print('tn:{0}, fp:{1}, fn:{2}, tp:{3}'.format(tn_all, fp_all, fn_all, tp_all))
#     print('precision:{0}, recall:{1}, f_measure:{2}'.format(precision, recall, f_measure))
#
#     mapping_form = MappingForm()
#
#     d = {
#         'form': mapping_form,
#         'ml_kind': 'embedによるML',
#         'tn': tn_all,
#         'fp': fp_all,
#         'fn': fn_all,
#         'tp': tp_all,
#         'precision': precision,
#         'recall': recall,
#         'f_measure': f_measure,
#     }
#
#     return render(request, 'research/mapping.html', d)
#
#
# def make_embed_ml_with_wighting(request):
#     if not os.path.exists('tmp/txt/all_words.txt') or not os.path.exists('tmp/numerical_value/data_train_make_embed_all_pptx.npy'):
#         k4_documents_list = prepro_service.load_directory_with_bold('research/static/data/pptx/K4')
#         # k5_documents_list = prepro_service.load_directory('research/static/data/pptx/K5')
#         k6_documents_list = prepro_service.load_directory_with_bold('research/static/data/pptx/K6')
#         k7_documents_list = prepro_service.load_directory_with_bold('research/static/data/pptx/K7')
#         k8_documents_list = prepro_service.load_directory_with_bold('research/static/data/pptx/K8')
#         k9_documents_list = prepro_service.load_directory_with_bold('research/static/data/pptx/K9')
#         k10_documents_list = prepro_service.load_directory_with_bold('research/static/data/pptx/K10')
#         # k11_documents_list = prepro_service.load_directory('research/static/data/pptx/K11')
#         k12_documents_list = prepro_service.load_directory_with_bold('research/static/data/pptx/K12')
#         k13_documents_list = prepro_service.load_directory_with_bold('research/static/data/pptx/K13')
#         k14_documents_list = prepro_service.load_directory_with_bold('research/static/data/pptx/K14')
#         k15_documents_list = prepro_service.load_directory_with_bold('research/static/data/pptx/K15')
#         k16_documents_list = prepro_service.load_directory_with_bold('research/static/data/pptx/K16')
#         k17_documents_list = prepro_service.load_directory_with_bold('research/static/data/pptx/K17')
#         k18_documents_list = prepro_service.load_directory_with_bold('research/static/data/pptx/K18')
#         k19_documents_list = prepro_service.load_directory_with_bold('research/static/data/pptx/K19')
#
#         all_documents_list = k4_documents_list + k6_documents_list + k7_documents_list + k8_documents_list \
#                              + k9_documents_list + k10_documents_list + k12_documents_list + k13_documents_list \
#                              + k14_documents_list + k15_documents_list + k16_documents_list + k17_documents_list + \
#                              k18_documents_list + k19_documents_list
#
#         all_texts_list = []
#         for documents in all_documents_list:
#             texts = preprocessing(documents)
#             all_texts_list.append(texts)
#
#         # with open('tmp/txt/all_words.txt', 'w') as f:
#         #     for texts in all_texts_list:
#         #         words = [word for text in texts for word in text]
#         #         f.write(' '.join(words))
#
#         sentences = word2vec.Text8Corpus('tmp/txt/all_words.txt')
#         new_model = word2vec.Word2Vec(sentences, size=300, window=50, workers=4)
#
#         data_train = make_data_train_by_embed(new_model)
#         np_data_train = np.array(data_train)
#         np.save('tmp/numerical_value/data_train_make_embed_all_pptx.npy', np_data_train)
#         label_train = np.load('tmp/numerical_value/label_train_all.npy').tolist()
#
#     else:
#         data_train = np.load('tmp/numerical_value/data_train_make_embed_all_pptx.npy').tolist()
#         label_train = np.load('tmp/numerical_value/label_train_all.npy').tolist()
#
#     # X_train, X_test, y_train, y_test = train_test_split(data_train, label_train, random_state=0, test_size=0.1)
#     # X_train, X_test, y_train, y_test = train_test_split(new_data_train, label_train, test_size=0.1)
#
#     # これは固定用
#     test_number = [40, 9, 56, 19, 43, 45, 29, 32, 15, 20]
#     X_test_number = test_number
#     y_test_number = test_number
#     X_train_number = list(range(0, len(data_train)))
#     y_train_number = list(range(0, len(data_train)))
#     for number in test_number:
#         X_train_number.remove(number)
#     for number in test_number:
#         y_train_number.remove(number)
#     # これは固定用
#
#     new_X_train = []
#     new_X_test = []
#     new_y_train = []
#     new_y_test = []
#
#     for number in X_train_number:
#         new_X_train.append(data_train[number])
#     for number in X_test_number:
#         new_X_test.append(data_train[number])
#     for number in y_train_number:
#         new_y_train.append(label_train[number])
#     for number in y_test_number:
#         new_y_test.append(label_train[number])
#
#     print(len(new_X_train), len(new_y_train), len(new_X_test), len(new_y_test))
#     print('テストに使っているスライドのindex(0始まり)は、{}'.format(X_test_number))
#
#     ## ここからnewと入れ替えてみる
#     estimator = RandomForestClassifier(random_state=0)
#     estimator.fit(new_X_train, new_y_train)
#     print('学習しました')
#
#     tn_all, fp_all, fn_all, tp_all = 0, 0, 0, 0
#
#     number_count = 0
#     predict_list = estimator.predict(new_X_test)
#     for predict, correct_result in zip(predict_list, new_y_test):
#         number_count += 1
#         tn, fp, fn, tp = confusion_matrix(correct_result, predict).ravel()
#         tn_all += tn
#         fp_all += fp
#         fn_all += fn
#         tp_all += tp
#
#         for index, cell in enumerate(predict):
#             if cell == 1:
#                 ml_result_model = ITSSCategoryLectureByML()
#                 ml_result_model.lecture_id = y_test_number[number_count - 1] + 9
#                 ml_result_model.itss_category_id = index + 1
#                 ml_result_model.save()
#
#     if tp_all + fp_all != 0:
#         precision = tp_all / (tp_all + fp_all)  # precision 打った正解予想のうち当たっている率、正確性
#     else:
#         precision = 0
#     if tp_all + fn_all != 0:
#         recall = tp_all / (tp_all + fn_all)  # 本当はマークされるべき部分のうち、実際に指摘できた率、再現性
#     else:
#         recall = 0
#     if recall + precision != 0:
#         f_measure = 2 * recall * precision / (recall + precision)  # f値はprecisionとrecallのバランスを表す指標
#     else:
#         f_measure = 0
#
#     print('tn:{0}, fp:{1}, fn:{2}, tp:{3}'.format(tn_all, fp_all, fn_all, tp_all))
#     print('precision:{0}, recall:{1}, f_measure:{2}'.format(precision, recall, f_measure))
#
#     mapping_form = MappingForm()
#
#     d = {
#         'form': mapping_form,
#         'ml_kind': 'embedによるML',
#         'tn': tn_all,
#         'fp': fp_all,
#         'fn': fn_all,
#         'tp': tp_all,
#         'precision': precision,
#         'recall': recall,
#         'f_measure': f_measure,
#     }
#     return render(request, 'research/mapping.html', d)
#
#
# def add_embed_ml_with_wighting(request):
#     if not os.path.exists('tmp/numerical_value/data_train_add_embed_all_pptx.npy'):
#         # k4_documents_list = prepro_service.load_directory('research/static/data/pptx/K4')
#         # # k5_documents_list = prepro_service.load_directory('research/static/data/pptx/K5')
#         # k6_documents_list = prepro_service.load_directory('research/static/data/pptx/K6')
#         # k7_documents_list = prepro_service.load_directory('research/static/data/pptx/K7')
#         # k8_documents_list = prepro_service.load_directory('research/static/data/pptx/K8')
#         # k9_documents_list = prepro_service.load_directory('research/static/data/pptx/K9')
#         # k10_documents_list = prepro_service.load_directory('research/static/data/pptx/K10')
#         # # k11_documents_list = prepro_service.load_directory('research/static/data/pptx/K11')
#         # k12_documents_list = prepro_service.load_directory('research/static/data/pptx/K12')
#         # k13_documents_list = prepro_service.load_directory('research/static/data/pptx/K13')
#         # k14_documents_list = prepro_service.load_directory('research/static/data/pptx/K14')
#         # k15_documents_list = prepro_service.load_directory('research/static/data/pptx/K15')
#         # k16_documents_list = prepro_service.load_directory('research/static/data/pptx/K16')
#         # k17_documents_list = prepro_service.load_directory('research/static/data/pptx/K17')
#         # k18_documents_list = prepro_service.load_directory('research/static/data/pptx/K18')
#         # k19_documents_list = prepro_service.load_directory('research/static/data/pptx/K19')
#         #
#         # all_documents_list = k4_documents_list + k6_documents_list + k7_documents_list + k8_documents_list \
#         #                      + k9_documents_list + k10_documents_list + k12_documents_list + k13_documents_list \
#         #                      + k14_documents_list + k15_documents_list + k16_documents_list + k17_documents_list + \
#         #                      k18_documents_list + k19_documents_list
#         #
#         # all_texts_list = []
#         # for documents in all_documents_list:
#         #     texts = preprocessing(documents)
#         #     all_texts_list.append(texts)
#         #
#         # with open('tmp/txt/all_words.txt', 'w', encoding='utf_8') as f:
#         #     word_list = []
#         #     for texts in all_texts_list:
#         #         words = [word for text in texts for word in text]
#         #         word_list += words
#         #         f.write(' '.join(words))
#
#         ####いまだけね#####
#         with open('tmp/txt/all_words.txt', 'r', encoding='utf_8') as f:
#             document = f.read()
#             word_list = list(set(document.split()))
#         ####いまだけね#####
#
#         # 学習の方法は要検討
#         sentences = word2vec.Text8Corpus('tmp/txt/all_words.txt')
#         made_model = word2vec.Word2Vec(sentences, size=300, window=50, workers=4)
#         made_model.save('tmp/model/made_model_pptx.model')
#
#         made_word_vec_model = made_model.wv
#         made_word_vec_model.save_word2vec_format('tmp/model/made_vec_model_pptx.vec')
#         for index, word in enumerate(word_list):
#             print('{0} / {1}'.format(index, len(word_list)))
#             try:
#                 trained_model.add(word, made_word_vec_model[word])
#             except Exception as e:
#                 pass
#                 # print(word)
#         mixed_vec_model = trained_model
#         mixed_vec_model.save('tmp/model/mixed_vec_model_pptx.vec')
#         # mixed_vec_model = gensim.models.KeyedVectors.load_word2vec_format('tmp/model/mixed_vec_model.vec')
#
#         data_train = make_data_train_by_embed(mixed_vec_model)
#         np_data_train = np.array(data_train)
#         np.save('tmp/numerical_value/data_train_add_embed_all_pptx.npy', np_data_train)
#         label_train = np.load('tmp/numerical_value/label_train_all.npy').tolist()
#
#     else:
#         data_train = np.load('tmp/numerical_value/data_train_add_embed_all_pptx.npy').tolist()
#         label_train = np.load('tmp/numerical_value/label_train_all.npy').tolist()
#
#     # X_train, X_test, y_train, y_test = train_test_split(data_train, label_train, random_state=0, test_size=0.1)
#     # X_train, X_test, y_train, y_test = train_test_split(new_data_train, label_train, test_size=0.1)
#
#     # これは固定用
#     test_number = [40, 9, 56, 19, 43, 45, 29, 32, 15, 20]
#     X_test_number = test_number
#     y_test_number = test_number
#     X_train_number = list(range(0, len(data_train)))
#     y_train_number = list(range(0, len(data_train)))
#     for number in test_number:
#         X_train_number.remove(number)
#     for number in test_number:
#         y_train_number.remove(number)
#     # これは固定用
#
#     new_X_train = []
#     new_X_test = []
#     new_y_train = []
#     new_y_test = []
#
#     for number in X_train_number:
#         new_X_train.append(data_train[number])
#     for number in X_test_number:
#         new_X_test.append(data_train[number])
#     for number in y_train_number:
#         new_y_train.append(label_train[number])
#     for number in y_test_number:
#         new_y_test.append(label_train[number])
#
#     print(len(new_X_train), len(new_y_train), len(new_X_test), len(new_y_test))
#     print('テストに使っているスライドのindex(0始まり)は、{}'.format(X_test_number))
#
#     ## ここからnewと入れ替えてみる
#     estimator = RandomForestClassifier(random_state=0)
#     estimator.fit(new_X_train, new_y_train)
#     print('学習しました')
#
#     tn_all, fp_all, fn_all, tp_all = 0, 0, 0, 0
#
#     number_count = 0
#     predict_list = estimator.predict(new_X_test)
#     for predict, correct_result in zip(predict_list, new_y_test):
#         number_count += 1
#         tn, fp, fn, tp = confusion_matrix(correct_result, predict).ravel()
#         tn_all += tn
#         fp_all += fp
#         fn_all += fn
#         tp_all += tp
#
#         for index, cell in enumerate(predict):
#             if cell == 1:
#                 ml_result_model = ITSSCategoryLectureByML()
#                 ml_result_model.lecture_id = y_test_number[number_count - 1] + 9
#                 ml_result_model.itss_category_id = index + 1
#                 ml_result_model.save()
#
#     if tp_all + fp_all != 0:
#         precision = tp_all / (tp_all + fp_all)  # precision 打った正解予想のうち当たっている率、正確性
#     else:
#         precision = 0
#     if tp_all + fn_all != 0:
#         recall = tp_all / (tp_all + fn_all)  # 本当はマークされるべき部分のうち、実際に指摘できた率、再現性
#     else:
#         recall = 0
#     if recall + precision != 0:
#         f_measure = 2 * recall * precision / (recall + precision)  # f値はprecisionとrecallのバランスを表す指標
#     else:
#         f_measure = 0
#
#     print('tn:{0}, fp:{1}, fn:{2}, tp:{3}'.format(tn_all, fp_all, fn_all, tp_all))
#     print('precision:{0}, recall:{1}, f_measure:{2}'.format(precision, recall, f_measure))
#
#     mapping_form = MappingForm()
#
#     d = {
#         'form': mapping_form,
#         'ml_kind': 'embedによるML',
#         'tn': tn_all,
#         'fp': fp_all,
#         'fn': fn_all,
#         'tp': tp_all,
#         'precision': precision,
#         'recall': recall,
#         'f_measure': f_measure,
#     }
#
#     return render(request, 'research/mapping.html', d)


# def make_data_train_by_embed_with_wighting(model):
#     k4_documents_list = prepro_service.load_directory_with_bold('research/static/data/pptx/K4')
#     # k5_documents_list = self.prepro_service.load_directory('research/static/data/pptx/K5')
#     k6_documents_list = prepro_service.load_directory_with_bold('research/static/data/pptx/K6')
#     k7_documents_list = prepro_service.load_directory_with_bold('research/static/data/pptx/K7')
#     k8_documents_list = prepro_service.load_directory_with_bold('research/static/data/pptx/K8')
#     k9_documents_list = prepro_service.load_directory_with_bold('research/static/data/pptx/K9')
#     k10_documents_list = prepro_service.load_directory_with_bold('research/static/data/pptx/K10')
#     # k11_documents_list = prepro_service.load_directory('research/static/data/pptx/K11')
#     k12_documents_list = prepro_service.load_by_directory_with_bold('research/static/data/pptx/K12')
#     k13_documents_list = prepro_service.load_by_directory_with_bold('research/static/data/pptx/K13')
#     k14_documents_list = prepro_service.load_by_directory_with_bold('research/static/data/pptx/K14')
#     k15_documents_list = prepro_service.load_by_directory_with_bold('research/static/data/pptx/K15')
#     k16_documents_list = prepro_service.load_by_directory_with_bold('research/static/data/pptx/K16')
#     k17_documents_list = prepro_service.load_by_directory_with_bold('research/static/data/pptx/K17')
#     k18_documents_list = prepro_service.load_by_directory_with_bold('research/static/data/pptx/K18')
#     k19_documents_list = prepro_service.load_by_directory_with_bold('research/static/data/pptx/K19')
#
#     all_documents_list = k4_documents_list + k6_documents_list + k7_documents_list + k8_documents_list \
#                          + k9_documents_list + k10_documents_list + k12_documents_list + k13_documents_list \
#                          + k14_documents_list + k15_documents_list + k16_documents_list + k17_documents_list + k18_documents_list + k19_documents_list
#
#     all_texts_list = []
#     for documents in all_documents_list:
#         texts = preprocessing(documents)
#         all_texts_list.append(texts)
#
#     # all_texts = [text for texts in all_texts_list for text in texts]
#
#     # dictionary = corpora.Dictionary(all_texts)
#     # dictionary.save_as_text('tmp/txt/k4_k19_dictionary.txt')
#
#     ###ここまでの処理で出てきたdictionaryとall_texts_listは出力してあるので毎回実行する必要はない###
#
#     # dictionary = corpora.Dictionary.load_from_text('tmp/txt/k4_k19_dictionary.txt')
#     # all_texts_list = yomikomi
#     # all_texts_listは3次元のリスト、41個のスライドについて、それぞれが持っている文章の数だけのリストがあり、最終的な要素は単語(名詞)
#
#     dense_list = []
#
#     slide_list = [[word for text in texts for word in text] for texts in all_texts_list]
#
#     print(slide_list)
#
#     # for texts_list in all_texts_list:
#
#     # for slide in slide_list:
#     #     print(len(slide))
#
#     words_max = max([len(slide) for slide in slide_list])
#
#     print('maxは{}です'.format(words_max))
#
#     slide_vector_list = []
#     for slide in slide_list:
#         vector_list = []
#         for word in slide:
#             vector_list.append(char_service_learned.word_2_vec(word, model).tolist())
#         slide_vector_list.append(vector_list)
#
#     print('92 = {}'.format(len(slide_vector_list)))
#     print('1000 = {}'.format(len(slide_vector_list[0])))
#     print('300 = {}'.format(len(slide_vector_list[0][0])))
#     # print('ベクトル = {}'.format(slide_vector_list[0][0]))
#     # print(slide_vector_list)
#
#     ###ここまでは正しい
#
#     np_slide_vector_list = np.array(slide_vector_list)
#     np.save('tmp/np_slide_vector_list', np_slide_vector_list)
#
#     # print(all_texts_list)
#
#     # all_texts_vector_list = []
#     # for texts in all_texts_list:
#     #     texts_vector_list = []
#     #     for text in texts:
#     #         for word in text:
#     #             # print(word)
#     #             texts_vector_list.append(self.char_service.word_2_vec(word))
#     #     all_texts_vector_list.append(texts_vector_list)
#     #
#     # np_all_texts_vector_list = numerical_value.array(all_texts_vector_list)
#     # numerical_value.save('tmp/np_all_texts_vector_list.npy', np_all_texts_vector_list)
#     #
#     # print(np_all_texts_vector_list)
#     #
#     # sleep(10)
#
#     # np_slide_vector_list = numerical_value.array(slide_vector_list)
#     # print(np_slide_vector_list)
#     # numerical_value.save('tmp/np_slide_vector_list.npy', np_slide_vector_list)
#
#     padded_slide_vector_list = []
#     for slide in slide_vector_list:
#         padded_slide_vector = slide
#         for i in range(0, words_max - len(slide)):
#             zero_vec = np.zeros(300, dtype="float32")
#             padded_slide_vector.append(zero_vec)
#         padded_slide_vector_list.append(padded_slide_vector)
#
#     for padded_slide_vector in padded_slide_vector_list:
#         print('92回maxと同じ数字が出てくると良い')
#         print(len(padded_slide_vector))
#
#     np_padded_slide_vector_list = np.array(padded_slide_vector_list)
#     np.save('tmp/np_padded_slide_vector_list', np_padded_slide_vector_list)
#     # np_padded_slide_vector_list = numerical_value.array(map(lambda x: x + [0] * (words_max - len(x)), slide_vector_list))
#     # numerical_value.save('tmp/np_padded_slide_vector_list.npy', np_padded_slide_vector_list)
#
#     # padded_slide_vector_list = np_padded_slide_vector_list.tolist()
#     # print('14 = {}'.format(len(padded_slide_vector_list)))
#     # print('')
#
#     # l = max(map(len, all_texts_vector_list))
#     # np_padded_all_texts_vector_list = numerical_value.array(map(lambda x: x + [0] * (l - len(x)), all_texts_vector_list))
#
#     # numerical_value.save('tmp/np_padded_all_texts_vector_list.npy', np_padded_all_texts_vector_list)
#     #
#     # print(np_padded_all_texts_vector_list)
#
#     ###all_texts_listは日本語を含んでいるのでnpにはできない、しかしall_texts_listは92の長さの正しいリストなので
#     ###これを元にベクトル化して、そしたらnpとして保存しよう
#
#     # np_all_texts_list = numerical_value.array(all_texts_list)
#     # numerical_value.save('tmp/np_all_texts_list.npy', np_all_texts_list)
#     # for texts in all_texts_list:
#     #     words = [word for text in texts for word in text]
#     #     dense = list(matutils.corpus2dense([dictionary.doc2bow(words)], num_terms=len(dictionary)).T[0])
#     #     dense_list.append(dense)
#
#     # else:
#     #     # all_texts_list = numerical_value.load('tmp/np_all_texts_list.npy', allow_pickle=True).tolist()
#     #     # print(all_texts_list)
#     #     print('check')
#     #     all_texts_vector_list = numerical_value.load('tmp/np_slide_vector_list.npy').tolist()
#     #     print(all_texts_vector_list)
#     #     # padded_all_texts_vector_list = numerical_value.load('tmp/np_padded_all_texts_vector_list.npy').tolist()
#     #     # print(padded_all_texts_vector_list)
#
#     # 多次元listをsaveしてみる
#     # np_dense_list = numerical_value.array(dense_list)
#     # numerical_value.save('tmp/np_dense_list.npy', np_dense_list)
#     # new_dense_list = numerical_value.load('tmp/np_dense_list.npy').tolist()
#
#     feature_vec_list = []
#     for slide_vector in slide_vector_list:
#         feature_vec = np.zeros(300, dtype='float32')
#         word_count = 0
#         for vec in slide_vector:
#             word_count += 1
#             feature_vec = np.add(feature_vec, np.array(vec))
#         feature_vec = np.divide(feature_vec, word_count)
#         feature_vec_list.append(feature_vec)
#
#     data_train = feature_vec_list
#     return data_train
#
#
# def predict_with_trained_embed_model_with_wighting(texts):
#     """
#
#     Args:
#         texts: マッピングするtexts(2次元のlist)
#
#     Returns:
#
#     """
#     dictionary = corpora.Dictionary(texts)
#     # textsをbowしたコーパスを作成、保存
#     corpus = list(map(dictionary.doc2bow, texts))
#     # tf_idf modelの生成
#     model = models.TfidfModel(corpus)
#     # corpusへのモデル適用
#     corpus_tf_idf = model[corpus]
#
#     # id->単語へ変換
#     texts_tf_idf = []
#     for doc in corpus_tf_idf:
#         text_tf_idf = []
#         for word in doc:
#             text_tf_idf.append([dictionary[word[0]], word[1]])
#         texts_tf_idf.append(text_tf_idf)
#
#     words_with_tfidf = [flatter for inner in texts_tf_idf for flatter in inner]
#
#     categories = ITSS.objects.all().order_by('id')
#
#     predict_list = [0] * 13
#     for category in categories:
#         print("row_num: {0} / {1}".format(category.id, 13))
#         similar_count = 0
#         skill_document = category.category
#         skill_text = prepro_service.preprocess_document(skill_document)
#
#         # 1つのスキルの単語で回す
#         for skill_word in skill_text:
#             skill_vec = char_service_learned.word_2_vec(skill_word, trained_model)
#             if np.allclose(skill_vec, np.zeros(300, dtype="float32")):
#                 continue
#             # 1つのスライドの全ての単語で回す
#             for word_with_tfidf in words_with_tfidf:
#                 prs_vec = char_service_learned.word_2_vec(word_with_tfidf[0], trained_model)
#                 if np.allclose(prs_vec, np.zeros(300, dtype="float32")):
#                     continue
#                 similarity = 1 - spatial.distance.cosine(skill_vec, prs_vec)
#
#                 if 0.70 <= similarity:
#                     # similar_count += word_with_tfidf[1] * similarity
#                     similar_count += 1
#
#         if similar_count >= 15:
#             predict_list[category.id - 1] = 1
#
#     return predict_list
