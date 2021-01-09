import os
import pickle
import time

import numpy as np
from gensim import corpora, matutils
from scipy import spatial

from .characterization_service import CharacterizationService
from .evaluation_service import EvaluationService
from .machine_learning_service import MachineLearningService
from .preprocessing_service import PreprocessingService
from ..models import Mapping, MaterialWord, Method, Material, ITSS


class MappingService:
    """
    マッピングに関する操作を行う

    Attributes:
        prepro_service: 前処理のサービス
        char_service: 特徴化のサービス
    """

    def __init__(self):
        self.prepro_service = PreprocessingService()
        self.char_service = CharacterizationService()
        self.evalu_service = EvaluationService()
        self.ml_service = MachineLearningService()

    def map(self, material_list, learning_standard_list, method):
        """
        指定の教材と学習基準に対し、指定の特徴化手法とマッピング手法を適用する(重み付けの指定も可)

        Args:
            material_list (list[Material]): 講義モデルのリスト
            learning_standard_list (list[LearningStandard]): 学習基準モデルのリスト
            method: 手法をまとめたモデル

        Returns:
            Mappingのsummaryを返す(appendしやすい形式で)、できるかな、現在(2020/05/03)はdictionaryで返す
        """

        characterization_method = method.characterization_method
        mapping_method = method.mapping_method
        weighting = method.weighting

        # マッピングの処理時間計測用
        start_time = time.time()

        # 最終的に返すdictionary
        result_dictionary = {}

        # これは手動で閾値を確認するための処理
        if method.mapping_method == 'threshold' and method.characterization_method == 'embedding_learned':
            self.check_embedding_threshold(material_list, learning_standard_list, method)
        # これは手動で閾値を確認するための処理
        if method.mapping_method == 'threshold' and method.characterization_method == 'bow':
            self.check_bow_threshold(material_list, learning_standard_list, method)
        # mapping_methodのifの中に特徴化手法のifを用意している。条件分岐はもっと汎用的にするべき。
        elif mapping_method == 'cosine_word':
            if characterization_method == 'embedding_learned':
                # データの整形
                for material_index, material in enumerate(material_list):
                    result = []
                    print('{0}: {1} / {2}'.format(material.subtitle, material_index + 1, len(material_list)))

                    # 実際に単語とベクトル化し、コサイン距離で比較する処理
                    # 閾値は直接指定
                    for learning_standard_index, learning_standard in enumerate(learning_standard_list):
                        similar_count = 0
                        mapping = Mapping()
                        print("index: {0} / {1}".format(learning_standard_index + 1, len(learning_standard_list)))
                        learning_standard_words = self.prepro_service.sentence_2_identified_words(
                            learning_standard.item,
                            '名詞')
                        for learning_standard_word in learning_standard_words:
                            learning_standard_word_vec = self.char_service.word_2_vec(learning_standard_word)
                            if np.allclose(learning_standard_word_vec, np.zeros(300, dtype='float32')):
                                continue
                            material_words = MaterialWord.objects.filter(material_id=material.id).order_by('id')
                            for material_word in material_words:
                                material_word_vec = self.char_service.word_2_vec(material_word.word)
                                if np.allclose(material_word_vec, np.zeros(300, dtype='float32')):
                                    continue
                                similarity = 1 - spatial.distance.cosine(learning_standard_word_vec,
                                                                         material_word_vec)
                                if 0.53 <= similarity:
                                    if weighting == 'bold' and material_word.word_style == 'bold':
                                        similar_count += 2
                                    else:
                                        similar_count += 1
                        print('similar_count: {}'.format(similar_count))
                        if similar_count >= 50:
                            correspondence_flag = 1
                            mapping.material_id = material.id
                            mapping.learning_standard_id = learning_standard.id
                            mapping.save()
                        else:
                            correspondence_flag = 0
                        result.append(correspondence_flag)
                    result_dictionary[material.subtitle] = result
            elif characterization_method == 'bow' or characterization_method == 'tf_idf':
                pass

        elif mapping_method == 'cosine_average':
            if characterization_method == 'embedding_learned':
                material_vec_list, learning_standard_vec_list = self.char_service.material_list_and_learning_standard_list_2_each_vec_list(
                    material_list,
                    learning_standard_list,
                    characterization_method,
                    weighting)
                for material_index, material_vec in enumerate(material_vec_list):
                    result = []
                    print('material: {0}/{1}'.format(material_index + 1, len(material_list)))
                    for learning_standard_index, learning_standard_vec in enumerate(learning_standard_vec_list):
                        print("index: {0} / {1}".format(learning_standard_index + 1, len(learning_standard_list)))
                        similarity = 1 - spatial.distance.cosine(learning_standard_vec,
                                                                 material_vec)
                        print('similarity: {}'.format(similarity))
                        if similarity >= 0.53:
                            correspondence_flag = 1
                            mapping = Mapping()
                            mapping.material_id = material_list[material_index].id
                            mapping.learning_standard_id = learning_standard_list[learning_standard_index].id
                            mapping.method_id = method.id
                            mapping.save()
                        else:
                            correspondence_flag = 0
                        result.append(correspondence_flag)
                    result_dictionary[material_list[material_index].subtitle] = result
            elif characterization_method == 'bow' and material_list[0].department == 'smart_se':
                if not os.path.exists('research/static/data/dictionary/smart_se_itss_dictionary.txt'):
                    smart_se_material_list = Material.objects.filter(department='smart_se').order_by('id')
                    itss_list = ITSS.objects.filter(classification='category').order_by('id')
                    material_texts = []
                    for smart_se_material in smart_se_material_list:
                        material_word_queryset = MaterialWord.objects.filter(material_id=smart_se_material.id).order_by(
                            'id')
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
                    material_word_queryset = MaterialWord.objects.filter(material_id=material.id).order_by('id')
                    material_words = [material_word.word for material_word in material_word_queryset]
                    material_vec = list(
                        matutils.corpus2dense([dictionary.doc2bow(material_words)], num_terms=len(dictionary)).T[0])
                    for learning_standard in learning_standard_list:
                        learning_standard_words = self.prepro_service.sentence_2_identified_words(
                            learning_standard.item, '名詞')
                        learning_standard_vec = list(
                            matutils.corpus2dense([dictionary.doc2bow(learning_standard_words)],
                                                  num_terms=len(dictionary)).T[0])
                        similarity = 1 - spatial.distance.cosine(learning_standard_vec, material_vec)
                        print(similarity)
                        if similarity >= 0:  # あろうことか閾値は0の時に最も良い結果になった。これは全て対応ありとして計算したものが数値としても最も良いことになる。結果として下限が分かったのは良い。
                            mapping = Mapping()
                            mapping.material_id = material.id
                            mapping.learning_standard_id = learning_standard.id
                            mapping.method_id = method.id
                            mapping.save()
                        else:
                            pass
            elif characterization_method == 'tf_idf':
                pass

        elif mapping_method == 'random_forest':
            if characterization_method == 'embedding_learned':
                f = open('research/static/data/numerical_value/learned_material_id_embedding_list.txt', 'rb')
                learned_material_id_embedding_list = pickle.load(f)
                material_list = [material for material in material_list if
                                 material.id not in learned_material_id_embedding_list]
                self.ml_service.predict(material_list, characterization_method, method)
            elif characterization_method == 'bow':
                # 現在Smart SEのみ対応
                # 渡すmaterial_listは限定しなければならない、学習に用いたものではならない
                f = open('research/static/data/numerical_value/learned_material_id_bow_list.txt', 'rb')
                learned_material_id_bow_list = pickle.load(f)
                material_list = [material for material in material_list if
                                 material.id not in learned_material_id_bow_list]
                print('excludeしたmaterial_listのlen: {}'.format(len(material_list)))
                self.ml_service.predict(material_list, characterization_method, method)
            elif characterization_method == 'tf_idf':
                pass
            # ここはモデルの選択だけで済む気がするので、ifを使わず直接指定できるかもしれない
            pass
        else:
            print('error: 予想されていないフォームの値です')
            return result_dictionary

            # ここからTF-IDF用
            # dictionary = corpora.Dictionary(material_texts)
            # # textsをbowしたコーパスを作成、保存
            # corpus = list(map(dictionary.doc2bow, material_texts))
            # # tf_idf modelの生成
            # model = models.TfidfModel(corpus)
            # # corpusへのモデル適用
            # corpus_tf_idf = model[corpus]
            #
            # # id->単語へ変換
            # texts_tf_idf = []
            # for doc in corpus_tf_idf:
            #     text_tf_idf = []
            #     for word in doc:
            #         text_tf_idf.append([dictionary[word[0]], word[1]])
            #     texts_tf_idf.append(text_tf_idf)
            #
            # tf_idf_wb = self.make_number_map_of_similar_sentence_with_tf_idf(texts_tf_idf)
            # tf_idf_wb.save('tmp/xlsx/tf_idf_wb.xlsx')
            # tf_idf_on_off_wb = self.number_map_2_on_off_map(tf_idf_wb)
            # tf_idf_on_off_wb.save('tmp/xlsx/tf_idf_on_off_wb.xlsx')
            #
            # # 画面表示のための処理
            # tf_idf_ws_table = []
            # tf_idf_ws = tf_idf_wb.worksheets[0]
            # for row_index in range(tf_idf_ws.max_row):
            #     row = [cell.value for cell in tuple(tf_idf_ws.rows)[row_index]]
            #     tf_idf_ws_table.append(row)
            # ここまでTF-IDF

        # for learning_standard in learning_standard_list:

        # removed_marks_documents = [self.prepro_service.remove_marks(document) for document in documents]
        # converted_numbers_documents = [self.prepro_service.convert_numbers(document) for document in
        #                                removed_marks_documents]
        # extracted_texts = [self.prepro_service.extract_identified_words(document, '名詞') for document in
        #                    converted_numbers_documents]
        # normalized_texts = [[self.prepro_service.normalize_words(word) for word in text] for text in extracted_texts]

        #
        # # gensimに関する処理
        # # 辞書作成、保存
        # dictionary = corpora.Dictionary(preprocessed_texts)
        # # textsをbowしたコーパスを作成、保存
        # corpus = list(map(dictionary.doc2bow, preprocessed_texts))
        # # tf_idf modelの生成
        # model = models.TfidfModel(corpus)
        # # corpusへのモデル適用
        # corpus_tf_idf = model[corpus]
        #
        # # id->単語へ変換
        # texts_tf_idf = []
        # for doc in corpus_tf_idf:
        #     text_tf_idf = []
        #     for word in doc:
        #         text_tf_idf.append([dictionary[word[0]], word[1]])
        #     texts_tf_idf.append(text_tf_idf)
        #
        # tf_idf_wb = self.make_number_map_of_similar_sentence_with_tf_idf(texts_tf_idf)
        # tf_idf_wb.save('tmp/xlsx/tf_idf_wb.xlsx')
        # tf_idf_on_off_wb = self.number_map_2_on_off_map(tf_idf_wb)
        # tf_idf_on_off_wb.save('tmp/xlsx/tf_idf_on_off_wb.xlsx')
        #
        # # 画面表示のための処理
        # tf_idf_ws_table = []
        # tf_idf_ws = tf_idf_wb.worksheets[0]
        # for row_index in range(tf_idf_ws.max_row):
        #     row = [cell.value for cell in tuple(tf_idf_ws.rows)[row_index]]
        #     tf_idf_ws_table.append(row)

        # 中間生成物に関する処理
        # with open('tmp/txt/error_word.txt', encoding='utf-8') as file:
        #     error_word_list = file.readlines()

        # 処理時間の計算
        end_time = time.time()
        processing_time = end_time - start_time
        print('processing_time: {}'.format(processing_time))

        self.evalu_service.evaluate(method.id)

        return result_dictionary

    def check_embedding_threshold(self, material_list, learning_standard_list, method):
        characterization_method = method.characterization_method
        weighting = method.weighting
        material_vec_list, learning_standard_vec_list = self.char_service.material_list_and_learning_standard_list_2_each_vec_list(
            material_list,
            learning_standard_list,
            characterization_method,
            weighting)
        max_f_measure = 0
        optimum_method_id = None

        for check_similarity in range(0, 51):
            similarity_threshold = 1 - check_similarity * 0.01
            print('similarity_threshold: {}'.format(similarity_threshold))

            tmp_method = Method()
            tmp_method.material_format = method.material_format
            tmp_method.material_type = method.material_type
            tmp_method.selected_material = method.selected_material
            tmp_method.learning_standard_type = method.learning_standard_type
            tmp_method.selected_learning_standard = method.selected_learning_standard
            tmp_method.mapping_method = method.mapping_method
            tmp_method.characterization_method = characterization_method
            tmp_method.weighting = weighting
            tmp_method.similarity_threshold = similarity_threshold
            tmp_method.save()

            for material_index, material_vec in enumerate(material_vec_list):
                for learning_standard_index, learning_standard_vec in enumerate(learning_standard_vec_list):
                    similarity = 1 - spatial.distance.cosine(learning_standard_vec,
                                                             material_vec)

                    if similarity >= similarity_threshold:
                        mapping = Mapping()
                        mapping.material_id = material_list[material_index].id
                        mapping.learning_standard_id = learning_standard_list[learning_standard_index].id
                        mapping.method_id = tmp_method.id
                        mapping.save()
            evaluation = self.evalu_service.evaluate(tmp_method.id)
            if evaluation.f_measure > max_f_measure:
                max_f_measure = evaluation.f_measure
                optimized_similarity_threshold = similarity_threshold
                optimum_method_id = tmp_method.id
                print('max_f_measure: {}'.format(max_f_measure))
                print('optimized_similarity_threshold: {}'.format(optimized_similarity_threshold))
                # if similarity >= similarity_threshold:
                #     similar_word_count += 1
                # for similar_word_threshold in range(0, 51):
                #     print('similar_word_threshold: {}'.format(similar_word_threshold))
                #     tmp_method = Method()
                #     tmp_method.material_format = method.material_format
                #     tmp_method.material_type = method.material_type
                #     tmp_method.selected_material = method.selected_material
                #     tmp_method.learning_standard_type = method.learning_standard_type
                #     tmp_method.selected_learning_standard = method.selected_learning_standard
                #     tmp_method.mapping_method = method.mapping_method
                #     tmp_method.characterization_method = characterization_method
                #     tmp_method.weighting = weighting
                #     tmp_method.similarity_threshold = similarity_threshold
                #     tmp_method.similar_word_threshold = similar_word_threshold
                #     tmp_method.save()
                #     if similar_word_threshold >= similar_word_threshold:
                #         mapping = Mapping()
                #         mapping.material_id = material_list[material_index].id
                #         mapping.learning_standard_id = learning_standard_list[learning_standard_index].id
                #         mapping.method_id = tmp_method.id
                #         mapping.save()
                #     evaluation = self.evalu_service.evaluate(tmp_method.id)
                #     if evaluation.f_measure > max_f_measure:
                #         max_f_measure = evaluation.f_measure
                #         optimized_similarity_threshold = similar_word_threshold
                #         optimized_similar_word_threshold = similar_word_threshold
                #         optimum_method_id = tmp_method.id
                #         print('max_f_measure: {}'.format(max_f_measure))
                #         print('optimized_similarity_threshold: {}'.format(optimized_similarity_threshold))
                #         print('optimized_similar_word_threshold: {}'.format(optimized_similar_word_threshold))
        return optimum_method_id

    def check_bow_threshold(self, material_list, learning_standard_list, method):
        characterization_method = method.characterization_method
        weighting = method.weighting
        max_f_measure = 0
        optimum_method_id = None

        if not os.path.exists('research/static/data/dictionary/smart_se_itss_dictionary.txt'):
            smart_se_material_list = Material.objects.filter(department='smart_se').order_by('id')
            itss_list = ITSS.objects.filter(classification='category').order_by('id')
            material_texts = []
            for smart_se_material in smart_se_material_list:
                material_word_queryset = MaterialWord.objects.filter(material_id=smart_se_material.id).order_by(
                    'id')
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

        material_vec_list = []
        learning_standard_vec_list = []
        for material in material_list:
            material_word_queryset = MaterialWord.objects.filter(material_id=material.id).order_by('id')
            material_words = [material_word.word for material_word in material_word_queryset]
            material_vec = list(
                matutils.corpus2dense([dictionary.doc2bow(material_words)], num_terms=len(dictionary)).T[0])
            material_vec_list.append(material_vec)
        for learning_standard in learning_standard_list:
            learning_standard_words = self.prepro_service.sentence_2_identified_words(
                learning_standard.item, '名詞')
            learning_standard_vec = list(
                matutils.corpus2dense([dictionary.doc2bow(learning_standard_words)],
                                      num_terms=len(dictionary)).T[0])
            learning_standard_vec_list.append(learning_standard_vec)

        for check_similarity in range(0, 51):
            similarity_threshold = 0.5 - check_similarity * 0.01
            print('similarity_threshold: {}'.format(similarity_threshold))

            tmp_method = Method()
            tmp_method.material_format = method.material_format
            tmp_method.material_type = method.material_type
            tmp_method.selected_material = method.selected_material
            tmp_method.learning_standard_type = method.learning_standard_type
            tmp_method.selected_learning_standard = method.selected_learning_standard
            tmp_method.mapping_method = method.mapping_method
            tmp_method.characterization_method = characterization_method
            tmp_method.weighting = weighting
            tmp_method.similarity_threshold = similarity_threshold
            tmp_method.save()

            for material_index, material_vec in enumerate(material_vec_list):
                for learning_standard_index, learning_standard_vec in enumerate(learning_standard_vec_list):
                    similarity = 1 - spatial.distance.cosine(learning_standard_vec,
                                                             material_vec)

                    if similarity >= similarity_threshold:
                        mapping = Mapping()
                        mapping.material_id = material_list[material_index].id
                        mapping.learning_standard_id = learning_standard_list[learning_standard_index].id
                        mapping.method_id = tmp_method.id
                        mapping.save()

            evaluation = self.evalu_service.evaluate(tmp_method.id)
            if evaluation.f_measure > max_f_measure:
                max_f_measure = evaluation.f_measure
                optimized_similarity_threshold = similarity_threshold
                optimum_method_id = tmp_method.id
                print('max_f_measure: {}'.format(max_f_measure))
                print('optimized_similarity_threshold: {}'.format(optimized_similarity_threshold))
        return optimum_method_id


# def make_number_map_of_similar_sentence_with_tf_idf(self, texts_with_tfidf):
#     """
#     １つのパワーポイントにおいて複数の閾値による類似単語の数をマップする(単語によるマッピング)
#     今は大分類のみ、切り替えは簡単、処理時間が長い
#     とりあえずはdocumentsを引数にしておこう
#     色々な形式を引数としたメソッドも作ろう
#
#     Args:
#         texts_with_tfidf: マッピングするdocuments(1次元のlist)
#
#     Returns:
#         複数の閾値によりマッピングされたワークブック
#     """
#
#     words_with_tfidf = [flatter for inner in texts_with_tfidf for flatter in inner]
#     skill_wb = self.prepro_service.get_skill_wb()
#
#     # 全てのシートで行うか、時間短縮のために一つのシートで行うか
#     # # シートで回す、実行時間が長い
#     # sheet_names = skill_wb.sheetnames
#     # for sheet_name in sheet_names:
#     #     ws = skill_wb[sheet_name]
#     #     ws.title = "結果(%s)" % sheet_name
#
#     # 今は大分類だけのシートで回す、時間短縮のために
#     for i in range(1, 2):
#         ws = skill_wb['大分類(13)']
#         ws.title = "結果(大分類(13))"
#
#         # スキルで回す
#         for row_num in range(1, ws.max_row + 1):
#             print("row_num: {0} / {1}".format(row_num, ws.max_row))
#             similar_count1 = 0
#             similar_count2 = 0
#             similar_count3 = 0
#             similar_count4 = 0
#             similar_count5 = 0
#             similar_count6 = 0
#             skill_document = ws.cell(row=row_num, column=1).value
#             skill_text = self.prepro_service.preprocess_document(skill_document)
#
#             # 1つのスキルの単語で回す
#             for skill_word in skill_text:
#                 skill_vec = self.char_service.word_2_vec(skill_word)
#                 if numerical_value.allclose(skill_vec, numerical_value.zeros(300, dtype="float32")):
#                     continue
#                 # 1つのスライドの全ての単語で回す
#                 for word_with_tfidf in words_with_tfidf:
#                     prs_vec = self.char_service.word_2_vec(word_with_tfidf[0])
#                     if numerical_value.allclose(prs_vec, numerical_value.zeros(300, dtype="float32")):
#                         continue
#                     similarity = 1 - spatial.distance.cosine(skill_vec, prs_vec)
#
#                     if 0.95 <= similarity:
#                         similar_count6 += word_with_tfidf[1] * similarity
#                     if 0.90 <= similarity:
#                         similar_count5 += word_with_tfidf[1] * similarity
#                     if 0.85 <= similarity:
#                         similar_count4 += word_with_tfidf[1] * similarity
#                     if 0.80 <= similarity:
#                         similar_count3 += word_with_tfidf[1] * similarity
#                     if 0.75 <= similarity:
#                         similar_count2 += word_with_tfidf[1] * similarity
#                     if 0.70 <= similarity:
#                         similar_count1 += word_with_tfidf[1] * similarity
#
#             ws.cell(row=row_num, column=2).value = similar_count1
#             ws.cell(row=row_num + 1, column=2).value = 0.70
#             ws.cell(row=row_num, column=3).value = similar_count2
#             ws.cell(row=row_num + 1, column=3).value = 0.75
#             ws.cell(row=row_num, column=4).value = similar_count3
#             ws.cell(row=row_num + 1, column=4).value = 0.80
#             ws.cell(row=row_num, column=5).value = similar_count4
#             ws.cell(row=row_num + 1, column=5).value = 0.85
#             ws.cell(row=row_num, column=6).value = similar_count5
#             ws.cell(row=row_num + 1, column=6).value = 0.90
#             ws.cell(row=row_num, column=7).value = similar_count6
#             ws.cell(row=row_num + 1, column=7).value = 0.95
#
#     skill_wb.close()
#
#     # error_wordの重複削除
#     with open('tmp/txt/error_word(all).txt', encoding='utf-8') as file:
#         error_word_list = file.readlines()
#     error_word_set = set(error_word_list)
#     with open('tmp/txt/error_word.txt', mode='w', encoding='utf-8') as file:
#         for li in list(error_word_set):
#             file.write(li)
#
#     return skill_wb
#
#
# def mapping_by_learned_model_with_tf_idf_(self, texts_with_tfidf):
#     """
#     今はtf-idfを利用していない
#
#     Args:
#         texts_with_tfidf: マッピングするdocuments(1次元のlist)
#
#     Returns:
#         複数の閾値によりマッピングされたワークブック
#     """
#
#     words_with_tfidf = [flatter for inner in texts_with_tfidf for flatter in inner]
#     skill_wb = self.prepro_service.get_skill_wb()
#
#     # 全てのシートで行うか、時間短縮のために一つのシートで行うか
#     # # シートで回す、実行時間が長い
#     # sheet_names = skill_wb.sheetnames
#     # for sheet_name in sheet_names:
#     #     ws = skill_wb[sheet_name]
#     #     ws.title = "結果(%s)" % sheet_name
#
#     similar_score_list = []
#
#     # 今は大分類だけのシートで回す、時間短縮のために
#     for i in range(1, 2):
#         ws = skill_wb['大分類(13)']
#         ws.title = "結果(大分類(13))"
#
#         # スキルで回す
#         for row_num in range(1, ws.max_row + 1):
#             print("row_num: {0} / {1}".format(row_num, ws.max_row))
#             similar_score = 0
#             skill_document = ws.cell(row=row_num, column=1).value
#             skill_text = self.prepro_service.preprocess_document(skill_document)
#
#             # 1つのスキルの単語で回す
#             for skill_word in skill_text:
#                 skill_vec = self.char_service.word_2_vec(skill_word)
#                 if numerical_value.allclose(skill_vec, numerical_value.zeros(300, dtype="float32")):
#                     continue
#                 # 1つのスライドの全ての単語で回す
#                 for word_with_tfidf in words_with_tfidf:
#                     prs_vec = self.char_service.word_2_vec(word_with_tfidf[0])
#                     if numerical_value.allclose(prs_vec, numerical_value.zeros(300, dtype="float32")):
#                         continue
#                     similarity = 1 - spatial.distance.cosine(skill_vec, prs_vec)
#
#                     if 0.70 <= similarity:
#                         # similar_score += word_with_tfidf[1] * similarity
#                         similar_score += 1
#
#             ws.cell(row=row_num, column=2).value = similar_score
#             # ws.cell(row=row_num + 1, column=2).value = 0.70
#             similar_score_list.append(similar_score)
#     skill_wb.close()
#
#     # error_wordの重複削除
#     with open('tmp/txt/error_word(all).txt', encoding='utf-8') as file:
#         error_word_list = file.readlines()
#     error_word_set = set(error_word_list)
#     with open('tmp/txt/error_word.txt', mode='w', encoding='utf-8') as file:
#         for li in list(error_word_set):
#             file.write(li)
#
#     on_off_list = [1 if similar_score >= 15 else 0 for similar_score in similar_score_list]
#
#     return on_off_list
#
#
# def number_map_2_on_off_map(self, wb):
#     """
#     類似文章数によるマップから複数の閾値で'○'をマップする
#
#     Args:
#         wb: 類似文章数がマップされたワークブック
#
#     Returns:
#         '○'がマップされたワークブック
#     """
#     sheet_names = wb.sheetnames
#     index = 0
#     for sheet_name in sheet_names:
#         mapped_ws = wb[sheet_name]
#
#         ws1 = wb.copy_worksheet(mapped_ws)
#         ws2 = wb.copy_worksheet(mapped_ws)
#         ws3 = wb.copy_worksheet(mapped_ws)
#         ws4 = wb.copy_worksheet(mapped_ws)
#         ws5 = wb.copy_worksheet(mapped_ws)
#         ws6 = wb.copy_worksheet(mapped_ws)
#         ws7 = wb.copy_worksheet(mapped_ws)
#         ws8 = wb.copy_worksheet(mapped_ws)
#         ws9 = wb.copy_worksheet(mapped_ws)
#         ws10 = wb.copy_worksheet(mapped_ws)
#         ws11 = wb.copy_worksheet(mapped_ws)
#         ws1.title = "1以上(%s)" % sheet_name
#         ws2.title = "5以上(%s)" % sheet_name
#         ws3.title = "10以上(%s)" % sheet_name
#         ws4.title = "15以上(%s)" % sheet_name
#         ws5.title = "20以上(%s)" % sheet_name
#         ws6.title = "25以上(%s)" % sheet_name
#         ws7.title = "30以上(%s)" % sheet_name
#         ws8.title = "35以上(%s)" % sheet_name
#         ws9.title = "40以上(%s)" % sheet_name
#         ws10.title = "45以上(%s)" % sheet_name
#         ws11.title = "50以上(%s)" % sheet_name
#         # スライドで回す
#         for prs_index in range(0, 6):
#             progress_index = prs_index + 1
#             # スキルで回す
#             for row_num in range(1, mapped_ws.max_row + 1):
#                 if not mapped_ws.cell(row=row_num, column=prs_index + 2).value:
#                     continue
#
#                 if 1 <= mapped_ws.cell(row=row_num, column=prs_index + 2).value:
#                     ws1.cell(row=row_num, column=prs_index + 2).value = "○"
#                 else:
#                     ws1.cell(row=row_num, column=prs_index + 2).value = ""
#
#                 if 5 <= mapped_ws.cell(row=row_num, column=prs_index + 2).value:
#                     ws2.cell(row=row_num, column=prs_index + 2).value = "○"
#                 else:
#                     ws2.cell(row=row_num, column=prs_index + 2).value = ""
#
#                 if 10 <= mapped_ws.cell(row=row_num, column=prs_index + 2).value:
#                     ws3.cell(row=row_num, column=prs_index + 2).value = "○"
#                 else:
#                     ws3.cell(row=row_num, column=prs_index + 2).value = ""
#
#                 if 15 <= mapped_ws.cell(row=row_num, column=prs_index + 2).value:
#                     ws4.cell(row=row_num, column=prs_index + 2).value = "○"
#                 else:
#                     ws4.cell(row=row_num, column=prs_index + 2).value = ""
#
#                 if 20 <= mapped_ws.cell(row=row_num, column=prs_index + 2).value:
#                     ws5.cell(row=row_num, column=prs_index + 2).value = "○"
#                 else:
#                     ws5.cell(row=row_num, column=prs_index + 2).value = ""
#                 if 25 <= mapped_ws.cell(row=row_num, column=prs_index + 2).value:
#                     ws6.cell(row=row_num, column=prs_index + 2).value = "○"
#                 else:
#                     ws6.cell(row=row_num, column=prs_index + 2).value = ""
#                 if 30 <= mapped_ws.cell(row=row_num, column=prs_index + 2).value:
#                     ws7.cell(row=row_num, column=prs_index + 2).value = "○"
#                 else:
#                     ws7.cell(row=row_num, column=prs_index + 2).value = ""
#                 if 35 <= mapped_ws.cell(row=row_num, column=prs_index + 2).value:
#                     ws8.cell(row=row_num, column=prs_index + 2).value = "○"
#                 else:
#                     ws8.cell(row=row_num, column=prs_index + 2).value = ""
#                 if 40 <= mapped_ws.cell(row=row_num, column=prs_index + 2).value:
#                     ws9.cell(row=row_num, column=prs_index + 2).value = "○"
#                 else:
#                     ws9.cell(row=row_num, column=prs_index + 2).value = ""
#                 if 45 <= mapped_ws.cell(row=row_num, column=prs_index + 2).value:
#                     ws10.cell(row=row_num, column=prs_index + 2).value = "○"
#                 else:
#                     ws10.cell(row=row_num, column=prs_index + 2).value = ""
#                 if 50 <= mapped_ws.cell(row=row_num, column=prs_index + 2).value:
#                     ws11.cell(row=row_num, column=prs_index + 2).value = "○"
#                 else:
#                     ws11.cell(row=row_num, column=prs_index + 2).value = ""
#
#         self.add_evaluation_on_map(ws1, index)
#         self.add_evaluation_on_map(ws2, index)
#         self.add_evaluation_on_map(ws3, index)
#         self.add_evaluation_on_map(ws4, index)
#         self.add_evaluation_on_map(ws5, index)
#         self.add_evaluation_on_map(ws6, index)
#         self.add_evaluation_on_map(ws7, index)
#         self.add_evaluation_on_map(ws8, index)
#         self.add_evaluation_on_map(ws9, index)
#         self.add_evaluation_on_map(ws10, index)
#         self.add_evaluation_on_map(ws11, index)
#         index += 1
#
#     wb.close()
#     return wb


def add_evaluation_on_map(self, ws, index):
    """
    ワークシートにマッピングの評価を記述

    Args:
        ws: 評価したいワークシート
        index (int): 使用する正解ワークシートのindex
    """
    sheet_name = "name"
    if index == 0:
        sheet_name = "大分類(13)"
    elif index == 1:
        sheet_name = "中分類(31)"
    elif index == 2:
        sheet_name = "小分類(83)"
    elif index == 3:
        sheet_name = "評価項目抜粋(83)"
    elif index == 4:
        sheet_name = "評価項目(293)"
    correct_wb = self.prepro_service.get_correct_wb()
    correct_ws = correct_wb[sheet_name]

    # 類似文章の閾値で回す
    for column_index in range(0, 6):
        TP = FP = FN = TN = 0

        # スキルで回す
        for row_num in range(1, ws.max_row + 1):
            if ws.cell(row=row_num, column=column_index + 2).value == "○":
                if ws.cell(row=row_num, column=column_index + 2).value == correct_ws.cell(row=row_num,
                                                                                          column=3).value:
                    TP += 1
                else:
                    FP += 1
            elif correct_ws.cell(row=row_num, column=3).value == "○":
                FN += 1
            else:
                TN += 1

        # 一つのパワーポイントで評価
        if TP + FP != 0:
            precision = TP / (TP + FP)
        else:
            precision = 0
        if TP + FN != 0:
            recall = TP / (TP + FN)
        else:
            recall = 0
        if recall + precision != 0:
            f_measure = 2 * recall * precision / (recall + precision)
        else:
            f_measure = 0
        ws.cell(row=1 + column_index * 2, column=9).value = "TP"
        ws.cell(row=1 + column_index * 2, column=10).value = "FP"
        ws.cell(row=1 + column_index * 2, column=11).value = "FN"
        ws.cell(row=1 + column_index * 2, column=12).value = "TN"
        ws.cell(row=1 + column_index * 2, column=13).value = "precision"
        ws.cell(row=1 + column_index * 2, column=14).value = "recall"
        ws.cell(row=1 + column_index * 2, column=15).value = "f_measure"

        ws.cell(row=2 + column_index * 2, column=9).value = TP
        ws.cell(row=2 + column_index * 2, column=10).value = FP
        ws.cell(row=2 + column_index * 2, column=11).value = FN
        ws.cell(row=2 + column_index * 2, column=12).value = TN
        ws.cell(row=2 + column_index * 2, column=13).value = precision
        ws.cell(row=2 + column_index * 2, column=14).value = recall
        ws.cell(row=2 + column_index * 2, column=15).value = f_measure
