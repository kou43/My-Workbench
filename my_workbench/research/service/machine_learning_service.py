import os

import gensim
import pickle
import numpy as np
from django.shortcuts import render
from gensim import corpora
from gensim import matutils
from gensim import models
from gensim.models import word2vec
from openpyxl import load_workbook
from scipy import spatial
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import confusion_matrix
from sklearn.model_selection import train_test_split

from research.service import characterization_service
from research.service import preprocessing_service
from ..forms import MappingForm
from ..models import CorrectMap, ITSS, Material, MaterialWord, Mapping
from ..models import ITSSCategoryLectureByML


class MachineLearningService:
    """
    機械学習に関する操作を行う

    Attributes:
        prepro_service: 前処理のサービス
        char_service: 特徴化のサービス
        trained_model: 学習済み分散表現モデル
    """

    def __init__(self):
        self.prepro_service = preprocessing_service.PreprocessingService()
        self.char_service = characterization_service.CharacterizationService()
        self.trained_model = gensim.models.KeyedVectors.load_word2vec_format(
            'research/static/data/model/embedding_model/bin_model.vec', binary=True)

    def make_bow_itss_model(self):
        """
        BoWで特徴化、Random Forestによる学習モデルの作成、マッピングの予測、評価。このメソッドを実行しながらモデルを確定させる。

        Returns:
            学習に用いたmaterialのidリスト
        """
        if not os.path.exists('research/static/data/dictionary/smart_se_itss_dictionary.txt'):
            material_list = Material.objects.filter(department='smart_se').order_by('id')
            itss_list = ITSS.objects.filter(classification='category').order_by('id')
            material_texts = []
            for material in material_list:
                material_word_queryset = MaterialWord.objects.filter(material_id=material.id).order_by('id')
                material_words = [material_word.word for material_word in material_word_queryset]
                material_texts.append(material_words)
            itss_documents = [itss.item for itss in itss_list]
            itss_texts = self.prepro_service.preprocess_documents(itss_documents)
            all_texts = material_texts + itss_texts
            dictionary = corpora.Dictionary(all_texts)
            dictionary.save_as_text('research/static/data/dictionary/smart_se_itss_dictionary.txt')
        else:
            dictionary = corpora.Dictionary.load_from_text(
                'research/static/data/dictionary/smart_se_itss_dictionary.txt')

        if not os.path.exists('research/static/data/numerical_value/explanatory_variable_bow_smart_se.npy'):
            explanatory_variable = []
            material_list = Material.objects.filter(department='smart_se').order_by('id')
            for material in material_list:
                material_word_queryset = MaterialWord.objects.filter(material_id=material.id).order_by('id')
                material_words = [material_word.word for material_word in material_word_queryset]
                train_dense = list(
                    matutils.corpus2dense([dictionary.doc2bow(material_words)], num_terms=len(dictionary)).T[0])
                explanatory_variable.append(train_dense)
            np_explanatory_variable = np.array(explanatory_variable)
            np.save('research/static/data/numerical_value/explanatory_variable_bow_smart_se.npy',
                    np_explanatory_variable)
        else:
            explanatory_variable = np.load(
                'research/static/data/numerical_value/explanatory_variable_bow_smart_se.npy').tolist()

        if not os.path.exists(
                'research/static/data/numerical_value/objective_variable_embedding_label_itss_smart_se.npy'):
            itss_list = ITSS.objects.filter(classification='大分類').order_by('id')
            material_list = Material.objects.filter(department='smart_se').order_by('id')
            objective_variable = []
            for material in material_list:
                correct_map_list = CorrectMap.objects.filter(material_id=material.id).order_by('id')
                correct_learning_standard_id_list = [correct_map.learning_standard_id for correct_map in
                                                     correct_map_list]
                one_label = [1 if itss.id in correct_learning_standard_id_list else 0 for itss in itss_list]
                objective_variable.append(one_label)
            np_objective_variable = np.array(objective_variable)
            np.save('research/static/data/numerical_value/objective_variable_embedding_label_itss_smart_se.npy',
                    np_objective_variable)
        else:
            objective_variable = np.load(
                'research/static/data/numerical_value/objective_variable_embedding_label_itss_smart_se.npy')

        print('学習時の説明変数とラベル数の確認　{0} = {1}'.format(len(explanatory_variable), len(objective_variable)))

        # ここから機械学習
        # 初めにモデルについて
        X = explanatory_variable
        X_index = range(0, len(explanatory_variable))
        y = objective_variable
        y_index = range(0, len(objective_variable))
        X_train_index, X_test_index, y_train_index, y_test_index = train_test_split(X_index, y_index, test_size=0.1)
        print('indexの確認')
        print(X_train_index, X_test_index, y_train_index, y_test_index)
        # X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.1, random_state=0)
        X_train = [explanatory_variable[index] for index in X_train_index]
        X_test = [explanatory_variable[index] for index in X_test_index]
        y_train = [objective_variable[index] for index in y_train_index]
        y_test = [objective_variable[index] for index in y_test_index]
        print(len(X_train), len(y_train), len(X_test), len(y_test))
        estimator = RandomForestClassifier(random_state=0)
        estimator.fit(X_train, y_train)
        print('学習しました')
        print('score: {}'.format(estimator.score(X_test, y_test)))
        predict_list = estimator.predict(X_test)

        filename = 'research/static/data/model/machine_learning_model/bow_itss_model.sav'
        pickle.dump(estimator, open(filename, 'wb'))

        # これでそのままestimatorとして使える
        loaded_estimator = pickle.load(open(filename, 'rb'))

        # 学習に使用するデータを手動で選択する…
        material_list = Material.objects.filter(department='smart_se').order_by('id')
        learned_material_id_bow_list = [material_list[index].id for index in X_train_index]
        f = open('research/static/data/numerical_value/learned_material_id_bow_list.txt', 'wb')
        pickle.dump(learned_material_id_bow_list, f)

        tn_all, fp_all, fn_all, tp_all = 0, 0, 0, 0
        number_count = 0
        for predict, correct_result in zip(predict_list, y_test):
            number_count += 1
            print(correct_result)
            print(predict)
            tn = 0
            fp = 0
            fn = 0
            tp = 0
            print(confusion_matrix(correct_result, predict).flatten())
            tn_all += tn
            fp_all += fp
            fn_all += fn
            tp_all += tp
            print('tn:{0}, fp:{1}, fn:{2}, tp:{3}'.format(tn, fp, fn, tp))
            print('all_tn:{0}, all_fp:{1}, all_fn:{2}, all_tp:{3}'.format(tn_all, fp_all, fn_all, tp_all))

            # for index, cell in enumerate(predict):
            #     if cell == 1:
            #         ml_result_model = ITSSCategoryLectureByML()
            #         ml_result_model.lecture_id = y_test_number[number_count - 1] + 9
            #         ml_result_model.itss_category_id = index + 1
            #         ml_result_model.save()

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

        # # 自分でテスト用のものを選択している
        # test_number = [40, 9, 56, 19, 43, 45, 29, 32, 15, 20]
        # X_test_number = test_number
        # y_test_number = test_number
        # X_train_number = list(range(0, len(data_train)))
        # y_train_number = list(range(0, len(data_train)))
        # for number in test_number:
        #     X_train_number.remove(number)
        # for number in test_number:
        #     y_train_number.remove(number)
        # # 手動でテストのものを学習から避けています
        # new_X_train = []
        # new_X_test = []
        # new_y_train = []
        # new_y_test = []
        # for number in X_train_number:
        #     new_X_train.append(data_train[number])
        # for number in X_test_number:
        #     new_X_test.append(data_train[number])
        # for number in y_train_number:
        #     new_y_train.append(label_train[number])
        # for number in y_test_number:
        #     new_y_test.append(label_train[number])
        # print(len(new_X_train), len(new_y_train), len(new_X_test), len(new_y_test))
        # print('テストに使っているスライドのindex(0始まり)は、{}'.format(X_test_number))
        # ## ここからnewと入れ替えてみる
        # estimator = RandomForestClassifier(random_state=0)
        # estimator.fit(new_X_train, new_y_train)
        # print('学習しました')

        # tn_all, fp_all, fn_all, tp_all = 0, 0, 0, 0
        #
        # number_count = 0
        # predict_list = estimator.predict(new_X_test)
        # for predict, correct_result in zip(predict_list, new_y_test):
        #     number_count += 1
        #     print(correct_result)
        #     print(predict)
        #     tn = 0
        #     fp = 0
        #     fn = 0
        #     tp = 0
        #     print(confusion_matrix(correct_result, predict).flatten())
        #     tn_all += tn
        #     fp_all += fp
        #     fn_all += fn
        #     tp_all += tp
        #     print('tn:{0}, fp:{1}, fn:{2}, tp:{3}'.format(tn, fp, fn, tp))
        #     print('all_tn:{0}, all_fp:{1}, all_fn:{2}, all_tp:{3}'.format(tn_all, fp_all, fn_all, tp_all))
        #
        #     for index, cell in enumerate(predict):
        #         if cell == 1:
        #             ml_result_model = ITSSCategoryLectureByML()
        #             ml_result_model.lecture_id = y_test_number[number_count - 1] + 9
        #             ml_result_model.itss_category_id = index + 1
        #             ml_result_model.save()
        #
        # if tp_all + fp_all != 0:
        #     precision = tp_all / (tp_all + fp_all)  # precision 打った正解予想のうち当たっている率、正確性
        # else:
        #     precision = 0
        # if tp_all + fn_all != 0:
        #     recall = tp_all / (tp_all + fn_all)  # 本当はマークされるべき部分のうち、実際に指摘できた率、再現性
        # else:
        #     recall = 0
        # if recall + precision != 0:
        #     f_measure = 2 * recall * precision / (recall + precision)  # f値はprecisionとrecallのバランスを表す指標
        # else:
        #     f_measure = 0
        #
        # print('tn:{0}, fp:{1}, fn:{2}, tp:{3}'.format(tn_all, fp_all, fn_all, tp_all))
        # print('precision:{0}, recall:{1}, f_measure:{2}'.format(precision, recall, f_measure))
        return learned_material_id_bow_list

        # mapping_form = MappingForm()

        # d = {
        #     'form': mapping_form,
        #     'ml_kind': 'BoWによるML',
        #     'tn': tn_all,
        #     'fp': fp_all,
        #     'fn': fn_all,
        #     'tp': tp_all,
        #     'precision': precision,
        #     'recall': recall,
        #     'f_measure': f_measure,
        # }

    def predict(self, material_list, characterization_method, method):
        """
        作成したランダムフォレストのモデルで実際に予測する

        Args:
            material_list: 教材のリスト
            characterization_method: 特徴化手法
            method: マッピング手法
        """
        if characterization_method == 'bow':
            filename = 'research/static/data/model/machine_learning_model/bow_itss_model.sav'
            loaded_estimator = pickle.load(open(filename, 'rb'))
            if not os.path.exists('research/static/data/dictionary/smart_se_itss_dictionary.txt'):
                material_list = Material.objects.filter(department='smart_se').order_by('id')
                itss_list = ITSS.objects.filter(classification='category').order_by('id')
                material_texts = []
                for material in material_list:
                    material_word_queryset = MaterialWord.objects.filter(material_id=material.id).order_by('id')
                    material_words = [material_word.word for material_word in material_word_queryset]
                    material_texts.append(material_words)
                itss_documents = [itss.item for itss in itss_list]
                itss_texts = self.prepro_service.preprocess_documents(itss_documents)
                all_texts = material_texts + itss_texts
                dictionary = corpora.Dictionary(all_texts)
                dictionary.save_as_text('research/static/data/dictionary/smart_se_itss_dictionary.txt')
            else:
                dictionary = corpora.Dictionary.load_from_text(
                    'research/static/data/dictionary/smart_se_itss_dictionary.txt')

            for material in material_list:
                learning_standard_list = ITSS.objects.filter(classification='category').order_by('id')
                material_word_queryset = MaterialWord.objects.filter(material_id=material.id).order_by('id')
                material_words = [material_word.word for material_word in material_word_queryset]
                explanatory_variable = []
                dense = list(
                    matutils.corpus2dense([dictionary.doc2bow(material_words)], num_terms=len(dictionary)).T[0])
                explanatory_variable.append(dense)
                predict_list = loaded_estimator.predict(explanatory_variable)
                predict = [flg for predict in predict_list for flg in predict]
                for index, flg in enumerate(predict):
                    if flg == 1:
                        mapping = Mapping()
                        mapping.material_id = material.id
                        mapping.learning_standard_id = learning_standard_list[index].id
                        mapping.method_id = method.id
                        mapping.save()
                    else:
                        continue

        elif characterization_method == 'embedding_learned':
            filename = 'research/static/data/model/machine_learning_model/embedding_itss_model.sav'
            loaded_estimator = pickle.load(open(filename, 'rb'))

            for material in material_list:
                learning_standard_list = ITSS.objects.filter(classification='category').order_by('id')
                material_word_queryset = MaterialWord.objects.filter(material_id=material.id).order_by('id')
                material_words = [material_word.word for material_word in material_word_queryset]
                explanatory_variable = []
                material_vec = self.char_service.word_list_2_vec(material_words)
                explanatory_variable.append(material_vec)
                predict_list = loaded_estimator.predict(explanatory_variable)
                predict = [flg for predict in predict_list for flg in predict]
                for index, flg in enumerate(predict):
                    if flg == 1:
                        mapping = Mapping()
                        mapping.material_id = material.id
                        mapping.learning_standard_id = learning_standard_list[index].id
                        mapping.method_id = method.id
                        mapping.save()
                    else:
                        continue
        else:
            pass

    def make_embedding_itss_model(self):
        """
        分散表現で特徴化、ランダムフォレストによりモデルを作成。
        """
        if not os.path.exists('research/static/data/numerical_value/explanatory_variable_embedding_smart_se.npy'):
            explanatory_variable = []
            material_list = Material.objects.filter(department='smart_se').order_by('id')
            for material in material_list:
                material_words = self.prepro_service.get_material_words(material.id)
                material_vec = self.char_service.word_list_2_vec(material_words)
                explanatory_variable.append(material_vec)
            np_explanatory_variable = np.array(explanatory_variable)
            np.save('research/static/data/numerical_value/explanatory_variable_embedding_smart_se.npy',
                    np_explanatory_variable)
        else:
            explanatory_variable = np.load(
                'research/static/data/numerical_value/explanatory_variable_embedding_smart_se.npy').tolist()

        if not os.path.exists(
                'research/static/data/numerical_value/objective_variable_embedding_label_itss_smart_se.npy'):
            itss_list = ITSS.objects.filter(classification='大分類').order_by('id')
            objective_variable = []
            for material in material_list:
                correct_map_list = CorrectMap.objects.filter(material_id=material.id).order_by('id')
                correct_learning_standard_id_list = [correct_map.learning_standard_id for correct_map in
                                                     correct_map_list]
                one_label = [1 if itss.id in correct_learning_standard_id_list else 0 for itss in itss_list]
                objective_variable.append(one_label)
            np_objective_variable = np.array(objective_variable)
            np.save('research/static/data/numerical_value/objective_variable_embedding_label_itss_smart_se.npy',
                    np_objective_variable)
        else:
            objective_variable = np.load(
                'research/static/data/numerical_value/objective_variable_embedding_label_itss_smart_se.npy')

        X = explanatory_variable
        X_index = range(0, len(explanatory_variable))
        y = objective_variable
        y_index = range(0, len(objective_variable))
        X_train_index, X_test_index, y_train_index, y_test_index = train_test_split(X_index, y_index, test_size=0.1,
                                                                                    random_state=0)
        print('indexの確認')
        print(X_train_index, X_test_index, y_train_index, y_test_index)
        # X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.1, random_state=0)
        X_train = [explanatory_variable[index] for index in X_train_index]
        X_test = [explanatory_variable[index] for index in X_test_index]
        y_train = [objective_variable[index] for index in y_train_index]
        y_test = [objective_variable[index] for index in y_test_index]
        print(len(X_train), len(y_train), len(X_test), len(y_test))
        estimator = RandomForestClassifier(random_state=0)
        estimator.fit(X_train, y_train)
        print('学習しました')
        print('score: {}'.format(estimator.score(X_test, y_test)))
        predict_list = estimator.predict(X_test)

        filename = 'research/static/data/model/machine_learning_model/embedding_itss_model.sav'
        pickle.dump(estimator, open(filename, 'wb'))

        # これでそのままestimatorとして使える
        loaded_estimator = pickle.load(open(filename, 'rb'))

        # 学習に使用するデータを手動で選択する…
        material_list = Material.objects.filter(department='smart_se').order_by('id')
        learned_material_id_embedding_list = [material_list[index].id for index in X_train_index]
        f = open('research/static/data/numerical_value/learned_material_id_embedding_list.txt', 'wb')
        pickle.dump(learned_material_id_embedding_list, f)

        tn_all, fp_all, fn_all, tp_all = 0, 0, 0, 0
        number_count = 0
        for predict, correct_result in zip(predict_list, y_test):
            number_count += 1
            print(correct_result)
            print(predict)
            tn = 0
            fp = 0
            fn = 0
            tp = 0
            print(confusion_matrix(correct_result, predict).flatten())
            tn_all += tn
            fp_all += fp
            fn_all += fn
            tp_all += tp
            print('tn:{0}, fp:{1}, fn:{2}, tp:{3}'.format(tn, fp, fn, tp))
            print('all_tn:{0}, all_fp:{1}, all_fn:{2}, all_tp:{3}'.format(tn_all, fp_all, fn_all, tp_all))

            # for index, cell in enumerate(predict):
            #     if cell == 1:
            #         ml_result_model = ITSSCategoryLectureByML()
            #         ml_result_model.lecture_id = y_test_number[number_count - 1] + 9
            #         ml_result_model.itss_category_id = index + 1
            #         ml_result_model.save()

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

        # # 自分でテスト用のものを選択している
        # test_number = [40, 9, 56, 19, 43, 45, 29, 32, 15, 20]
        # X_test_number = test_number
        # y_test_number = test_number
        # X_train_number = list(range(0, len(data_train)))
        # y_train_number = list(range(0, len(data_train)))
        # for number in test_number:
        #     X_train_number.remove(number)
        # for number in test_number:
        #     y_train_number.remove(number)
        # # 手動でテストのものを学習から避けています
        # new_X_train = []
        # new_X_test = []
        # new_y_train = []
        # new_y_test = []
        # for number in X_train_number:
        #     new_X_train.append(data_train[number])
        # for number in X_test_number:
        #     new_X_test.append(data_train[number])
        # for number in y_train_number:
        #     new_y_train.append(label_train[number])
        # for number in y_test_number:
        #     new_y_test.append(label_train[number])
        # print(len(new_X_train), len(new_y_train), len(new_X_test), len(new_y_test))
        # print('テストに使っているスライドのindex(0始まり)は、{}'.format(X_test_number))
        # ## ここからnewと入れ替えてみる
        # estimator = RandomForestClassifier(random_state=0)
        # estimator.fit(new_X_train, new_y_train)
        # print('学習しました')

        # tn_all, fp_all, fn_all, tp_all = 0, 0, 0, 0
        #
        # number_count = 0
        # predict_list = estimator.predict(new_X_test)
        # for predict, correct_result in zip(predict_list, new_y_test):
        #     number_count += 1
        #     print(correct_result)
        #     print(predict)
        #     tn = 0
        #     fp = 0
        #     fn = 0
        #     tp = 0
        #     print(confusion_matrix(correct_result, predict).flatten())
        #     tn_all += tn
        #     fp_all += fp
        #     fn_all += fn
        #     tp_all += tp
        #     print('tn:{0}, fp:{1}, fn:{2}, tp:{3}'.format(tn, fp, fn, tp))
        #     print('all_tn:{0}, all_fp:{1}, all_fn:{2}, all_tp:{3}'.format(tn_all, fp_all, fn_all, tp_all))
        #
        #     for index, cell in enumerate(predict):
        #         if cell == 1:
        #             ml_result_model = ITSSCategoryLectureByML()
        #             ml_result_model.lecture_id = y_test_number[number_count - 1] + 9
        #             ml_result_model.itss_category_id = index + 1
        #             ml_result_model.save()
        #
        # if tp_all + fp_all != 0:
        #     precision = tp_all / (tp_all + fp_all)  # precision 打った正解予想のうち当たっている率、正確性
        # else:
        #     precision = 0
        # if tp_all + fn_all != 0:
        #     recall = tp_all / (tp_all + fn_all)  # 本当はマークされるべき部分のうち、実際に指摘できた率、再現性
        # else:
        #     recall = 0
        # if recall + precision != 0:
        #     f_measure = 2 * recall * precision / (recall + precision)  # f値はprecisionとrecallのバランスを表す指標
        # else:
        #     f_measure = 0
        #
        # print('tn:{0}, fp:{1}, fn:{2}, tp:{3}'.format(tn_all, fp_all, fn_all, tp_all))
        # print('precision:{0}, recall:{1}, f_measure:{2}'.format(precision, recall, f_measure))
        return learned_material_id_embedding_list

    # def make_embed_ml(request):
    #     if not os.path.exists('tmp/txt/all_words.txt') or not os.path.exists(
    #             'tmp/numerical_value/data_train_make_embed_all.npy'):
    #         k4_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K4')
    #         # k5_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K5')
    #         k6_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K6')
    #         k7_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K7')
    #         k8_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K8')
    #         k9_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K9')
    #         k10_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K10')
    #         # k11_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K11')
    #         k12_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K12')
    #         k13_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K13')
    #         k14_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K14')
    #         k15_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K15')
    #         k16_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K16')
    #         k17_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K17')
    #         k18_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K18')
    #         k19_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K19')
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
    # def add_embed_ml(request):
    #     if not os.path.exists('tmp/numerical_value/data_train_add_embed_all.npy'):
    #         # k4_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K4')
    #         # # k5_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K5')
    #         # k6_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K6')
    #         # k7_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K7')
    #         # k8_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K8')
    #         # k9_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K9')
    #         # k10_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K10')
    #         # # k11_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K11')
    #         # k12_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K12')
    #         # k13_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K13')
    #         # k14_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K14')
    #         # k15_documents_list = prepro_service.load_by_directory('research/static/data/pptx/K15')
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
