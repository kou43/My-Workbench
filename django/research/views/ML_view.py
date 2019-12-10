from django.shortcuts import render
from django.views import View
from gensim import corpora
from gensim import matutils
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import confusion_matrix
from sklearn.model_selection import train_test_split
from openpyxl import load_workbook
import numpy as np
import os

from ..my_api.service import excel_service
from ..my_api.service import nlp_service
from ..my_api.service import power_point_service


class MLView(View):
    pp_service = power_point_service.PowerPointService()
    ex_service = excel_service.ExcelService("research/my_api/data/xlsx/ITSS+_skill.xlsx",
                                            "research/my_api/data/xlsx/ITSS+_correct_mine.xlsx")
    nlp_service = nlp_service.NlpService()

    def get(self, request):

        if not os.path.exists('tmp/np_dense_list.npy') or not os.path.exists('tmp/np_label_list.npy'):
            ###ここからの処理を行なったものを出力しておくので毎回は実行しなくて大丈夫###
            # K4について
            k4_texts_list = []
            k4_documents_list = self.pp_service.load_by_directory(
                'research/my_api/data/pptx/K4')  # documentsは一つのスライドを指す。複数なのは、一つのスライドが複数の文章を持っているから？
            for documents in k4_documents_list:
                texts = self.preprocessing(documents)
                k4_texts_list.append(texts)

            # K6について
            k6_texts_list = []
            k6_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K6')
            for documents in k6_documents_list:
                texts = self.preprocessing(documents)
                k6_texts_list.append(texts)

            # k5以降は_texts_listを作成していない、おそらくいらない？
            # k5_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K5')
            k7_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K7')
            k8_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K8')
            k9_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K9')
            k10_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K10')
            k12_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K12')
            k13_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K13')
            k14_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K14')
            k15_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K15')
            k16_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K16')
            k17_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K17')
            k18_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K18')
            k19_documents_list = self.pp_service.load_by_directory('research/my_api/data/pptx/K19')

            all_documents_list = k4_documents_list + k6_documents_list + k7_documents_list + k8_documents_list \
                                 + k9_documents_list + k10_documents_list + k12_documents_list + k13_documents_list \
                                 + k14_documents_list + k15_documents_list + k16_documents_list + k17_documents_list + \
                                 k18_documents_list + k19_documents_list

            all_texts_list = []
            for documents in all_documents_list:
                texts = self.preprocessing(documents)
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

        # 最初にやった機械学習のsample########################################################################
        # 辞書作成、保存
        # dictionary_sample = corpora.Dictionary(words1)
        # # # no_berow: 使われてる文章がno_berow個以下の単語無視
        # # # no_above: 使われてる文章の割合がno_above以上の場合無視
        # # dictionary.filter_extremes(no_below=20, no_above=0.3)
        # # dictionaryのsave
        # # 今はdictionary元の単語も少ないし、保存場所もtmpにしておく
        # # dictionary.save_as_text('tmp/txt/dictionary.txt')
        # # ちなみにロード
        # # dictionary = corppra.Dictionary.load_from_text('file')
        # # textsをbowしたコーパスを作成、保存
        # corpus_sample = list(map(dictionary_sample.doc2bow, words1))
        # dense_list_sample = []
        # for sentence in corpus_sample:
        #     dense = list(matutils.corpus2dense([sentence], num_terms=len(dictionary_sample)).T[0])
        #     dense_list_sample.append(dense)
        # # 1つのスライドに含まれる全ての文章ごとの特徴ベクトル(1つ目のスライドは478個)
        # data_train_sample = dense_list_sample
        # # 正解のラベル、今回は適当に作成
        # list1 = [1] * 200
        # list2 = [2] * 200
        # list3 = [3] * 78
        # label_train_sample = list1 + list2 + list3
        # # 予測機の作成
        # estimator_sample = RandomForestClassifier()
        # # 学習させる、要素数が一致している必要あり
        # estimator_sample.fit(data_train_sample, label_train_sample)
        # # 作成したモデルで予測してみる
        # # print(estimator_sample.predict(data_train_sample))
        # # 正確性の評価をしてみる、ここでは1組の説明変数に対して1つの数字が答え
        # print(estimator_sample.score(data_train_sample, label_train_sample))
        # # クロスバリデーションしてみる、ここでも1組みの説明変数に対して1つの数字で対応させないとうまくいかない、答えがベクトルだとできない？
        # # print(cross_val_score(estimator_sample, data_train_sample, label_train_sample))
        # # これはクロスバリデーションではなくデータを自分で分ける方法
        # # data_train_s, data_test_s, label_train_s, label_test_s = train_test_split(data_train, label_train,
        # #                                                                           test_size=0.4)
        # # ここまでが最初のランダムフォレストサンプル#############################################################

        d = {
            # 'all_words': all_words,
            'dictionary': dictionary,
            # 'corpus': corpus,
            # 'data_train': data_train,
            'label_train': label_train,
        }

        return render(request, 'research/ml.html', d)

    def post(self, request):
        pass

    def preprocessing(self, documents):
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
        removed_marks_documents = [self.nlp_service.remove_marks(document) for document in documents]
        converted_numbers_documents = [self.nlp_service.convert_numbers(document) for document in
                                       removed_marks_documents]
        extracted_texts = [self.nlp_service.extract_identified_words(document, '名詞') for document in
                           converted_numbers_documents if
                           self.nlp_service.extract_identified_words(document, '名詞') != '']
        # ストップワードの処理、これは独立させたい
        stop_words = ['cid', '0', '00', '000', '0000', '00000', '000000', '0000000', '00000000', '000000000',
                      '0000000000', '00000000000', '000000000000', '0000000000000', '00000000000000', '000000000000000',
                      '0000000000000000', '00000000000000000', '000000000000000000', '0000000000000000000000000']
        extracted_texts_without_stop_word = [[word for word in extracted_text if word not in stop_words] for
                                             extracted_text in extracted_texts]
        normalized_texts = [[self.nlp_service.normalize_words(word) for word in text] for text in
                            extracted_texts_without_stop_word]
        return normalized_texts
