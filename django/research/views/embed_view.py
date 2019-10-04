import numpy as np
from django.shortcuts import render
from django.views import View
from scipy import spatial

from pptx import Presentation

from research.forms import EmbeddingForm
from research.my_api.service import power_point_service
from research.my_api.service import excel_service
from research.my_api.service import morphology_service

from research.my_api.service import embedding_service

import time
from gensim import corpora
from gensim import models


class EmbeddingView(View):
    pp_service = power_point_service.PowerPointService()
    ex_service = excel_service.ExcelService("research/my_api/data/xlsx/ITSS+_skill.xlsx",
                                            "research/my_api/data/xlsx/ITSS+_correct_mine.xlsx")
    morph_service = morphology_service.MorphologyService()

    embed_service = embedding_service.EmbeddingService('research/my_api/data/new_model.vec')

    @staticmethod
    def get(request):
        embedding_form = EmbeddingForm(request.GET or None)

        d = {
            'form': embedding_form,
        }
        return render(request, 'research/embed.html', d)

    def post(self, request):
        t1 = time.time()
        embedding_form = EmbeddingForm(request.POST, request.FILES or None)
        if embedding_form.is_valid():

            mapping_file = embedding_form.cleaned_data['mapping_file']
            power_point_processing = embedding_form.cleaned_data['power_point_processing']
            destination = open('tmp/tmp.pptx', 'wb')
            for chunk in mapping_file.chunks():
                destination.write(chunk)
            prs = Presentation('tmp/tmp.pptx')
            documents = self.pp_service.prs_2_documents(prs)
            # wb = self.make_number_map_of_similar_sentence(documents)
            # wb.save("tmp/wb.xlsx")
            # on_off_wb = self.number_map_2_on_off_map(wb)
            # on_off_wb.save('tmp/on_off_wb.xlsx')

            # ws = wb.worksheets[0]
            # values = [cell.value for cell in tuple(ws.columns)[2]]

            preprocessed_documents = [self.morph_service.preprocess_string(document) for document in documents]
            # preprocessed_wb = self.make_number_map_of_similar_sentence(preprocessed_documents)
            # preprocessed_wb.save('tmp/preprocessed_wb.xlsx')
            # preprocessed_on_off_wb = self.number_map_2_on_off_map(preprocessed_wb)
            # preprocessed_on_off_wb.save('tmp/preprocessed_on_off_wb.xlsx')

            # ここからが大事
            removed_marks_documents = [self.morph_service.remove_marks(document) for document in documents]
            converted_numbers_documents = [self.morph_service.convert_numbers(document) for document in
                                           removed_marks_documents]
            extracted_texts = [self.morph_service.extract_identified_words(document, '名詞') for document in
                               converted_numbers_documents]
            normalized_texts = [self.morph_service.normalize_words(document) for document in extracted_texts]
            new_wb = self.make_number_map_of_similar_sentence2(normalized_texts)
            new_wb.save('tmp/new_wb.xlsx')
            new_on_off_wb = self.number_map_2_on_off_map(new_wb)
            new_on_off_wb.save('tmp/new_on_off_wb.xlsx')

            dictionary2 = corpora.Dictionary(normalized_texts)
            # textsをbowしたコーパスを作成、保存
            corpus2 = list(map(dictionary2.doc2bow, normalized_texts))
            # tf_idf modelの生成
            model2 = models.TfidfModel(corpus2)
            # corpusへのモデル適用
            corpus_tf_idf2 = model2[corpus2]

            # id->単語へ変換
            texts_tf_idf2 = []
            for doc in corpus_tf_idf2:
                text_tf_idf2 = []
                for word in doc:
                    text_tf_idf2.append([dictionary2[word[0]], word[1]])
                texts_tf_idf2.append(text_tf_idf2)

            texts_bow2 = []
            for i in corpus2:
                for j in i:
                    one_bow = []
                    word = dictionary2.id2token[j[0]]
                    one_bow.append(word)
                    one_bow.append(j[1])
                    texts_bow2.append(one_bow)

            last_wb = self.make_number_map_of_similar_sentence3(texts_tf_idf2)
            last_wb.save('tmp/last_wb.xlsx')
            last_on_off_wb = self.number_map_2_on_off_map(last_wb)
            last_on_off_wb.save('tmp/last_on_off_wb.xlsx')

            d = {
                'form': embedding_form,
                'mapping_file': mapping_file,
                'power_point_processing': power_point_processing,
                'documents': documents,
                # 'values': values,
            }
            t2 = time.time()
            print(t2 - t1)
            return render(request, 'research/embed.html', d)

        else:
            d = {
                'form': embedding_form,
            }
            return render(request, 'research/embed.html', d)

    def make_number_map_of_similar_sentence(self, documents):
        """
        １つのパワーポイントにおいて複数の閾値による類似単語の数をマップする(単語によるマッピング)
        今は大分類のみ、切り替えは簡単、処理時間が長い
        とりあえずはdocumentsを引数にしておこう
        色々な形式を引数としたメソッドも作ろう

        Args:
            documents: マッピングするdocuments(1次元のlist)

        Returns:
            複数の閾値によりマッピングされたワークブック
        """

        # スライドをsentence_listにする
        texts = self.morph_service.documents_2_texts(documents)  # 2次元リスト
        words = [flatter for inner in texts for flatter in inner]  # 1次元リスト、とりあえずwordsはdocumentsを全て単語にしたものとする

        skill_wb = self.ex_service.get_skill_wb()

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
                print("row_num: {}".format(row_num))
                similar_count1 = 0
                similar_count2 = 0
                similar_count3 = 0
                similar_count4 = 0
                similar_count5 = 0
                similar_count6 = 0
                skill_sentence = ws.cell(row=row_num, column=1).value
                skill_word_list = self.morph_service.document_2_text(skill_sentence)

                # 1つのスキルの単語で回す
                for skill_word in skill_word_list:
                    skill_vec = self.embed_service.word_2_vec(skill_word)
                    if np.allclose(skill_vec, np.zeros(300, dtype="float32")):
                        continue
                    # 1つのスライドの全ての単語で回す
                    for word in words:
                        prs_vec = self.embed_service.word_2_vec(word)
                        if np.allclose(prs_vec, np.zeros(300, dtype="float32")):
                            continue
                        similarity = 1 - spatial.distance.cosine(skill_vec, prs_vec)

                        # 今まで全部elifだった・・・
                        # if 0.95 <= similarity:
                        #     similar_count6 += 1
                        # elif 0.90 <= similarity:
                        #     similar_count5 += 1
                        # elif 0.85 <= similarity:
                        #     similar_count4 += 1
                        # elif 0.80 <= similarity:
                        #     similar_count3 += 1
                        # elif 0.75 <= similarity:
                        #     similar_count2 += 1
                        # elif 0.70 <= similarity:
                        #     similar_count1 += 1

                        if 0.95 <= similarity:
                            similar_count6 += 1
                        if 0.90 <= similarity:
                            similar_count5 += 1
                        if 0.85 <= similarity:
                            similar_count4 += 1
                        if 0.80 <= similarity:
                            similar_count3 += 1
                        if 0.75 <= similarity:
                            similar_count2 += 1
                        if 0.70 <= similarity:
                            similar_count1 += 1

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
        return skill_wb

    def make_number_map_of_similar_sentence2(self, texts):
        """
        １つのパワーポイントにおいて複数の閾値による類似単語の数をマップする(単語によるマッピング)
        今は大分類のみ、切り替えは簡単、処理時間が長い
        とりあえずはdocumentsを引数にしておこう
        色々な形式を引数としたメソッドも作ろう

        Args:
            texts: マッピングするdocuments(1次元のlist)

        Returns:
            複数の閾値によりマッピングされたワークブック
        """

        # スライドをsentence_listにする
        words = [flatter for inner in texts for flatter in inner]  # 1次元リスト、とりあえずwordsはdocumentsを全て単語にしたものとする

        skill_wb = self.ex_service.get_skill_wb()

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
                print("row_num: {}".format(row_num))
                similar_count1 = 0
                similar_count2 = 0
                similar_count3 = 0
                similar_count4 = 0
                similar_count5 = 0
                similar_count6 = 0
                skill_sentence = ws.cell(row=row_num, column=1).value
                skill_word_list = self.morph_service.document_2_text(skill_sentence)

                # 1つのスキルの単語で回す
                for skill_word in skill_word_list:
                    skill_vec = self.embed_service.word_2_vec(skill_word)
                    if np.allclose(skill_vec, np.zeros(300, dtype="float32")):
                        continue
                    # 1つのスライドの全ての単語で回す
                    for word in words:
                        prs_vec = self.embed_service.word_2_vec(word)
                        if np.allclose(prs_vec, np.zeros(300, dtype="float32")):
                            continue
                        similarity = 1 - spatial.distance.cosine(skill_vec, prs_vec)

                        # 今まで全部elifだった・・・
                        # if 0.95 <= similarity:
                        #     similar_count6 += 1
                        # elif 0.90 <= similarity:
                        #     similar_count5 += 1
                        # elif 0.85 <= similarity:
                        #     similar_count4 += 1
                        # elif 0.80 <= similarity:
                        #     similar_count3 += 1
                        # elif 0.75 <= similarity:
                        #     similar_count2 += 1
                        # elif 0.70 <= similarity:
                        #     similar_count1 += 1

                        if 0.95 <= similarity:
                            similar_count6 += 1
                        if 0.90 <= similarity:
                            similar_count5 += 1
                        if 0.85 <= similarity:
                            similar_count4 += 1
                        if 0.80 <= similarity:
                            similar_count3 += 1
                        if 0.75 <= similarity:
                            similar_count2 += 1
                        if 0.70 <= similarity:
                            similar_count1 += 1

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
        return skill_wb

    def make_number_map_of_similar_sentence3(self, texts_tf_idf):
        """
        １つのパワーポイントにおいて複数の閾値による類似単語の数をマップする(単語によるマッピング)
        今は大分類のみ、切り替えは簡単、処理時間が長い
        とりあえずはdocumentsを引数にしておこう
        色々な形式を引数としたメソッドも作ろう

        Args:
            texts_tf_idf: マッピングするdocuments(1次元のlist)

        Returns:
            複数の閾値によりマッピングされたワークブック
        """

        texts_with = [flatter for inner in texts_tf_idf for flatter in inner]
        # print(texts_with)
        # スライドをsentence_listにする
        # words = [flatter for inner in texts for flatter in inner]  # 1次元リスト、とりあえずwordsはdocumentsを全て単語にしたものとする

        skill_wb = self.ex_service.get_skill_wb()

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
                print("row_num: {}".format(row_num))
                similar_count1 = 0
                similar_count2 = 0
                similar_count3 = 0
                similar_count4 = 0
                similar_count5 = 0
                similar_count6 = 0
                skill_sentence = ws.cell(row=row_num, column=1).value
                skill_word_list = self.morph_service.document_2_text(skill_sentence)

                # 1つのスキルの単語で回す
                for skill_word in skill_word_list:
                    skill_vec = self.embed_service.word_2_vec(skill_word)
                    if np.allclose(skill_vec, np.zeros(300, dtype="float32")):
                        continue
                    # 1つのスライドの全ての単語で回す
                    for word_with in texts_with:
                        prs_vec = self.embed_service.word_2_vec(word_with[0])
                        if np.allclose(prs_vec, np.zeros(300, dtype="float32")):
                            continue
                        similarity = 1 - spatial.distance.cosine(skill_vec, prs_vec)

                        # 今まで全部elifだった・・・
                        # if 0.95 <= similarity:
                        #     similar_count6 += 1
                        # elif 0.90 <= similarity:
                        #     similar_count5 += 1
                        # elif 0.85 <= similarity:
                        #     similar_count4 += 1
                        # elif 0.80 <= similarity:
                        #     similar_count3 += 1
                        # elif 0.75 <= similarity:
                        #     similar_count2 += 1
                        # elif 0.70 <= similarity:
                        #     similar_count1 += 1

                        if 0.95 <= similarity:
                            similar_count6 += word_with[1]
                        if 0.90 <= similarity:
                            similar_count5 += word_with[1]
                        if 0.85 <= similarity:
                            similar_count4 += word_with[1]
                        if 0.80 <= similarity:
                            similar_count3 += word_with[1]
                        if 0.75 <= similarity:
                            similar_count2 += word_with[1]
                        if 0.70 <= similarity:
                            similar_count1 += word_with[1]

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
        return skill_wb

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
        correct_wb = self.ex_service.get_correct_wb()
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
