import os

import gensim
import numpy as np
from django.shortcuts import render
from gensim import corpora
from gensim import matutils
from gensim.models import word2vec
from openpyxl import load_workbook
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import confusion_matrix
from sklearn.model_selection import train_test_split

from ..my_api.service import embedding_service
from ..my_api.service import excel_service
from ..my_api.service import nlp_service
from ..my_api.service import power_point_service

from ..forms import EmbeddingForm

pp_service = power_point_service.PowerPointService()
ex_service = excel_service.ExcelService("research/my_api/data/xlsx/ITSS+_skill.xlsx",
                                        "research/my_api/data/xlsx/ITSS+_correct_mine.xlsx")
nlp_service = nlp_service.NlpService()
embed_service_learned = embedding_service.EmbeddingService('research/my_api/data/bin_model.vec')

old_model = gensim.models.KeyedVectors.load_word2vec_format('research/my_api/data/bin_model.vec', binary=True)


def one_hot_ml(request):
    if not os.path.exists('tmp/np_dense_list.npy') or not os.path.exists('tmp/np_label_list.npy'):
        ###ここからの処理を行なったものを出力しておくので毎回は実行しなくて大丈夫###
        # K4について
        k4_texts_list = []
        k4_documents_list = pp_service.load_by_directory(
            'research/my_api/data/pptx/K4')  # documentsは一つのスライドを指す。複数なのは、一つのスライドが複数の文章を持っているから？
        for documents in k4_documents_list:
            texts = preprocessing(documents)
            k4_texts_list.append(texts)

        # K6について
        k6_texts_list = []
        k6_documents_list = pp_service.load_by_directory('research/my_api/data/pptx/K6')
        for documents in k6_documents_list:
            texts = preprocessing(documents)
            k6_texts_list.append(texts)

        # k5以降は_texts_listを作成していない、おそらくいらない？
        # k5_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K5')
        k7_documents_list = pp_service.load_by_directory('research/my_api/data/pptx/K7')
        k8_documents_list = pp_service.load_by_directory('research/my_api/data/pptx/K8')
        k9_documents_list = pp_service.load_by_directory('research/my_api/data/pptx/K9')
        k10_documents_list = pp_service.load_by_directory('research/my_api/data/pptx/K10')
        k12_documents_list = pp_service.load_by_directory('research/my_api/data/pptx/K12')
        k13_documents_list = pp_service.load_by_directory('research/my_api/data/pptx/K13')
        k14_documents_list = pp_service.load_by_directory('research/my_api/data/pptx/K14')
        k15_documents_list = pp_service.load_by_directory('research/my_api/data/pptx/K15')
        k16_documents_list = pp_service.load_by_directory('research/my_api/data/pptx/K16')
        k17_documents_list = pp_service.load_by_directory('research/my_api/data/pptx/K17')
        k18_documents_list = pp_service.load_by_directory('research/my_api/data/pptx/K18')
        k19_documents_list = pp_service.load_by_directory('research/my_api/data/pptx/K19')

        all_documents_list = k4_documents_list + k6_documents_list + k7_documents_list + k8_documents_list \
                             + k9_documents_list + k10_documents_list + k12_documents_list + k13_documents_list \
                             + k14_documents_list + k15_documents_list + k16_documents_list + k17_documents_list + \
                             k18_documents_list + k19_documents_list

        all_texts_list = []
        for documents in all_documents_list:
            texts = preprocessing(documents)
            all_texts_list.append(texts)
        all_texts = [text for texts in all_texts_list for text in texts]

        dictionary = corpora.Dictionary(all_texts)
        dictionary.save_as_text('tmp/txt/k4_k19_dictionary.txt')

        ###ここまでの処理で出てきたdictionaryとall_texts_listは出力してあるので毎回実行する必要はない###

        dictionary = corpora.Dictionary.load_from_text('tmp/txt/k4_k19_dictionary.txt')
        # all_texts_list = yomikomi
        # all_texts_listは3次元のリスト、41個のスライドについて、それぞれが持っている文章の数だけのリストがあり、最終的な要素は単語(名詞)

        dense_list = []
        for texts in all_texts_list:
            words = [word for text in texts for word in text]
            dense = list(matutils.corpus2dense([dictionary.doc2bow(words)], num_terms=len(dictionary)).T[0])
            dense_list.append(dense)

        # 多次元listをsaveしてみる
        np_dense_list = np.array(dense_list)
        np.save('tmp/np_dense_list.npy', np_dense_list)
        new_dense_list = np.load('tmp/np_dense_list.npy').tolist()

        # スライドを表したベクトルをtrainデータとする
        # 現在は41個のスライドになってます
        data_train = new_dense_list

        ## トレインのデータの部分を作る処理と、トレインのラベルの部分を作る(持ってくる)処理は別でまとめた方がよさそう

        # 学習のために正解のラベル作成
        # correct_wb = self.ex_service.get_correct_wb()
        # correct_ws = correct_wb['大分類(13)']

        # 投げやりだけどk4からk10について
        k4_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K4_category.xlsx')
        # k5_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K5_category.xlsx')
        k6_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K6_category.xlsx')
        k7_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K7_category.xlsx')
        k8_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K8_category.xlsx')
        k9_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K9_category.xlsx')
        k10_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K10_category.xlsx')

        k12_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K12_category.xlsx')
        k13_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K13_category.xlsx')
        k14_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K14_category.xlsx')
        k15_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K15_category.xlsx')
        k16_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K16_category.xlsx')
        k17_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K17_category.xlsx')
        k18_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K18_category.xlsx')
        k19_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K19_category.xlsx')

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

        print(len(dense_list))
        print(len(label_list))

    else:
        dictionary = corpora.Dictionary.load_from_text('tmp/txt/k4_k19_dictionary.txt')
        data_train = np.load('tmp/np_dense_list.npy').tolist()
        label_train = np.load('tmp/np_label_list.npy').tolist()

    X_train, X_test, y_train, y_test = train_test_split(data_train, label_train, random_state=0, test_size=0.1)

    estimator = RandomForestClassifier(random_state=0)
    estimator.fit(X_train, y_train)
    print('学習しました')

    tn_all, fp_all, fn_all, tp_all = 0, 0, 0, 0
    predict_list = estimator.predict(X_test)
    for predict, target in zip(predict_list, y_test):
        tn, fp, fn, tp = confusion_matrix(target, predict).ravel()
        tn_all += tn
        fp_all += fp
        fn_all += fn
        tp_all += tp

    if tp_all + fp_all != 0:
        precision = tp_all / (tp_all + fp_all)  # precision 打った正解予想のうち当たっている率、正確性
    else:
        precision = 0
    if tp_all + fn_all != 0:
        recall = tp_all / (tp_all + fn_all)  # 本当はマークされるべき部分のうち、実際に指摘できた率、再現性
    else:
        recall = 0
    if recall + precision != 0:
        f_measure = 2 * recall * precision / (recall + precision)  # f値はprecisionとrecallのバランスを表す指標
    else:
        f_measure = 0

    print('tn:{0}, fp:{1}, fn:{2}, tp:{3}'.format(tn_all, fp_all, fn_all, tp_all))
    print('precision:{0}, recall:{1}, f_measure:{2}'.format(precision, recall, f_measure))

    embedding_form = EmbeddingForm()

    d = {
        'form': embedding_form,
    }

    return render(request, 'research/mapping.html', d)


def vec_average_ml(request):
    if not os.path.exists('tmp/np_dense_list_k46.npy') or not os.path.exists('tmp/np_label_list.npy'):
        ###ここからの処理を行なったものを出力しておくので毎回は実行しなくて大丈夫###
        # K4について
        k4_texts_list = []
        k4_documents_list = pp_service.load_by_directory(
            'research/my_api/data/pptx/K4')  # documentsは一つのスライドを指す。複数なのは、一つのスライドが複数の文章を持っているから？
        for documents in k4_documents_list:
            texts = preprocessing(documents)
            k4_texts_list.append(texts)

        # K6について
        k6_texts_list = []
        k6_documents_list = pp_service.load_by_directory('research/my_api/data/pptx/K6')
        for documents in k6_documents_list:
            texts = preprocessing(documents)
            k6_texts_list.append(texts)

        # k5以降は_texts_listを作成していない、おそらくいらない？
        # k5_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K5')
        # k7_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K7')
        # k8_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K8')
        # k9_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K9')
        # k10_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K10')
        # k12_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K12')
        # k13_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K13')
        # k14_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K14')
        # k15_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K15')
        # k16_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K16')
        # k17_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K17')
        # k18_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K18')
        # k19_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K19')

        # all_documents_list = k4_documents_list + k6_documents_list + k7_documents_list + k8_documents_list \
        #                      + k9_documents_list + k10_documents_list + k12_documents_list + k13_documents_list \
        #                      + k14_documents_list + k15_documents_list + k16_documents_list + k17_documents_list + \
        #                      k18_documents_list + k19_documents_list

        all_documents_list = k4_documents_list + k6_documents_list

        all_texts_list = []
        for documents in all_documents_list:
            texts = preprocessing(documents)
            all_texts_list.append(texts)
        all_texts = [text for texts in all_texts_list for text in texts]

        dictionary = corpora.Dictionary(all_texts)
        # dictionary.save_as_text('tmp/txt/k4_k19_dictionary.txt')
        dictionary.save_as_text('tmp/txt/k4_k6_dictionary.txt')

        ###ここまでの処理で出てきたdictionaryとall_texts_listは出力してあるので毎回実行する必要はない###

        # dictionary = corpora.Dictionary.load_from_text('tmp/txt/k4_k19_dictionary.txt')
        dictionary = corpora.Dictionary.load_from_text('tmp/txt/k4_k6_dictionary.txt')
        # all_texts_list = yomikomi
        # all_texts_listは3次元のリスト、41個のスライドについて、それぞれが持っている文章の数だけのリストがあり、最終的な要素は単語(名詞)

        dense_list = []
        for texts in all_texts_list:
            words = [word for text in texts for word in text]
            dense = list(matutils.corpus2dense([dictionary.doc2bow(words)], num_terms=len(dictionary)).T[0])
            dense_list.append(dense)

        # 多次元listをsaveしてみる
        np_dense_list = np.array(dense_list)
        np.save('tmp/np_dense_list_k46.npy', np_dense_list)
        new_dense_list = np.load('tmp/np_dense_list_k46.npy').tolist()

        # スライドを表したベクトルをtrainデータとする
        # 現在は41個のスライドになってます
        data_train = new_dense_list

        ## トレインのデータの部分を作る処理と、トレインのラベルの部分を作る(持ってくる)処理は別でまとめた方がよさそう

        # 学習のために正解のラベル作成
        # correct_wb = self.ex_service.get_correct_wb()
        # correct_ws = correct_wb['大分類(13)']

        # 投げやりだけどk4からk10について
        k4_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K4_category.xlsx')
        # k5_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K5_category.xlsx')
        k6_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K6_category.xlsx')
        # k7_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K7_category.xlsx')
        # k8_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K8_category.xlsx')
        # k9_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K9_category.xlsx')
        # k10_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K10_category.xlsx')
        #
        # k12_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K12_category.xlsx')
        # k13_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K13_category.xlsx')
        # k14_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K14_category.xlsx')
        # k15_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K15_category.xlsx')
        # k16_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K16_category.xlsx')
        # k17_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K17_category.xlsx')
        # k18_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K18_category.xlsx')
        # k19_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K19_category.xlsx')

        k4_correct_ws = k4_correct_wb['大分類(13)']
        # k5_correct_ws = k5_correct_wb['大分類(13)']
        k6_correct_ws = k6_correct_wb['大分類(13)']
        # k7_correct_ws = k7_correct_wb['大分類(13)']
        # k8_correct_ws = k8_correct_wb['大分類(13)']
        # k9_correct_ws = k9_correct_wb['大分類(13)']
        # k10_correct_ws = k10_correct_wb['大分類(13)']
        #
        # k12_correct_ws = k12_correct_wb['大分類(13)']
        # k13_correct_ws = k13_correct_wb['大分類(13)']
        # k14_correct_ws = k14_correct_wb['大分類(13)']
        # k15_correct_ws = k15_correct_wb['大分類(13)']
        # k16_correct_ws = k16_correct_wb['大分類(13)']
        # k17_correct_ws = k17_correct_wb['大分類(13)']
        # k18_correct_ws = k18_correct_wb['大分類(13)']
        # k19_correct_ws = k19_correct_wb['大分類(13)']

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

        # # k7について
        # for column_num in range(2, k7_correct_ws.max_column + 1):
        #     label = []
        #     for row_num in range(2, k7_correct_ws.max_row + 1):
        #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
        #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
        #         if k7_correct_ws.cell(row=row_num, column=column_num).value is None:
        #             label.append(0)
        #         else:
        #             label.append(1)
        #     label_list.append(label)
        #
        # # k8について
        # for column_num in range(2, k8_correct_ws.max_column + 1):
        #     label = []
        #     for row_num in range(2, k8_correct_ws.max_row + 1):
        #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
        #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
        #         if k8_correct_ws.cell(row=row_num, column=column_num).value is None:
        #             label.append(0)
        #         else:
        #             label.append(1)
        #     label_list.append(label)
        #
        # # k9について
        # for column_num in range(2, k9_correct_ws.max_column + 1):
        #     label = []
        #     for row_num in range(2, k9_correct_ws.max_row + 1):
        #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
        #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
        #         if k9_correct_ws.cell(row=row_num, column=column_num).value is None:
        #             label.append(0)
        #         else:
        #             label.append(1)
        #     label_list.append(label)
        #
        # # k10について
        # for column_num in range(2, k10_correct_ws.max_column + 1):
        #     label = []
        #     for row_num in range(2, k10_correct_ws.max_row + 1):
        #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
        #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
        #         if k10_correct_ws.cell(row=row_num, column=column_num).value is None:
        #             label.append(0)
        #         else:
        #             label.append(1)
        #     label_list.append(label)
        #
        # # k12について
        # for column_num in range(2, k12_correct_ws.max_column + 1):
        #     label = []
        #     for row_num in range(2, k12_correct_ws.max_row + 1):
        #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
        #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
        #         if k12_correct_ws.cell(row=row_num, column=column_num).value is None:
        #             label.append(0)
        #         else:
        #             label.append(1)
        #     label_list.append(label)
        #
        # # k13について
        # for column_num in range(2, k13_correct_ws.max_column + 1):
        #     label = []
        #     for row_num in range(2, k13_correct_ws.max_row + 1):
        #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
        #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
        #         if k13_correct_ws.cell(row=row_num, column=column_num).value is None:
        #             label.append(0)
        #         else:
        #             label.append(1)
        #     label_list.append(label)
        #
        # # k14について
        # for column_num in range(2, k14_correct_ws.max_column + 1):
        #     label = []
        #     for row_num in range(2, k14_correct_ws.max_row + 1):
        #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
        #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
        #         if k14_correct_ws.cell(row=row_num, column=column_num).value is None:
        #             label.append(0)
        #         else:
        #             label.append(1)
        #     label_list.append(label)
        #
        # # k15について
        # for column_num in range(2, k15_correct_ws.max_column + 1):
        #     label = []
        #     for row_num in range(2, k15_correct_ws.max_row + 1):
        #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
        #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
        #         if k15_correct_ws.cell(row=row_num, column=column_num).value is None:
        #             label.append(0)
        #         else:
        #             label.append(1)
        #     label_list.append(label)
        #
        # # k16について
        # for column_num in range(2, k16_correct_ws.max_column + 1):
        #     label = []
        #     for row_num in range(2, k16_correct_ws.max_row + 1):
        #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
        #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
        #         if k16_correct_ws.cell(row=row_num, column=column_num).value is None:
        #             label.append(0)
        #         else:
        #             label.append(1)
        #     label_list.append(label)
        #
        # # k17について
        # for column_num in range(2, k17_correct_ws.max_column + 1):
        #     label = []
        #     for row_num in range(2, k17_correct_ws.max_row + 1):
        #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
        #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
        #         if k17_correct_ws.cell(row=row_num, column=column_num).value is None:
        #             label.append(0)
        #         else:
        #             label.append(1)
        #     label_list.append(label)
        #
        # # k18について
        # for column_num in range(2, k18_correct_ws.max_column + 1):
        #     label = []
        #     for row_num in range(2, k18_correct_ws.max_row + 1):
        #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
        #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
        #         if k18_correct_ws.cell(row=row_num, column=column_num).value is None:
        #             label.append(0)
        #         else:
        #             label.append(1)
        #     label_list.append(label)
        #
        # # k19について
        # for column_num in range(2, k19_correct_ws.max_column + 1):
        #     label = []
        #     for row_num in range(2, k19_correct_ws.max_row + 1):
        #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
        #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
        #         if k19_correct_ws.cell(row=row_num, column=column_num).value is None:
        #             label.append(0)
        #         else:
        #             label.append(1)
        #     label_list.append(label)

        np_label_list = np.array(label_list)
        np.save('tmp/np_label_list_k46.npy', np_label_list)
        new_label_list = np.load('tmp/np_label_list_k46.npy').tolist()

        # ここで最終的に答え(label)を決定
        label_train = new_label_list

        # print(len(dense_list))
        # print(len(label_list))

    else:
        # dictionary = corpora.Dictionary.load_from_text('tmp/txt/k4_k19_dictionary.txt')
        # dictionary = corpora.Dictionary.load_from_text('tmp/txt/k4_k6_dictionary.txt')
        # # data_train = np.load('tmp/np_dense_list.npy').tolist()
        # label_train = np.load('tmp/np_label_list_k46.npy').tolist()
        label_train = np.load('tmp/np_label_train.npy').tolist()
        new_data_train = np.load('tmp/np_new_data_train.npy').tolist()

    #
    # print(len(label_train))
    # new_data_train = self.make_data_train()
    # print(len(new_data_train))
    #
    # np_label_train = np.array(label_train)
    # np.save('tmp/np_label_train.npy', np_label_train)
    # np_new_data_train = np.array(new_data_train)
    # np.save('tmp/np_new_data_train.npy', np_new_data_train)
    #

    print('check')

    # X_train, X_test, y_train, y_test = train_test_split(data_train, label_train, random_state=0, test_size=0.1)
    X_train, X_test, y_train, y_test = train_test_split(new_data_train, label_train, test_size=0.1)

    print(label_train)

    estimator = RandomForestClassifier()
    estimator.fit(X_train, y_train)
    print('学習しました')

    tn_all, fp_all, fn_all, tp_all = 0, 0, 0, 0
    predict_list = estimator.predict(X_test)
    for predict, target in zip(predict_list, y_test):
        tn, fp, fn, tp = confusion_matrix(target, predict).ravel()
        tn_all += tn
        fp_all += fp
        fn_all += fn
        tp_all += tp

    if tp_all + fp_all != 0:
        precision = tp_all / (tp_all + fp_all)  # precision 打った正解予想のうち当たっている率、正確性
    else:
        precision = 0
    if tp_all + fn_all != 0:
        recall = tp_all / (tp_all + fn_all)  # 本当はマークされるべき部分のうち、実際に指摘できた率、再現性
    else:
        recall = 0
    if recall + precision != 0:
        f_measure = 2 * recall * precision / (recall + precision)  # f値はprecisionとrecallのバランスを表す指標
    else:
        f_measure = 0

    print('tn:{0}, fp:{1}, fn:{2}, tp:{3}'.format(tn_all, fp_all, fn_all, tp_all))
    print('precision:{0}, recall:{1}, f_measure:{2}'.format(precision, recall, f_measure))

    embedding_form = EmbeddingForm()

    d = {
        'form': embedding_form,
    }

    return render(request, 'research/mapping.html', d)


def make_embed_ml(request):
    if not os.path.exists('tmp/np_dense_list_k46.npy') or not os.path.exists(
            'tmp/np_label_list.npy') or not os.path.exists('tmp/none'):
        ###ここからの処理を行なったものを出力しておくので毎回は実行しなくて大丈夫###
        # K4について
        k4_texts_list = []
        k4_documents_list = pp_service.load_by_directory(
            'research/my_api/data/pptx/K4')  # documentsは一つのスライドを指す。複数なのは、一つのスライドが複数の文章を持っているから？
        for documents in k4_documents_list:
            texts = preprocessing(documents)
            k4_texts_list.append(texts)

        # K6について
        k6_texts_list = []
        k6_documents_list = pp_service.load_by_directory('research/my_api/data/pptx/K6')
        for documents in k6_documents_list:
            texts = preprocessing(documents)
            k6_texts_list.append(texts)

        # k5以降は_texts_listを作成していない、おそらくいらない？
        # k5_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K5')
        # k7_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K7')
        # k8_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K8')
        # k9_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K9')
        # k10_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K10')
        # k12_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K12')
        # k13_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K13')
        # k14_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K14')
        # k15_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K15')
        # k16_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K16')
        # k17_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K17')
        # k18_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K18')
        # k19_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K19')

        # all_documents_list = k4_documents_list + k6_documents_list + k7_documents_list + k8_documents_list \
        #                      + k9_documents_list + k10_documents_list + k12_documents_list + k13_documents_list \
        #                      + k14_documents_list + k15_documents_list + k16_documents_list + k17_documents_list + \
        #                      k18_documents_list + k19_documents_list

        all_documents_list = k4_documents_list + k6_documents_list

        all_texts_list = []
        for documents in all_documents_list:
            texts = preprocessing(documents)
            all_texts_list.append(texts)
        all_texts = [text for texts in all_texts_list for text in texts]

        dictionary = corpora.Dictionary(all_texts)
        # dictionary.save_as_text('tmp/txt/k4_k19_dictionary.txt')
        dictionary.save_as_text('tmp/txt/k4_k6_dictionary.txt')

        ###ここまでの処理で出てきたdictionaryとall_texts_listは出力してあるので毎回実行する必要はない###

        # dictionary = corpora.Dictionary.load_from_text('tmp/txt/k4_k19_dictionary.txt')
        dictionary = corpora.Dictionary.load_from_text('tmp/txt/k4_k6_dictionary.txt')
        # all_texts_list = yomikomi
        # all_texts_listは3次元のリスト、41個のスライドについて、それぞれが持っている文章の数だけのリストがあり、最終的な要素は単語(名詞)

        dense_list = []
        for texts in all_texts_list:
            words = [word for text in texts for word in text]
            dense = list(matutils.corpus2dense([dictionary.doc2bow(words)], num_terms=len(dictionary)).T[0])
            dense_list.append(dense)

        # 多次元listをsaveしてみる
        np_dense_list = np.array(dense_list)
        np.save('tmp/np_dense_list_k46.npy', np_dense_list)
        new_dense_list = np.load('tmp/np_dense_list_k46.npy').tolist()

        # スライドを表したベクトルをtrainデータとする
        # 現在は41個のスライドになってます
        new_data_train = new_dense_list

        ## トレインのデータの部分を作る処理と、トレインのラベルの部分を作る(持ってくる)処理は別でまとめた方がよさそう

        # 学習のために正解のラベル作成
        # correct_wb = self.ex_service.get_correct_wb()
        # correct_ws = correct_wb['大分類(13)']

        # 投げやりだけどk4からk10について
        k4_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K4_category.xlsx')
        # k5_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K5_category.xlsx')
        k6_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K6_category.xlsx')
        # k7_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K7_category.xlsx')
        # k8_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K8_category.xlsx')
        # k9_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K9_category.xlsx')
        # k10_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K10_category.xlsx')
        #
        # k12_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K12_category.xlsx')
        # k13_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K13_category.xlsx')
        # k14_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K14_category.xlsx')
        # k15_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K15_category.xlsx')
        # k16_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K16_category.xlsx')
        # k17_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K17_category.xlsx')
        # k18_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K18_category.xlsx')
        # k19_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K19_category.xlsx')

        k4_correct_ws = k4_correct_wb['大分類(13)']
        # k5_correct_ws = k5_correct_wb['大分類(13)']
        k6_correct_ws = k6_correct_wb['大分類(13)']
        # k7_correct_ws = k7_correct_wb['大分類(13)']
        # k8_correct_ws = k8_correct_wb['大分類(13)']
        # k9_correct_ws = k9_correct_wb['大分類(13)']
        # k10_correct_ws = k10_correct_wb['大分類(13)']
        #
        # k12_correct_ws = k12_correct_wb['大分類(13)']
        # k13_correct_ws = k13_correct_wb['大分類(13)']
        # k14_correct_ws = k14_correct_wb['大分類(13)']
        # k15_correct_ws = k15_correct_wb['大分類(13)']
        # k16_correct_ws = k16_correct_wb['大分類(13)']
        # k17_correct_ws = k17_correct_wb['大分類(13)']
        # k18_correct_ws = k18_correct_wb['大分類(13)']
        # k19_correct_ws = k19_correct_wb['大分類(13)']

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

        # # k7について
        # for column_num in range(2, k7_correct_ws.max_column + 1):
        #     label = []
        #     for row_num in range(2, k7_correct_ws.max_row + 1):
        #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
        #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
        #         if k7_correct_ws.cell(row=row_num, column=column_num).value is None:
        #             label.append(0)
        #         else:
        #             label.append(1)
        #     label_list.append(label)
        #
        # # k8について
        # for column_num in range(2, k8_correct_ws.max_column + 1):
        #     label = []
        #     for row_num in range(2, k8_correct_ws.max_row + 1):
        #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
        #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
        #         if k8_correct_ws.cell(row=row_num, column=column_num).value is None:
        #             label.append(0)
        #         else:
        #             label.append(1)
        #     label_list.append(label)
        #
        # # k9について
        # for column_num in range(2, k9_correct_ws.max_column + 1):
        #     label = []
        #     for row_num in range(2, k9_correct_ws.max_row + 1):
        #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
        #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
        #         if k9_correct_ws.cell(row=row_num, column=column_num).value is None:
        #             label.append(0)
        #         else:
        #             label.append(1)
        #     label_list.append(label)
        #
        # # k10について
        # for column_num in range(2, k10_correct_ws.max_column + 1):
        #     label = []
        #     for row_num in range(2, k10_correct_ws.max_row + 1):
        #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
        #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
        #         if k10_correct_ws.cell(row=row_num, column=column_num).value is None:
        #             label.append(0)
        #         else:
        #             label.append(1)
        #     label_list.append(label)
        #
        # # k12について
        # for column_num in range(2, k12_correct_ws.max_column + 1):
        #     label = []
        #     for row_num in range(2, k12_correct_ws.max_row + 1):
        #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
        #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
        #         if k12_correct_ws.cell(row=row_num, column=column_num).value is None:
        #             label.append(0)
        #         else:
        #             label.append(1)
        #     label_list.append(label)
        #
        # # k13について
        # for column_num in range(2, k13_correct_ws.max_column + 1):
        #     label = []
        #     for row_num in range(2, k13_correct_ws.max_row + 1):
        #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
        #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
        #         if k13_correct_ws.cell(row=row_num, column=column_num).value is None:
        #             label.append(0)
        #         else:
        #             label.append(1)
        #     label_list.append(label)
        #
        # # k14について
        # for column_num in range(2, k14_correct_ws.max_column + 1):
        #     label = []
        #     for row_num in range(2, k14_correct_ws.max_row + 1):
        #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
        #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
        #         if k14_correct_ws.cell(row=row_num, column=column_num).value is None:
        #             label.append(0)
        #         else:
        #             label.append(1)
        #     label_list.append(label)
        #
        # # k15について
        # for column_num in range(2, k15_correct_ws.max_column + 1):
        #     label = []
        #     for row_num in range(2, k15_correct_ws.max_row + 1):
        #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
        #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
        #         if k15_correct_ws.cell(row=row_num, column=column_num).value is None:
        #             label.append(0)
        #         else:
        #             label.append(1)
        #     label_list.append(label)
        #
        # # k16について
        # for column_num in range(2, k16_correct_ws.max_column + 1):
        #     label = []
        #     for row_num in range(2, k16_correct_ws.max_row + 1):
        #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
        #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
        #         if k16_correct_ws.cell(row=row_num, column=column_num).value is None:
        #             label.append(0)
        #         else:
        #             label.append(1)
        #     label_list.append(label)
        #
        # # k17について
        # for column_num in range(2, k17_correct_ws.max_column + 1):
        #     label = []
        #     for row_num in range(2, k17_correct_ws.max_row + 1):
        #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
        #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
        #         if k17_correct_ws.cell(row=row_num, column=column_num).value is None:
        #             label.append(0)
        #         else:
        #             label.append(1)
        #     label_list.append(label)
        #
        # # k18について
        # for column_num in range(2, k18_correct_ws.max_column + 1):
        #     label = []
        #     for row_num in range(2, k18_correct_ws.max_row + 1):
        #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
        #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
        #         if k18_correct_ws.cell(row=row_num, column=column_num).value is None:
        #             label.append(0)
        #         else:
        #             label.append(1)
        #     label_list.append(label)
        #
        # # k19について
        # for column_num in range(2, k19_correct_ws.max_column + 1):
        #     label = []
        #     for row_num in range(2, k19_correct_ws.max_row + 1):
        #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
        #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
        #         if k19_correct_ws.cell(row=row_num, column=column_num).value is None:
        #             label.append(0)
        #         else:
        #             label.append(1)
        #     label_list.append(label)

        np_label_list = np.array(label_list)
        np.save('tmp/np_label_list_k46.npy', np_label_list)
        new_label_list = np.load('tmp/np_label_list_k46.npy').tolist()

        # ここで最終的に答え(label)を決定
        label_train = new_label_list

        # print(len(dense_list))
        # print(len(label_list))

        ###新しいembeddingをその場で作る

        documents_for_model = []
        for documents in all_documents_list:
            documents_for_model += preprocessing_for_making_model(documents)

        with open('tmp/ja.char8', 'w') as f:
            for texts in all_texts_list:
                words = [word for text in texts for word in text]
                f.write(' '.join(words))

        # logging.basicConfig(format='%(asctime)s : %(levelname)s : %(message)s', level=logging.INFO)

        sentences = word2vec.Text8Corpus('tmp/ja.char8')
        model = word2vec.Word2Vec(sentences, size=300, window=50, workers=4)
        # 学習の方法は要検討

        model.most_similar(["IoT"])

        print('完了しました！')

        ###新しいembeddingをその場で作る

    else:
        # dictionary = corpora.Dictionary.load_from_text('tmp/txt/k4_k19_dictionary.txt')
        # dictionary = corpora.Dictionary.load_from_text('tmp/txt/k4_k6_dictionary.txt')
        # # data_train = np.load('tmp/np_dense_list.npy').tolist()
        # label_train = np.load('tmp/np_label_list_k46.npy').tolist()
        label_train = np.load('tmp/np_label_train.npy').tolist()
        new_data_train = np.load('tmp/np_new_data_train.npy').tolist()

    #
    # print(len(label_train))
    # new_data_train = self.make_data_train()
    # print(len(new_data_train))
    #
    # np_label_train = np.array(label_train)
    # np.save('tmp/np_label_train.npy', np_label_train)
    # np_new_data_train = np.array(new_data_train)
    # np.save('tmp/np_new_data_train.npy', np_new_data_train)
    #

    print('check')

    # X_train, X_test, y_train, y_test = train_test_split(data_train, label_train, random_state=0, test_size=0.1)
    X_train, X_test, y_train, y_test = train_test_split(new_data_train, label_train, test_size=0.1)

    print(label_train)

    estimator = RandomForestClassifier()
    estimator.fit(X_train, y_train)
    print('学習しました')

    tn_all, fp_all, fn_all, tp_all = 0, 0, 0, 0
    predict_list = estimator.predict(X_test)
    for predict, target in zip(predict_list, y_test):
        tn, fp, fn, tp = confusion_matrix(target, predict).ravel()
        tn_all += tn
        fp_all += fp
        fn_all += fn
        tp_all += tp

    if tp_all + fp_all != 0:
        precision = tp_all / (tp_all + fp_all)  # precision 打った正解予想のうち当たっている率、正確性
    else:
        precision = 0
    if tp_all + fn_all != 0:
        recall = tp_all / (tp_all + fn_all)  # 本当はマークされるべき部分のうち、実際に指摘できた率、再現性
    else:
        recall = 0
    if recall + precision != 0:
        f_measure = 2 * recall * precision / (recall + precision)  # f値はprecisionとrecallのバランスを表す指標
    else:
        f_measure = 0

    print('tn:{0}, fp:{1}, fn:{2}, tp:{3}'.format(tn_all, fp_all, fn_all, tp_all))
    print('precision:{0}, recall:{1}, f_measure:{2}'.format(precision, recall, f_measure))

    embedding_form = EmbeddingForm
    d = {
        'form': embedding_form,
    }

    return render(request, 'research/mapping.html', d)


def add_embed_ml(request):
    if not os.path.exists('tmp/np_dense_list_k46.npy') or not os.path.exists(
            'tmp/np_label_list.npy') or not os.path.exists('tmp/none'):
        ###ここからの処理を行なったものを出力しておくので毎回は実行しなくて大丈夫###
        # K4について
        k4_texts_list = []
        k4_documents_list = pp_service.load_by_directory(
            'research/my_api/data/pptx/K4')  # documentsは一つのスライドを指す。複数なのは、一つのスライドが複数の文章を持っているから？
        for documents in k4_documents_list:
            texts = preprocessing(documents)
            k4_texts_list.append(texts)

        # K6について
        k6_texts_list = []
        k6_documents_list = pp_service.load_by_directory('research/my_api/data/pptx/K6')
        for documents in k6_documents_list:
            texts = preprocessing(documents)
            k6_texts_list.append(texts)

        # k5以降は_texts_listを作成していない、おそらくいらない？
        # k5_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K5')
        # k7_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K7')
        # k8_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K8')
        # k9_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K9')
        # k10_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K10')
        # k12_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K12')
        # k13_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K13')
        # k14_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K14')
        # k15_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K15')
        # k16_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K16')
        # k17_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K17')
        # k18_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K18')
        # k19_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K19')

        # all_documents_list = k4_documents_list + k6_documents_list + k7_documents_list + k8_documents_list \
        #                      + k9_documents_list + k10_documents_list + k12_documents_list + k13_documents_list \
        #                      + k14_documents_list + k15_documents_list + k16_documents_list + k17_documents_list + \
        #                      k18_documents_list + k19_documents_list

        all_documents_list = k4_documents_list + k6_documents_list

        all_texts_list = []
        for documents in all_documents_list:
            texts = preprocessing(documents)
            all_texts_list.append(texts)
        all_texts = [text for texts in all_texts_list for text in texts]

        dictionary = corpora.Dictionary(all_texts)
        # dictionary.save_as_text('tmp/txt/k4_k19_dictionary.txt')
        dictionary.save_as_text('tmp/txt/k4_k6_dictionary.txt')

        ###ここまでの処理で出てきたdictionaryとall_texts_listは出力してあるので毎回実行する必要はない###

        # dictionary = corpora.Dictionary.load_from_text('tmp/txt/k4_k19_dictionary.txt')
        dictionary = corpora.Dictionary.load_from_text('tmp/txt/k4_k6_dictionary.txt')
        # all_texts_list = yomikomi
        # all_texts_listは3次元のリスト、41個のスライドについて、それぞれが持っている文章の数だけのリストがあり、最終的な要素は単語(名詞)

        dense_list = []
        for texts in all_texts_list:
            words = [word for text in texts for word in text]
            dense = list(matutils.corpus2dense([dictionary.doc2bow(words)], num_terms=len(dictionary)).T[0])
            dense_list.append(dense)

        # 多次元listをsaveしてみる
        np_dense_list = np.array(dense_list)
        np.save('tmp/np_dense_list_k46.npy', np_dense_list)
        new_dense_list = np.load('tmp/np_dense_list_k46.npy').tolist()

        # スライドを表したベクトルをtrainデータとする
        # 現在は41個のスライドになってます
        new_data_train = new_dense_list

        ## トレインのデータの部分を作る処理と、トレインのラベルの部分を作る(持ってくる)処理は別でまとめた方がよさそう

        # 学習のために正解のラベル作成
        # correct_wb = self.ex_service.get_correct_wb()
        # correct_ws = correct_wb['大分類(13)']

        # 投げやりだけどk4からk10について
        k4_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K4_category.xlsx')
        # k5_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K5_category.xlsx')
        k6_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K6_category.xlsx')
        # k7_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K7_category.xlsx')
        # k8_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K8_category.xlsx')
        # k9_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K9_category.xlsx')
        # k10_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K10_category.xlsx')
        #
        # k12_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K12_category.xlsx')
        # k13_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K13_category.xlsx')
        # k14_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K14_category.xlsx')
        # k15_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K15_category.xlsx')
        # k16_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K16_category.xlsx')
        # k17_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K17_category.xlsx')
        # k18_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K18_category.xlsx')
        # k19_correct_wb = load_workbook('research/my_api/data/xlsx/correct_label/K19_category.xlsx')

        k4_correct_ws = k4_correct_wb['大分類(13)']
        # k5_correct_ws = k5_correct_wb['大分類(13)']
        k6_correct_ws = k6_correct_wb['大分類(13)']
        # k7_correct_ws = k7_correct_wb['大分類(13)']
        # k8_correct_ws = k8_correct_wb['大分類(13)']
        # k9_correct_ws = k9_correct_wb['大分類(13)']
        # k10_correct_ws = k10_correct_wb['大分類(13)']
        #
        # k12_correct_ws = k12_correct_wb['大分類(13)']
        # k13_correct_ws = k13_correct_wb['大分類(13)']
        # k14_correct_ws = k14_correct_wb['大分類(13)']
        # k15_correct_ws = k15_correct_wb['大分類(13)']
        # k16_correct_ws = k16_correct_wb['大分類(13)']
        # k17_correct_ws = k17_correct_wb['大分類(13)']
        # k18_correct_ws = k18_correct_wb['大分類(13)']
        # k19_correct_ws = k19_correct_wb['大分類(13)']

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

        # # k7について
        # for column_num in range(2, k7_correct_ws.max_column + 1):
        #     label = []
        #     for row_num in range(2, k7_correct_ws.max_row + 1):
        #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
        #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
        #         if k7_correct_ws.cell(row=row_num, column=column_num).value is None:
        #             label.append(0)
        #         else:
        #             label.append(1)
        #     label_list.append(label)
        #
        # # k8について
        # for column_num in range(2, k8_correct_ws.max_column + 1):
        #     label = []
        #     for row_num in range(2, k8_correct_ws.max_row + 1):
        #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
        #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
        #         if k8_correct_ws.cell(row=row_num, column=column_num).value is None:
        #             label.append(0)
        #         else:
        #             label.append(1)
        #     label_list.append(label)
        #
        # # k9について
        # for column_num in range(2, k9_correct_ws.max_column + 1):
        #     label = []
        #     for row_num in range(2, k9_correct_ws.max_row + 1):
        #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
        #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
        #         if k9_correct_ws.cell(row=row_num, column=column_num).value is None:
        #             label.append(0)
        #         else:
        #             label.append(1)
        #     label_list.append(label)
        #
        # # k10について
        # for column_num in range(2, k10_correct_ws.max_column + 1):
        #     label = []
        #     for row_num in range(2, k10_correct_ws.max_row + 1):
        #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
        #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
        #         if k10_correct_ws.cell(row=row_num, column=column_num).value is None:
        #             label.append(0)
        #         else:
        #             label.append(1)
        #     label_list.append(label)
        #
        # # k12について
        # for column_num in range(2, k12_correct_ws.max_column + 1):
        #     label = []
        #     for row_num in range(2, k12_correct_ws.max_row + 1):
        #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
        #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
        #         if k12_correct_ws.cell(row=row_num, column=column_num).value is None:
        #             label.append(0)
        #         else:
        #             label.append(1)
        #     label_list.append(label)
        #
        # # k13について
        # for column_num in range(2, k13_correct_ws.max_column + 1):
        #     label = []
        #     for row_num in range(2, k13_correct_ws.max_row + 1):
        #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
        #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
        #         if k13_correct_ws.cell(row=row_num, column=column_num).value is None:
        #             label.append(0)
        #         else:
        #             label.append(1)
        #     label_list.append(label)
        #
        # # k14について
        # for column_num in range(2, k14_correct_ws.max_column + 1):
        #     label = []
        #     for row_num in range(2, k14_correct_ws.max_row + 1):
        #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
        #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
        #         if k14_correct_ws.cell(row=row_num, column=column_num).value is None:
        #             label.append(0)
        #         else:
        #             label.append(1)
        #     label_list.append(label)
        #
        # # k15について
        # for column_num in range(2, k15_correct_ws.max_column + 1):
        #     label = []
        #     for row_num in range(2, k15_correct_ws.max_row + 1):
        #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
        #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
        #         if k15_correct_ws.cell(row=row_num, column=column_num).value is None:
        #             label.append(0)
        #         else:
        #             label.append(1)
        #     label_list.append(label)
        #
        # # k16について
        # for column_num in range(2, k16_correct_ws.max_column + 1):
        #     label = []
        #     for row_num in range(2, k16_correct_ws.max_row + 1):
        #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
        #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
        #         if k16_correct_ws.cell(row=row_num, column=column_num).value is None:
        #             label.append(0)
        #         else:
        #             label.append(1)
        #     label_list.append(label)
        #
        # # k17について
        # for column_num in range(2, k17_correct_ws.max_column + 1):
        #     label = []
        #     for row_num in range(2, k17_correct_ws.max_row + 1):
        #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
        #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
        #         if k17_correct_ws.cell(row=row_num, column=column_num).value is None:
        #             label.append(0)
        #         else:
        #             label.append(1)
        #     label_list.append(label)
        #
        # # k18について
        # for column_num in range(2, k18_correct_ws.max_column + 1):
        #     label = []
        #     for row_num in range(2, k18_correct_ws.max_row + 1):
        #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
        #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
        #         if k18_correct_ws.cell(row=row_num, column=column_num).value is None:
        #             label.append(0)
        #         else:
        #             label.append(1)
        #     label_list.append(label)
        #
        # # k19について
        # for column_num in range(2, k19_correct_ws.max_column + 1):
        #     label = []
        #     for row_num in range(2, k19_correct_ws.max_row + 1):
        #         # print('column:{0}, row:{1}, value:{2}'.format(column_num, row_num,
        #         #                                               correct_ws.cell(row=row_num, column=column_num).value))
        #         if k19_correct_ws.cell(row=row_num, column=column_num).value is None:
        #             label.append(0)
        #         else:
        #             label.append(1)
        #     label_list.append(label)

        np_label_list = np.array(label_list)
        np.save('tmp/np_label_list_k46.npy', np_label_list)
        new_label_list = np.load('tmp/np_label_list_k46.npy').tolist()

        # ここで最終的に答え(label)を決定
        label_train = new_label_list

        # print(len(dense_list))
        # print(len(label_list))

        ###新しいembeddingをその場で作る

        with open('tmp/ja.txt', 'w', encoding='utf_8') as f:
            word_list = []
            for texts in all_texts_list:
                words = [word for text in texts for word in text]
                word_list += words
                f.write(' '.join(words))

        # logging.basicConfig(format='%(asctime)s : %(levelname)s : %(message)s', level=logging.INFO)

        sentences = word2vec.Text8Corpus('tmp/ja.txt')
        model = word2vec.Word2Vec(sentences, size=300, window=50, workers=4)
        model.save('tmp/sample.model')
        # 学習の方法は要検討

        my_word_vectors_model = model.wv

        # これはこれで正しい
        # my_word_vectors_model.save('tmp/vec_model_made_by_me.kv')
        # loaded_word_vectors = gensim.models.KeyedVectors.load('tmp/vec_model_made_by_me.kv', mmap='r')

        # print(word_vectors)
        my_word_vectors_model.save_word2vec_format('tmp/vec_model_made_by_me.vec')
        test_word_vec = gensim.models.KeyedVectors.load_word2vec_format('tmp/vec_model_made_by_me.vec')
        print('vecの値が出るはず！')
        # print(loaded_word_vectors['データ'])
        print(test_word_vec['データ'])
        # print(word_vectors['データ'])
        print('vecの値が出たよね！！？？')

        # print(type(model))

        # print(model.most_similar(["データ"]))

        print('完了しました！!!!!!!!!!!!!')

        for word in word_list:
            try:
                old_model.add(word, test_word_vec[word])
            except Exception as e:
                print(word)

        # print(type(old_model))
        #
        # print('ここまできたら嬉しいね')

        ###新しいembeddingをその場で作る

    else:
        # dictionary = corpora.Dictionary.load_from_text('tmp/txt/k4_k19_dictionary.txt')
        # dictionary = corpora.Dictionary.load_from_text('tmp/txt/k4_k6_dictionary.txt')
        # # data_train = np.load('tmp/np_dense_list.npy').tolist()
        # label_train = np.load('tmp/np_label_list_k46.npy').tolist()
        label_train = np.load('tmp/np_label_train.npy').tolist()
        new_data_train = np.load('tmp/np_new_data_train.npy').tolist()

    #
    # print(len(label_train))
    # new_data_train = self.make_data_train()
    # print(len(new_data_train))
    #
    # np_label_train = np.array(label_train)
    # np.save('tmp/np_label_train.npy', np_label_train)
    # np_new_data_train = np.array(new_data_train)
    # np.save('tmp/np_new_data_train.npy', np_new_data_train)
    #

    print('check')

    # X_train, X_test, y_train, y_test = train_test_split(data_train, label_train, random_state=0, test_size=0.1)
    X_train, X_test, y_train, y_test = train_test_split(new_data_train, label_train, test_size=0.1)

    print(label_train)

    estimator = RandomForestClassifier()
    estimator.fit(X_train, y_train)
    print('学習しました')

    tn_all, fp_all, fn_all, tp_all = 0, 0, 0, 0
    predict_list = estimator.predict(X_test)
    for predict, target in zip(predict_list, y_test):
        tn, fp, fn, tp = confusion_matrix(target, predict).ravel()
        tn_all += tn
        fp_all += fp
        fn_all += fn
        tp_all += tp

    if tp_all + fp_all != 0:
        precision = tp_all / (tp_all + fp_all)  # precision 打った正解予想のうち当たっている率、正確性
    else:
        precision = 0
    if tp_all + fn_all != 0:
        recall = tp_all / (tp_all + fn_all)  # 本当はマークされるべき部分のうち、実際に指摘できた率、再現性
    else:
        recall = 0
    if recall + precision != 0:
        f_measure = 2 * recall * precision / (recall + precision)  # f値はprecisionとrecallのバランスを表す指標
    else:
        f_measure = 0

    print('tn:{0}, fp:{1}, fn:{2}, tp:{3}'.format(tn_all, fp_all, fn_all, tp_all))
    print('precision:{0}, recall:{1}, f_measure:{2}'.format(precision, recall, f_measure))

    embedding_form = EmbeddingForm()

    d = {
        'form': embedding_form,
    }

    return render(request, 'research/mapping.html', d)


def preprocessing(documents):
    """
    documentsから前処理を行ったtexts(文章ごとに区切りのある単語の2次元リスト)にする処理のまとめ
    Args:
        documents: documents(文書のリスト)
    Returns:
        前処理をしたtexts(単語の2次元リスト)
    """
    # 文書の前処理
    # texts = self.nlp_service.documents_2_texts(documents)
    # documents = documents.remove('')
    documents = [document for document in documents if document != '']
    removed_marks_documents = [nlp_service.remove_marks(document) for document in documents]
    converted_numbers_documents = [nlp_service.convert_numbers(document) for document in
                                   removed_marks_documents]
    extracted_texts = [nlp_service.extract_identified_words(document, '名詞') for document in
                       converted_numbers_documents if
                       nlp_service.extract_identified_words(document, '名詞') != '']
    # ストップワードの処理、これは独立させたい
    stop_words = ['cid', '0', '00', '000', '0000', '00000', '000000', '0000000', '00000000', '000000000',
                  '0000000000', '00000000000', '000000000000', '0000000000000', '00000000000000', '000000000000000',
                  '0000000000000000', '00000000000000000', '000000000000000000', '0000000000000000000000000']
    extracted_texts_without_stop_word = [[word for word in extracted_text if word not in stop_words] for
                                         extracted_text in extracted_texts]
    normalized_texts = [[nlp_service.normalize_words(word) for word in text] for text in
                        extracted_texts_without_stop_word]
    return normalized_texts


def preprocessing_for_making_model(documents):
    """

    Args:
        documents:

    Returns:
        返すのはdocuments
    """
    documents = [document for document in documents if document != '']
    removed_marks_documents = [nlp_service.remove_marks(document) for document in documents]
    converted_numbers_documents = [nlp_service.convert_numbers(document) for document in
                                   removed_marks_documents]
    return converted_numbers_documents


def make_data_train():
    # if not os.path.exists('tmp/np_slide_vector_list.npy') or not os.path.exists(
    #         'tmp/np_padded_slide_vector_list.npy'):
    k4_documents_list = pp_service.load_by_directory('research/my_api/data/pptx/K4')
    k6_documents_list = pp_service.load_by_directory('research/my_api/data/pptx/K6')
    # # k5_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K5')
    # k7_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K7')
    # k8_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K8')
    # k9_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K9')
    # k10_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K10')
    # k12_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K12')
    # k13_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K13')
    # k14_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K14')
    # k15_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K15')
    # k16_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K16')
    # k17_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K17')
    # k18_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K18')
    # k19_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K19')
    #
    # all_documents_list = k4_documents_list + k6_documents_list + k7_documents_list + k8_documents_list \
    #                      + k9_documents_list + k10_documents_list + k12_documents_list + k13_documents_list \
    #                      + k14_documents_list + k15_documents_list + k16_documents_list + k17_documents_list + \
    #                      k18_documents_list + k19_documents_list

    all_documents_list = k4_documents_list + k6_documents_list

    all_texts_list = []
    for documents in all_documents_list:
        texts = preprocessing(documents)
        all_texts_list.append(texts)

    # all_texts = [text for texts in all_texts_list for text in texts]

    # dictionary = corpora.Dictionary(all_texts)
    # dictionary.save_as_text('tmp/txt/k4_k19_dictionary.txt')

    ###ここまでの処理で出てきたdictionaryとall_texts_listは出力してあるので毎回実行する必要はない###

    # dictionary = corpora.Dictionary.load_from_text('tmp/txt/k4_k19_dictionary.txt')
    # all_texts_list = yomikomi
    # all_texts_listは3次元のリスト、41個のスライドについて、それぞれが持っている文章の数だけのリストがあり、最終的な要素は単語(名詞)

    dense_list = []

    slide_list = [[word for text in texts for word in text] for texts in all_texts_list]

    print(slide_list)

    # for texts_list in all_texts_list:

    # for slide in slide_list:
    #     print(len(slide))

    words_max = max([len(slide) for slide in slide_list])

    print('maxは{}です'.format(words_max))

    slide_vector_list = []
    for slide in slide_list:
        vector_list = []
        for word in slide:
            vector_list.append(embed_service_learned.word_2_vec(word).tolist())
        slide_vector_list.append(vector_list)

    print('92 = {}'.format(len(slide_vector_list)))
    print('1000 = {}'.format(len(slide_vector_list[0])))
    print('300 = {}'.format(len(slide_vector_list[0][0])))
    # print('ベクトル = {}'.format(slide_vector_list[0][0]))
    # print(slide_vector_list)

    ###ここまでは正しい

    np_slide_vector_list = np.array(slide_vector_list)
    np.save('tmp/np_slide_vector_list', np_slide_vector_list)

    # print(all_texts_list)

    # all_texts_vector_list = []
    # for texts in all_texts_list:
    #     texts_vector_list = []
    #     for text in texts:
    #         for word in text:
    #             # print(word)
    #             texts_vector_list.append(self.embed_service.word_2_vec(word))
    #     all_texts_vector_list.append(texts_vector_list)
    #
    # np_all_texts_vector_list = np.array(all_texts_vector_list)
    # np.save('tmp/np_all_texts_vector_list.npy', np_all_texts_vector_list)
    #
    # print(np_all_texts_vector_list)
    #
    # sleep(10)

    # np_slide_vector_list = np.array(slide_vector_list)
    # print(np_slide_vector_list)
    # np.save('tmp/np_slide_vector_list.npy', np_slide_vector_list)

    padded_slide_vector_list = []
    for slide in slide_vector_list:
        padded_slide_vector = slide
        for i in range(0, words_max - len(slide)):
            zero_vec = np.zeros(300, dtype="float32")
            padded_slide_vector.append(zero_vec)
        padded_slide_vector_list.append(padded_slide_vector)

    for padded_slide_vector in padded_slide_vector_list:
        print('92回maxと同じ数字が出てくると良い')
        print(len(padded_slide_vector))

    np_padded_slide_vector_list = np.array(padded_slide_vector_list)
    np.save('tmp/np_padded_slide_vector_list', np_padded_slide_vector_list)
    # np_padded_slide_vector_list = np.array(map(lambda x: x + [0] * (words_max - len(x)), slide_vector_list))
    # np.save('tmp/np_padded_slide_vector_list.npy', np_padded_slide_vector_list)

    # padded_slide_vector_list = np_padded_slide_vector_list.tolist()
    # print('14 = {}'.format(len(padded_slide_vector_list)))
    # print('')

    # l = max(map(len, all_texts_vector_list))
    # np_padded_all_texts_vector_list = np.array(map(lambda x: x + [0] * (l - len(x)), all_texts_vector_list))

    # np.save('tmp/np_padded_all_texts_vector_list.npy', np_padded_all_texts_vector_list)
    #
    # print(np_padded_all_texts_vector_list)

    ###all_texts_listは日本語を含んでいるのでnpにはできない、しかしall_texts_listは92の長さの正しいリストなので
    ###これを元にベクトル化して、そしたらnpとして保存しよう

    # np_all_texts_list = np.array(all_texts_list)
    # np.save('tmp/np_all_texts_list.npy', np_all_texts_list)
    # for texts in all_texts_list:
    #     words = [word for text in texts for word in text]
    #     dense = list(matutils.corpus2dense([dictionary.doc2bow(words)], num_terms=len(dictionary)).T[0])
    #     dense_list.append(dense)

    # else:
    #     # all_texts_list = np.load('tmp/np_all_texts_list.npy', allow_pickle=True).tolist()
    #     # print(all_texts_list)
    #     print('check')
    #     all_texts_vector_list = np.load('tmp/np_slide_vector_list.npy').tolist()
    #     print(all_texts_vector_list)
    #     # padded_all_texts_vector_list = np.load('tmp/np_padded_all_texts_vector_list.npy').tolist()
    #     # print(padded_all_texts_vector_list)

    # 多次元listをsaveしてみる
    # np_dense_list = np.array(dense_list)
    # np.save('tmp/np_dense_list.npy', np_dense_list)
    # new_dense_list = np.load('tmp/np_dense_list.npy').tolist()

    feature_vec_list = []
    for slide_vector in slide_vector_list:
        feature_vec = np.zeros(300, dtype='float32')
        word_count = 0
        for vec in slide_vector:
            word_count += 1
            feature_vec = np.add(feature_vec, np.array(vec))
        feature_vec = np.divide(feature_vec, word_count)
        feature_vec_list.append(feature_vec)

    data_train = feature_vec_list
    return data_train
