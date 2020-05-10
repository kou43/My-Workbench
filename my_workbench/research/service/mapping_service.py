import time

import numpy as np
from scipy import spatial

from .characterization_service import CharacterizationService
from .preprocessing_service import PreprocessingService
from ..models import Mapping, MaterialWord


class MappingService:
    """
    マッピングに関する操作を行う
    """

    def __init__(self):
        self.prepro_service = PreprocessingService()
        self.char_service = CharacterizationService()

    def map(self, material_list, learning_standard_list, characterization_method, mapping_method,
            weighting=None):
        """
        指定の教材と学習基準に対し、指定の特徴化手法とマッピング手法を適用する(重み付けの指定も可)

        Args:
            material_list (list[Material]): 講義モデルのリスト
            learning_standard_list (list[LearningStandard]): 学習基準モデルのリスト
            characterization_method (str): 特徴化手法の指定
            mapping_method (str): マッピング手法の指定
            weighting (str): 重み付けの指定

        Returns:
            Mappingのsummaryを返す(appendしやすい形式で)、できるかな、現在(2020/05/03)はdictionaryで返す
        """

        # マッピングの処理時間計測用
        start_time = time.time()

        # 最終的に返すdictionary
        result_dictionary = {}

        # mapping_methodの数だけifを作る
        # １つ目、学習済みモデルで特徴化し、コサイン距離を図る(全ての単語同士で比べている)
        if mapping_method == 'cosine_word' and characterization_method == 'embedding_learned':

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
                    learning_standard_words = self.prepro_service.sentence_2_identified_words(learning_standard.item,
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
                            if 0.75 <= similarity:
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

        # 2つ目、教材と学習基準それぞれを１つのベクトルにする。今は分散表現の平均のみ実装。拡張する必要あり。
        elif mapping_method == 'cosine_average' and characterization_method == 'embedding_learned':
            for material_index, material in enumerate(material_list):
                result = []
                print('{0} {1}/{2}'.format(material.subtitle, material_index + 1, len(material_list)))
                material_word_queryset = MaterialWord.objects.filter(material_id=material.id).order_by('id')
                material_words = [material_word.word for material_word in material_word_queryset]
                if weighting == 'bold':
                    material_bold_words = [material_word.word for material_word in material_word_queryset if
                                           material_word.word_style == 'bold']
                    material_words += material_bold_words
                material_vec = self.char_service.word_list_2_vec(material_words)
                for learning_standard_index, learning_standard in enumerate(learning_standard_list):
                    print("index: {0} / {1}".format(learning_standard_index + 1, len(learning_standard_list)))
                    learning_standard_words = self.prepro_service.sentence_2_identified_words(learning_standard.item,
                                                                                              '名詞')
                    print('learning_standard_words: {}'.format(learning_standard_words))
                    learning_standard_vec = self.char_service.word_list_2_vec(learning_standard_words)
                    similarity = 1 - spatial.distance.cosine(learning_standard_vec,
                                                             material_vec)
                    print('similarity: {}'.format(similarity))
                    if similarity >= 0.75:
                        correspondence_flag = 1
                        mapping = Mapping()
                        mapping.material_id = material.id
                        mapping.learning_standard_id = learning_standard.id
                        mapping.save()
                    else:
                        correspondence_flag = 0
                    result.append(correspondence_flag)
                result_dictionary[material.subtitle] = result

        elif mapping_method == 'random_forest':
            pass
        elif mapping_method == 'cnn':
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

        # 地味に評価してる
        # e = evaluation_view.EvaluationView()
        # evaluation_dictionary = e.evaluate(wb)

        # 処理時間の計算
        end_time = time.time()
        processing_time = end_time - start_time
        print('processing_time: {}'.format(processing_time))

        return result_dictionary


# def make_number_map_of_similar_sentence(self, texts):
#     """
#     １つのパワーポイントにおいて複数の閾値による類似単語の数をマップする(単語によるマッピング)
#     今は大分類のみ、切り替えは簡単、処理時間が長い
#     色々な形式を引数としたメソッドも作ろう
#
#     Args:
#         texts: マッピングするtexts(2次元のlist)
#
#     Returns:
#         複数の閾値によりマッピングされたワークブック
#     """
#
#     # スライドをsentence_listにする
#     words = [flatter for inner in texts for flatter in inner]  # 1次元リスト、とりあえずwordsはdocumentsを全て単語にしたものとする
#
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
#             skill_sentence = ws.cell(row=row_num, column=1).value
#             skill_word_list = self.prepro_service.document_2_text(skill_sentence)
#
#             # 1つのスキルの単語で回す
#             for skill_word in skill_word_list:
#                 skill_vec = self.char_service.word_2_vec(skill_word)
#                 if np.allclose(skill_vec, np.zeros(300, dtype="float32")):
#                     continue
#                 # 1つのスライドの全ての単語で回す
#                 for word in words:
#                     prs_vec = self.char_service.word_2_vec(word)
#                     if np.allclose(prs_vec, np.zeros(300, dtype="float32")):
#                         continue
#                     similarity = 1 - spatial.distance.cosine(skill_vec, prs_vec)
#
#                     # 今まで全部elifだった・・・
#                     # if 0.95 <= similarity:
#                     #     similar_count6 += 1
#                     # elif 0.90 <= similarity:
#                     #     similar_count5 += 1
#                     # elif 0.85 <= similarity:
#                     #     similar_count4 += 1
#                     # elif 0.80 <= similarity:
#                     #     similar_count3 += 1
#                     # elif 0.75 <= similarity:
#                     #     similar_count2 += 1
#                     # elif 0.70 <= similarity:
#                     #     similar_count1 += 1
#
#                     if 0.95 <= similarity:
#                         similar_count6 += 1
#                     if 0.90 <= similarity:
#                         similar_count5 += 1
#                     if 0.85 <= similarity:
#                         similar_count4 += 1
#                     if 0.80 <= similarity:
#                         similar_count3 += 1
#                     if 0.75 <= similarity:
#                         similar_count2 += 1
#                     if 0.70 <= similarity:
#                         similar_count1 += 1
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
#     return skill_wb


def make_number_map_of_similar_sentence_with_tf_idf(self, texts_with_tfidf):
    """
    １つのパワーポイントにおいて複数の閾値による類似単語の数をマップする(単語によるマッピング)
    今は大分類のみ、切り替えは簡単、処理時間が長い
    とりあえずはdocumentsを引数にしておこう
    色々な形式を引数としたメソッドも作ろう

    Args:
        texts_with_tfidf: マッピングするdocuments(1次元のlist)

    Returns:
        複数の閾値によりマッピングされたワークブック
    """

    words_with_tfidf = [flatter for inner in texts_with_tfidf for flatter in inner]
    skill_wb = self.prepro_service.get_skill_wb()

    # 全てのシートで行うか、時間短縮のために一つのシートで行うか
    # # シートで回す、実行時間が長い
    # sheet_names = skill_wb.sheetnames
    # for sheet_name in sheet_names:
    #     ws = skill_wb[sheet_name]
    #     ws.title = "結果(%s)" % sheet_name

    # 今は大分類だけのシートで回す、時間短縮のために
    for i in range(1, 2):
        ws = skill_wb['大分類(13)']
        ws.title = "結果(大分類(13))"

        # スキルで回す
        for row_num in range(1, ws.max_row + 1):
            print("row_num: {0} / {1}".format(row_num, ws.max_row))
            similar_count1 = 0
            similar_count2 = 0
            similar_count3 = 0
            similar_count4 = 0
            similar_count5 = 0
            similar_count6 = 0
            skill_document = ws.cell(row=row_num, column=1).value
            skill_text = self.prepro_service.preprocess_document(skill_document)

            # 1つのスキルの単語で回す
            for skill_word in skill_text:
                skill_vec = self.char_service.word_2_vec(skill_word)
                if np.allclose(skill_vec, np.zeros(300, dtype="float32")):
                    continue
                # 1つのスライドの全ての単語で回す
                for word_with_tfidf in words_with_tfidf:
                    prs_vec = self.char_service.word_2_vec(word_with_tfidf[0])
                    if np.allclose(prs_vec, np.zeros(300, dtype="float32")):
                        continue
                    similarity = 1 - spatial.distance.cosine(skill_vec, prs_vec)

                    if 0.95 <= similarity:
                        similar_count6 += word_with_tfidf[1] * similarity
                    if 0.90 <= similarity:
                        similar_count5 += word_with_tfidf[1] * similarity
                    if 0.85 <= similarity:
                        similar_count4 += word_with_tfidf[1] * similarity
                    if 0.80 <= similarity:
                        similar_count3 += word_with_tfidf[1] * similarity
                    if 0.75 <= similarity:
                        similar_count2 += word_with_tfidf[1] * similarity
                    if 0.70 <= similarity:
                        similar_count1 += word_with_tfidf[1] * similarity

            ws.cell(row=row_num, column=2).value = similar_count1
            ws.cell(row=row_num + 1, column=2).value = 0.70
            ws.cell(row=row_num, column=3).value = similar_count2
            ws.cell(row=row_num + 1, column=3).value = 0.75
            ws.cell(row=row_num, column=4).value = similar_count3
            ws.cell(row=row_num + 1, column=4).value = 0.80
            ws.cell(row=row_num, column=5).value = similar_count4
            ws.cell(row=row_num + 1, column=5).value = 0.85
            ws.cell(row=row_num, column=6).value = similar_count5
            ws.cell(row=row_num + 1, column=6).value = 0.90
            ws.cell(row=row_num, column=7).value = similar_count6
            ws.cell(row=row_num + 1, column=7).value = 0.95

    skill_wb.close()

    # error_wordの重複削除
    with open('tmp/txt/error_word(all).txt', encoding='utf-8') as file:
        error_word_list = file.readlines()
    error_word_set = set(error_word_list)
    with open('tmp/txt/error_word.txt', mode='w', encoding='utf-8') as file:
        for li in list(error_word_set):
            file.write(li)

    return skill_wb


def mapping_by_learned_model_with_tf_idf_(self, texts_with_tfidf):
    """
    今はtf-idfを利用していない

    Args:
        texts_with_tfidf: マッピングするdocuments(1次元のlist)

    Returns:
        複数の閾値によりマッピングされたワークブック
    """

    words_with_tfidf = [flatter for inner in texts_with_tfidf for flatter in inner]
    skill_wb = self.prepro_service.get_skill_wb()

    # 全てのシートで行うか、時間短縮のために一つのシートで行うか
    # # シートで回す、実行時間が長い
    # sheet_names = skill_wb.sheetnames
    # for sheet_name in sheet_names:
    #     ws = skill_wb[sheet_name]
    #     ws.title = "結果(%s)" % sheet_name

    similar_score_list = []

    # 今は大分類だけのシートで回す、時間短縮のために
    for i in range(1, 2):
        ws = skill_wb['大分類(13)']
        ws.title = "結果(大分類(13))"

        # スキルで回す
        for row_num in range(1, ws.max_row + 1):
            print("row_num: {0} / {1}".format(row_num, ws.max_row))
            similar_score = 0
            skill_document = ws.cell(row=row_num, column=1).value
            skill_text = self.prepro_service.preprocess_document(skill_document)

            # 1つのスキルの単語で回す
            for skill_word in skill_text:
                skill_vec = self.char_service.word_2_vec(skill_word)
                if np.allclose(skill_vec, np.zeros(300, dtype="float32")):
                    continue
                # 1つのスライドの全ての単語で回す
                for word_with_tfidf in words_with_tfidf:
                    prs_vec = self.char_service.word_2_vec(word_with_tfidf[0])
                    if np.allclose(prs_vec, np.zeros(300, dtype="float32")):
                        continue
                    similarity = 1 - spatial.distance.cosine(skill_vec, prs_vec)

                    if 0.70 <= similarity:
                        # similar_score += word_with_tfidf[1] * similarity
                        similar_score += 1

            ws.cell(row=row_num, column=2).value = similar_score
            # ws.cell(row=row_num + 1, column=2).value = 0.70
            similar_score_list.append(similar_score)
    skill_wb.close()

    # error_wordの重複削除
    with open('tmp/txt/error_word(all).txt', encoding='utf-8') as file:
        error_word_list = file.readlines()
    error_word_set = set(error_word_list)
    with open('tmp/txt/error_word.txt', mode='w', encoding='utf-8') as file:
        for li in list(error_word_set):
            file.write(li)

    on_off_list = [1 if similar_score >= 15 else 0 for similar_score in similar_score_list]

    return on_off_list


def number_map_2_on_off_map(self, wb):
    """
    類似文章数によるマップから複数の閾値で'○'をマップする

    Args:
        wb: 類似文章数がマップされたワークブック

    Returns:
        '○'がマップされたワークブック
    """
    sheet_names = wb.sheetnames
    index = 0
    for sheet_name in sheet_names:
        mapped_ws = wb[sheet_name]

        ws1 = wb.copy_worksheet(mapped_ws)
        ws2 = wb.copy_worksheet(mapped_ws)
        ws3 = wb.copy_worksheet(mapped_ws)
        ws4 = wb.copy_worksheet(mapped_ws)
        ws5 = wb.copy_worksheet(mapped_ws)
        ws6 = wb.copy_worksheet(mapped_ws)
        ws7 = wb.copy_worksheet(mapped_ws)
        ws8 = wb.copy_worksheet(mapped_ws)
        ws9 = wb.copy_worksheet(mapped_ws)
        ws10 = wb.copy_worksheet(mapped_ws)
        ws11 = wb.copy_worksheet(mapped_ws)
        ws1.title = "1以上(%s)" % sheet_name
        ws2.title = "5以上(%s)" % sheet_name
        ws3.title = "10以上(%s)" % sheet_name
        ws4.title = "15以上(%s)" % sheet_name
        ws5.title = "20以上(%s)" % sheet_name
        ws6.title = "25以上(%s)" % sheet_name
        ws7.title = "30以上(%s)" % sheet_name
        ws8.title = "35以上(%s)" % sheet_name
        ws9.title = "40以上(%s)" % sheet_name
        ws10.title = "45以上(%s)" % sheet_name
        ws11.title = "50以上(%s)" % sheet_name
        # スライドで回す
        for prs_index in range(0, 6):
            progress_index = prs_index + 1
            # スキルで回す
            for row_num in range(1, mapped_ws.max_row + 1):
                if not mapped_ws.cell(row=row_num, column=prs_index + 2).value:
                    continue

                if 1 <= mapped_ws.cell(row=row_num, column=prs_index + 2).value:
                    ws1.cell(row=row_num, column=prs_index + 2).value = "○"
                else:
                    ws1.cell(row=row_num, column=prs_index + 2).value = ""

                if 5 <= mapped_ws.cell(row=row_num, column=prs_index + 2).value:
                    ws2.cell(row=row_num, column=prs_index + 2).value = "○"
                else:
                    ws2.cell(row=row_num, column=prs_index + 2).value = ""

                if 10 <= mapped_ws.cell(row=row_num, column=prs_index + 2).value:
                    ws3.cell(row=row_num, column=prs_index + 2).value = "○"
                else:
                    ws3.cell(row=row_num, column=prs_index + 2).value = ""

                if 15 <= mapped_ws.cell(row=row_num, column=prs_index + 2).value:
                    ws4.cell(row=row_num, column=prs_index + 2).value = "○"
                else:
                    ws4.cell(row=row_num, column=prs_index + 2).value = ""

                if 20 <= mapped_ws.cell(row=row_num, column=prs_index + 2).value:
                    ws5.cell(row=row_num, column=prs_index + 2).value = "○"
                else:
                    ws5.cell(row=row_num, column=prs_index + 2).value = ""
                if 25 <= mapped_ws.cell(row=row_num, column=prs_index + 2).value:
                    ws6.cell(row=row_num, column=prs_index + 2).value = "○"
                else:
                    ws6.cell(row=row_num, column=prs_index + 2).value = ""
                if 30 <= mapped_ws.cell(row=row_num, column=prs_index + 2).value:
                    ws7.cell(row=row_num, column=prs_index + 2).value = "○"
                else:
                    ws7.cell(row=row_num, column=prs_index + 2).value = ""
                if 35 <= mapped_ws.cell(row=row_num, column=prs_index + 2).value:
                    ws8.cell(row=row_num, column=prs_index + 2).value = "○"
                else:
                    ws8.cell(row=row_num, column=prs_index + 2).value = ""
                if 40 <= mapped_ws.cell(row=row_num, column=prs_index + 2).value:
                    ws9.cell(row=row_num, column=prs_index + 2).value = "○"
                else:
                    ws9.cell(row=row_num, column=prs_index + 2).value = ""
                if 45 <= mapped_ws.cell(row=row_num, column=prs_index + 2).value:
                    ws10.cell(row=row_num, column=prs_index + 2).value = "○"
                else:
                    ws10.cell(row=row_num, column=prs_index + 2).value = ""
                if 50 <= mapped_ws.cell(row=row_num, column=prs_index + 2).value:
                    ws11.cell(row=row_num, column=prs_index + 2).value = "○"
                else:
                    ws11.cell(row=row_num, column=prs_index + 2).value = ""

        self.add_evaluation_on_map(ws1, index)
        self.add_evaluation_on_map(ws2, index)
        self.add_evaluation_on_map(ws3, index)
        self.add_evaluation_on_map(ws4, index)
        self.add_evaluation_on_map(ws5, index)
        self.add_evaluation_on_map(ws6, index)
        self.add_evaluation_on_map(ws7, index)
        self.add_evaluation_on_map(ws8, index)
        self.add_evaluation_on_map(ws9, index)
        self.add_evaluation_on_map(ws10, index)
        self.add_evaluation_on_map(ws11, index)
        index += 1

    wb.close()
    return wb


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
