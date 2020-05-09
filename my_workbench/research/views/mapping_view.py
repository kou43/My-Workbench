from django.shortcuts import render
from django.views import View
from openpyxl import load_workbook

from research.service import characterization_service
from research.service import preprocessing_service, mapping_service
from ..forms import MappingForm
from ..models import Material, ITSS, MaterialWord


class MappingView(View):
    prepro_service = preprocessing_service.PreprocessingService()
    char_service = characterization_service.CharacterizationService()
    map_service = mapping_service.MappingService()

    @staticmethod
    def get(request):
        mapping_form = MappingForm(request.GET or None)
        d = {
            'form': mapping_form,
        }
        return render(request, 'research/mapping.html', d)

    def post(self, request):
        mapping_form = MappingForm(request.POST, request.FILES or None)
        if mapping_form.is_valid():
            material_format = mapping_form.cleaned_data['material_format']
            material_type = mapping_form.cleaned_data['material_type']
            selected_material = mapping_form.cleaned_data['selected_material']
            learning_standard_type = mapping_form.cleaned_data['learning_standard_type']
            selected_learning_standard = mapping_form.cleaned_data['selected_learning_standard']
            characterization_method = mapping_form.cleaned_data['characterization_method']
            mapping_method = mapping_form.cleaned_data['mapping_method']
            weighting = mapping_form.cleaned_data['weighting']

            # 教材の呼び出し
            material_list = []
            if material_type == 'select':
                material_name = str(selected_material)
                material_path = ''
                if material_name[-5:] == '.pptx':
                    destination = open('tmp/material/selected_material.pptx', 'wb')
                    material_path = 'tmp/material/selected_material.pptx'
                    for chunk in selected_material.chunks():
                        destination.write(chunk)
                if material_name[-4:] == '.pdf':
                    destination = open('tmp/material/selected_material.pdf', 'wb')
                    material_path = 'tmp/material/selected_material.pdf'
                    for chunk in selected_material.chunks():
                        destination.write(chunk)
                documents = self.prepro_service.load_material(material_path)
                preprocessed_texts = self.prepro_service.preprocess(documents)
                words = [word for text in preprocessed_texts for word in text]
                material = Material()
                material.department = 'select'
                material.type = material_type
                material.subtitle = material_name
                material.save()
                material_list.append(material)
                for word in words:
                    material_word = MaterialWord()
                    material_word.material_id = material.id
                    material_word.word = word
                    material_word.save()
            elif material_type == 'smart_se':
                material_list = Material.objects.filter(department='Smart SE').order_by('id')
            elif material_type == 'hitachi':
                pass

            # 学習基準の呼び出し
            learning_standard_list = []
            # 現在は縦に一行のエクセルファイルのactiveなwsしか対応していない
            if learning_standard_type == 'select':
                destination = open('tmp/learning_standard/selected_learning_standard.xlsx', 'wb')
                for chunk in selected_learning_standard.chunks():
                    destination.write(chunk)
                learning_standard_path = 'tmp/learning_standard/selected_learning_standard.xlsx'
                learning_standard_wb = load_workbook(learning_standard_path)
                active_ws = learning_standard_wb.active
                # スキルで回す
                for row_num in range(1, active_ws.max_row + 1):
                    learning_standard_list.append(active_ws.cell(row=row_num, column=1).value)
            elif learning_standard_type == 'itss':
                learning_standard_list = ITSS.objects.filter(classification='大分類').order_by('id')
            elif learning_standard_type == 'icd':
                pass

            # マッピングの実行
            print('start mapping')
            result_dictionary = self.map_service.map(material_list, learning_standard_list,
                                                     characterization_method,
                                                     mapping_method)
            print('mapping done')
            print('result_dictionary: ', result_dictionary)

            # power pointが来た時の処理
            # if selected_material:
            #     destination = open('tmp/pptx/tmp.pptx', 'wb')
            #     for chunk in selected_material.chunks():
            #         destination.write(chunk)
            #     prs = Presentation('tmp/pptx/tmp.pptx')

            # documents = self.mate_service.prs_2_documents(prs)
            # removed_marks_documents = [self.prepro_service.remove_marks(document) for document in documents]
            # converted_numbers_documents = [self.prepro_service.convert_numbers(document) for document in
            #                                removed_marks_documents]
            # extracted_texts = [self.prepro_service.extract_identified_words(document, '名詞') for document in
            #                    converted_numbers_documents]
            # normalized_texts = [[self.prepro_service.normalize_words(word) for word in text] for text in extracted_texts]

            # wb = self.make_number_map_of_similar_sentence(normalized_texts)
            # wb.save('tmp/xlsx/wb.xlsx')
            # on_off_wb = self.number_map_2_on_off_map(wb)
            # on_off_wb.save('tmp/xlsx/on_off_wb.xlsx')
            #
            # # gensimに関する処理
            # # 辞書作成、保存
            # dictionary = corpora.Dictionary(normalized_texts)
            # # textsをbowしたコーパスを作成、保存
            # corpus = list(map(dictionary.doc2bow, normalized_texts))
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
            #
            # # 処理時間の計算
            # end_time = time.time()
            # processing_time = end_time - start_time
            #
            # with open('tmp/txt/error_word.txt', encoding='utf-8') as file:
            #     error_word_list = file.readlines()
            #
            # e = evaluation_view.EvaluationView()
            # evaluation_dictionary = e.evaluate(wb)
            #
            # d = {
            #     'form': mapping_form,
            #     'mapping_file': mapping_file,
            #     'power_point_processing': power_point_processing,
            #     'tf_idf_ws_table': tf_idf_ws_table,
            #     'processing_time': processing_time,
            #     'error_word_list': error_word_list,
            #     'evaluation_dictionary': evaluation_dictionary,
            # }
            # power pointの処理ここまで

            mapping_dictionary = {
                'form': mapping_form,
                'material_format': material_format,
                'material_type': material_type,
                'selected_material': selected_material,
                'learning_standard_type': learning_standard_type,
                'selected_learning_standard': selected_learning_standard,
                'characterization_method': characterization_method,
                'mapping_method': mapping_method,
                'weighting': weighting,
            }

            return render(request, 'research/mapping.html', mapping_dictionary)

        else:
            d = {
                'form': mapping_form,
            }
            return render(request, 'research/mapping.html', d)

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
    #                 if np.allclose(skill_vec, np.zeros(300, dtype="float32")):
    #                     continue
    #                 # 1つのスライドの全ての単語で回す
    #                 for word_with_tfidf in words_with_tfidf:
    #                     prs_vec = self.char_service.word_2_vec(word_with_tfidf[0])
    #                     if np.allclose(prs_vec, np.zeros(300, dtype="float32")):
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
    #         for l in list(error_word_set):
    #             file.write(l)
    #
    #     return skill_wb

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
    #                 if np.allclose(skill_vec, np.zeros(300, dtype="float32")):
    #                     continue
    #                 # 1つのスライドの全ての単語で回す
    #                 for word_with_tfidf in words_with_tfidf:
    #                     prs_vec = self.char_service.word_2_vec(word_with_tfidf[0])
    #                     if np.allclose(prs_vec, np.zeros(300, dtype="float32")):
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
    #         for l in list(error_word_set):
    #             file.write(l)
    #
    #     on_off_list = [1 if similar_score >= 15 else 0 for similar_score in similar_score_list]
    #
    #     return on_off_list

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

    # def add_evaluation_on_map(self, ws, index):
    #     """
    #     ワークシートにマッピングの評価を記述
    #
    #     Args:
    #         ws: 評価したいワークシート
    #         index (int): 使用する正解ワークシートのindex
    #     """
    #     sheet_name = "name"
    #     if index == 0:
    #         sheet_name = "大分類(13)"
    #     elif index == 1:
    #         sheet_name = "中分類(31)"
    #     elif index == 2:
    #         sheet_name = "小分類(83)"
    #     elif index == 3:
    #         sheet_name = "評価項目抜粋(83)"
    #     elif index == 4:
    #         sheet_name = "評価項目(293)"
    #     correct_wb = self.prepro_service.get_correct_wb()
    #     correct_ws = correct_wb[sheet_name]
    #
    #     # 類似文章の閾値で回す
    #     for column_index in range(0, 6):
    #         TP = FP = FN = TN = 0
    #
    #         # スキルで回す
    #         for row_num in range(1, ws.max_row + 1):
    #             if ws.cell(row=row_num, column=column_index + 2).value == "○":
    #                 if ws.cell(row=row_num, column=column_index + 2).value == correct_ws.cell(row=row_num,
    #                                                                                           column=3).value:
    #                     TP += 1
    #                 else:
    #                     FP += 1
    #             elif correct_ws.cell(row=row_num, column=3).value == "○":
    #                 FN += 1
    #             else:
    #                 TN += 1
    #
    #         # 一つのパワーポイントで評価
    #         if TP + FP != 0:
    #             precision = TP / (TP + FP)
    #         else:
    #             precision = 0
    #         if TP + FN != 0:
    #             recall = TP / (TP + FN)
    #         else:
    #             recall = 0
    #         if recall + precision != 0:
    #             f_measure = 2 * recall * precision / (recall + precision)
    #         else:
    #             f_measure = 0
    #         ws.cell(row=1 + column_index * 2, column=9).value = "TP"
    #         ws.cell(row=1 + column_index * 2, column=10).value = "FP"
    #         ws.cell(row=1 + column_index * 2, column=11).value = "FN"
    #         ws.cell(row=1 + column_index * 2, column=12).value = "TN"
    #         ws.cell(row=1 + column_index * 2, column=13).value = "precision"
    #         ws.cell(row=1 + column_index * 2, column=14).value = "recall"
    #         ws.cell(row=1 + column_index * 2, column=15).value = "f_measure"
    #
    #         ws.cell(row=2 + column_index * 2, column=9).value = TP
    #         ws.cell(row=2 + column_index * 2, column=10).value = FP
    #         ws.cell(row=2 + column_index * 2, column=11).value = FN
    #         ws.cell(row=2 + column_index * 2, column=12).value = TN
    #         ws.cell(row=2 + column_index * 2, column=13).value = precision
    #         ws.cell(row=2 + column_index * 2, column=14).value = recall
    #         ws.cell(row=2 + column_index * 2, column=15).value = f_measure
