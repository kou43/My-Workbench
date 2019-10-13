# coding: utf-8
import collections
import copy

import numpy as np
from scipy import spatial

from ..service import embedding_service
from ..service import excel_service
from ..service import nlp_service
from ..service import power_point_service


class MappingService:
    """
    マッピングに関する操作を行う
    """

    def __init__(self):
        self.pp_service = power_point_service.PowerPointService()
        self.ex_service = excel_service.ExcelService("data/xlsx/ITSS+_skill.xlsx", "data/xlsx/ITSS+_correct_mine.xlsx")
        self.morph_service = nlp_service.NlpService()
        self.embed_service = embedding_service.EmbeddingService('data/bin_model.vec')

    def make_number_map_of_similar_sentence_new(self, one_prs):
        """
        １つのパワーポイントにおいて複数の閾値による類似文章の数をマップする(単語の分散表現の平均を使用)

        Args:
            skill_wb: 評価基準のワークブック
            one_prs: マッピングするパワーポイント

        Returns:
            複数の閾値によりマッピングされたワークブック
        """

        skill_wb = self.ex_service.get_skill_wb()

        # スライドをsentence_listにする
        one_prs_texts = self.pp_service.prs_2_sentences(one_prs)
        sentence_list = []
        for sentence in one_prs_texts:
            sentence_list.append(self.morph_service.preprocess_sentence(sentence))

        # シートで回す
        sheet_names = skill_wb.sheetnames
        for sheet_name in sheet_names:
            ws = skill_wb[sheet_name]
            ws.title = "結果(%s)" % sheet_name

            # スキルで回す
            for row_num in range(1, ws.max_row + 1):
                similar_count1 = 0
                similar_count2 = 0
                similar_count3 = 0
                similar_count4 = 0
                similar_count5 = 0
                similar_count6 = 0
                one_skill = ws.cell(row=row_num, column=1).value
                one_skill_vec = self.sentence_2_identified_vec(one_skill)
                if np.allclose(one_skill_vec, np.zeros(300, dtype="float32")):
                    continue

                # スライド内のテキストボックスで回す
                for i in range(0, len(sentence_list)):
                    one_prs_vec = self.sentence_2_identified_vec(sentence_list[i])
                    if np.allclose(one_prs_vec, np.zeros(300, dtype="float32")):
                        continue
                    similarity = 1 - spatial.distance.cosine(one_skill_vec, one_prs_vec)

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

    def make_number_map_of_similar_sentence(self, skill_wb, one_prs):
        """
        １つのパワーポイントにおいて複数の閾値による類似文章の数をマップする(単語の分散表現の平均を使用)

        Args:
            skill_wb: 評価基準のワークブック
            one_prs: マッピングするパワーポイント

        Returns:
            複数の閾値によりマッピングされたワークブック
        """

        # スライドをsentence_listにする
        one_prs_texts = self.pp_service.one_prs_2_sentences(one_prs)
        sentence_list = []
        for sentence in one_prs_texts:
            sentence_list.append(self.morph_service.preprocess_sentence(sentence))

        # シートで回す
        sheet_names = skill_wb.sheetnames
        for sheet_name in sheet_names:
            ws = skill_wb[sheet_name]
            ws.title = "結果(%s)" % sheet_name

            # スキルで回す
            for row_num in range(1, ws.max_row + 1):
                similar_count1 = 0
                similar_count2 = 0
                similar_count3 = 0
                similar_count4 = 0
                similar_count5 = 0
                similar_count6 = 0
                one_skill = ws.cell(row=row_num, column=1).value
                one_skill_vec = self.sentence_2_identified_vec(one_skill)
                if np.allclose(one_skill_vec, np.zeros(300, dtype="float32")):
                    continue

                # スライド内のテキストボックスで回す
                for i in range(0, len(sentence_list)):
                    one_prs_vec = self.sentence_2_identified_vec(sentence_list[i])
                    if np.allclose(one_prs_vec, np.zeros(300, dtype="float32")):
                        continue
                    similarity = 1 - spatial.distance.cosine(one_skill_vec, one_prs_vec)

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

    def make_number_map_of_similar_sentence_2(self, skill_wb, one_prs):
        """
        １つのパワーポイントにおいて複数の閾値による類似文章の数をマップする(単語の分散表現の平均を使用、より細かい分類を文章で追加(現在大分類のみ))

        Args:
            skill_wb: 評価基準のワークブック(分類ごとにシートを分けたもの)
            one_prs: マッピングするパワーポイント

        Returns:
            複数の閾値によりマッピングされたワークブック
        """

        # スライドをsentence_listにする
        one_prs_texts = self.pp_service.one_prs_2_sentences(one_prs)
        sentence_list = []
        for sentence in one_prs_texts:
            sentence_list.append(self.morph_service.preprocess_sentence(sentence))

        # エクセルをskill_listにする
        skill_wb_all = self.ex_service.get_wb("data/xlsx/ITSS+_skill_all.xlsx")
        ws = skill_wb_all.active
        # 評価項目リストの作成
        evaluation_item_list = []
        for i in range(2, ws.max_row + 1):
            evaluation_item_list.append(ws.cell(row=i, column=7).value)
        # 小分類リストの作成
        further_sub_category_list = []
        tmp_list = []
        tmp_list.append(ws.cell(row=2, column=4).value)
        tmp_list.append(ws.cell(row=2, column=7).value)
        for i in range(3, ws.max_row + 1):
            if ws.cell(row=i, column=4).value is not None:
                new_list = copy.copy(tmp_list)
                further_sub_category_list.append(new_list)
                tmp_list.clear()
                tmp_list.append(ws.cell(row=i, column=4).value)
            tmp_list.append(ws.cell(row=i, column=7).value)
        else:
            new_list = copy.copy(tmp_list)
            further_sub_category_list.append(new_list)
        # 中分類リストの作成
        sub_category_list = []
        tmp_list.clear()
        tmp_list.append(ws.cell(row=2, column=3).value)
        tmp_list.append(ws.cell(row=2, column=4).value)
        tmp_list.append(ws.cell(row=2, column=7).value)
        for i in range(3, ws.max_row + 1):
            if ws.cell(row=i, column=3).value is not None:
                new_list = copy.copy(tmp_list)
                sub_category_list.append(new_list)
                tmp_list.clear()
                tmp_list.append(ws.cell(row=i, column=3).value)
            if ws.cell(row=i, column=4).value is not None:
                tmp_list.append(ws.cell(row=i, column=4).value)
            tmp_list.append(ws.cell(row=i, column=7).value)
        else:
            new_list = copy.copy(tmp_list)
            sub_category_list.append(new_list)
        # 大分類リストの作成
        category_list = []
        tmp_list.clear()
        tmp_list.append(ws.cell(row=2, column=2).value)
        tmp_list.append(ws.cell(row=2, column=3).value)
        tmp_list.append(ws.cell(row=2, column=4).value)
        tmp_list.append(ws.cell(row=2, column=7).value)
        for i in range(3, ws.max_row + 1):
            if ws.cell(row=i, column=2).value is not None:
                new_list = copy.copy(tmp_list)
                category_list.append(new_list)
                tmp_list.clear()
                tmp_list.append(ws.cell(row=i, column=2).value)
            if ws.cell(row=i, column=3).value is not None:
                tmp_list.append(ws.cell(row=i, column=3).value)
            if ws.cell(row=i, column=4).value is not None:
                tmp_list.append(ws.cell(row=i, column=4).value)
            tmp_list.append(ws.cell(row=i, column=7).value)
        else:
            new_list = copy.copy(tmp_list)
            category_list.append(new_list)

        # 文章の結合(よくない処理)。しかも小分類のみ。
        sentence_list = []
        for skill in category_list:
            tmp = ''
            for sentence in skill:
                tmp += str(sentence)
            sentence_list.append(tmp)

        ws2 = skill_wb['大分類(13)']

        # スキルで回す
        for row_num in range(1, ws2.max_row + 1):
            similar_count1 = 0
            similar_count2 = 0
            similar_count3 = 0
            similar_count4 = 0
            similar_count5 = 0
            similar_count6 = 0
            one_skill = sentence_list[row_num - 1]
            one_skill_vec = self.sentence_2_identified_vec(one_skill)
            if np.allclose(one_skill_vec, np.zeros(300, dtype="float32")):
                continue

            # スライド内のテキストボックスで回す
            for i in range(0, len(sentence_list)):
                one_prs_vec = self.sentence_2_identified_vec(sentence_list[i])
                if np.allclose(one_prs_vec, np.zeros(300, dtype="float32")):
                    continue
                similarity = 1 - spatial.distance.cosine(one_skill_vec, one_prs_vec)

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

            ws2.cell(row=row_num, column=2).value = similar_count1
            ws2.cell(row=row_num + 1, column=2).value = 0.70
            ws2.cell(row=row_num, column=3).value = similar_count2
            ws2.cell(row=row_num + 1, column=3).value = 0.75
            ws2.cell(row=row_num, column=4).value = similar_count3
            ws2.cell(row=row_num + 1, column=4).value = 0.80
            ws2.cell(row=row_num, column=5).value = similar_count4
            ws2.cell(row=row_num + 1, column=5).value = 0.85
            ws2.cell(row=row_num, column=6).value = similar_count5
            ws2.cell(row=row_num + 1, column=6).value = 0.90
            ws2.cell(row=row_num, column=7).value = similar_count6
            ws2.cell(row=row_num + 1, column=7).value = 0.95

        skill_wb.close()
        return skill_wb

    def make_number_map_of_similar_sentence_3(self, skill_wb, one_prs, similar_criterion):
        """
        １つのパワーポイントにおいて指定の閾値による類似文章の数をマップする(対応するスライドを保持、結果が良いものをより良くするための実験用)

        Args:
            skill_wb: 評価基準のワークブック
            one_prs: マッピングするパワーポイント
            similar_criterion (float): 類似文章の閾値(0~1)

        Returns:
            指定の閾値によりマッピングされたワークブック
        """

        # スライドを保持したまま単語リストへ
        slide_list = self.pp_service.one_prs_2_sentences_2(one_prs)
        preprocessed_sentence_list = [[self.morph_service.preprocess_sentence(sentence) for sentence in slide] for slide
                                      in
                                      slide_list]

        # シートで回す
        sheet_names = skill_wb.sheetnames
        for sheet_name in sheet_names:
            ws = skill_wb[sheet_name]
            ws.title = "結果(%s)" % sheet_name

            # スキルで回す
            for row_num in range(1, ws.max_row + 1):
                similar_count = 0
                sample_str = ''
                one_skill = ws.cell(row=row_num, column=1).value
                one_skill_vec = self.sentence_2_identified_vec(one_skill)
                if np.allclose(one_skill_vec, np.zeros(300, dtype="float32")):
                    continue
                # スライドで回す
                for slide in preprocessed_sentence_list:
                    # スライド内のテキストボックスで回す
                    for i, sentence in enumerate(slide):
                        one_prs_vec = self.sentence_2_identified_vec(sentence)
                        if np.allclose(one_prs_vec, np.zeros(300, dtype="float32")):
                            continue
                        similarity = 1 - spatial.distance.cosine(one_skill_vec, one_prs_vec)

                        if similar_criterion <= similarity:
                            similar_count += 1
                            sample_str += str(i) + ','

                count_map = collections.Counter(sample_str.split(','))
                ws.cell(row=row_num, column=2).value = similar_count
                ws.cell(row=row_num, column=3).value = sample_str
                ws.cell(row=row_num, column=4).value = count_map.most_common()[0][0]
                ws.cell(row=ws.max_row + 1, column=2).value = similar_criterion

        skill_wb.close()
        return skill_wb

    def make_number_map_of_similar_sentence_4(self, skill_wb, one_prs):
        """
        １つのパワーポイントにおいて複数の閾値による類似単語の数をマップする(単語によるマッピング)

        Args:
            skill_wb: 評価基準のワークブック
            one_prs: マッピングするパワーポイント

        Returns:
            複数の閾値によりマッピングされたワークブック
        """

        # スライドをsentence_listにする
        prs_sentence_list = self.pp_service.one_prs_2_sentences(one_prs)
        prs_word_list = self.morph_service.sentence_list_2_last_word_list(prs_sentence_list, False)

        # シートで回す
        # sheet_names = skill_wb.sheetnames
        # for sheet_name in sheet_names:
        #     ws = skill_wb[sheet_name]
        #     ws.title = "結果(%s)" % sheet_name

        # 今は大分類だけのシートで回す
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
                skill_word_list = self.morph_service.sentence_2_last_word_list(skill_sentence)

                # 1つのスキルの単語で回す
                for skill_word in skill_word_list:
                    skill_vec = self.embed_service.word_2_vec(skill_word)
                    if np.allclose(skill_vec, np.zeros(300, dtype="float32")):
                        continue
                    # 1つのスライドの全ての単語で回す
                    for prs_word in prs_word_list:
                        prs_vec = self.embed_service.word_2_vec(prs_word)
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

    def make_number_map_of_similar_sentence_5(self, skill_wb, one_prs):
        """
        １つのパワーポイントにおいて複数の閾値による類似単語の数をマップする(単語によるマッピング、下位の分類の情報を含む)

        Args:
            skill_wb: 評価基準のワークブック
            one_prs: マッピングするパワーポイント

        Returns:
            複数の閾値によりマッピングされたワークブック
        """

        # スライドをsentence_listにしてからword_listにする
        prs_sentence_list = self.pp_service.one_prs_2_sentences(one_prs)
        prs_word_list = self.morph_service.sentence_list_2_last_word_list(prs_sentence_list, False)

        # エクセルをskill_listにしてからword_listにする
        skill_wb_all = self.ex_service.get_wb("data/xlsx/ITSS+_skill_all.xlsx")
        ws = skill_wb_all.active
        # 評価項目リストの作成
        evaluation_item_list = []
        for i in range(2, ws.max_row + 1):
            evaluation_item_list.append(ws.cell(row=i, column=7).value)
        evaluation_item_word_list = self.morph_service.sentence_list_2_last_word_list(evaluation_item_list, False)
        # 小分類リストの作成
        further_sub_category_list = []
        tmp_list = []
        tmp_list.append(ws.cell(row=2, column=4).value)
        tmp_list.append(ws.cell(row=2, column=7).value)
        for i in range(3, ws.max_row + 1):
            if ws.cell(row=i, column=4).value is not None:
                new_list = copy.copy(tmp_list)
                further_sub_category_list.append(new_list)
                tmp_list.clear()
                tmp_list.append(ws.cell(row=i, column=4).value)
            tmp_list.append(ws.cell(row=i, column=7).value)
        else:
            new_list = copy.copy(tmp_list)
            further_sub_category_list.append(new_list)
        further_sub_category_word_list = [self.morph_service.sentence_list_2_last_word_list(further_sub_category, False)
                                          for
                                          further_sub_category in further_sub_category_list]
        # 中分類リストの作成
        sub_category_list = []
        tmp_list.clear()
        tmp_list.append(ws.cell(row=2, column=3).value)
        tmp_list.append(ws.cell(row=2, column=4).value)
        tmp_list.append(ws.cell(row=2, column=7).value)
        for i in range(3, ws.max_row + 1):
            if ws.cell(row=i, column=3).value is not None:
                new_list = copy.copy(tmp_list)
                sub_category_list.append(new_list)
                tmp_list.clear()
                tmp_list.append(ws.cell(row=i, column=3).value)
            if ws.cell(row=i, column=4).value is not None:
                tmp_list.append(ws.cell(row=i, column=4).value)
            tmp_list.append(ws.cell(row=i, column=7).value)
        else:
            new_list = copy.copy(tmp_list)
            sub_category_list.append(new_list)
        sub_category_word_list = [self.morph_service.sentence_list_2_last_word_list(sub_category, False) for
                                  sub_category in
                                  sub_category_list]
        # 大分類リストの作成
        category_list = []
        tmp_list.clear()
        tmp_list.append(ws.cell(row=2, column=2).value)
        tmp_list.append(ws.cell(row=2, column=3).value)
        tmp_list.append(ws.cell(row=2, column=4).value)
        tmp_list.append(ws.cell(row=2, column=7).value)
        for i in range(3, ws.max_row + 1):
            if ws.cell(row=i, column=2).value is not None:
                new_list = copy.copy(tmp_list)
                category_list.append(new_list)
                tmp_list.clear()
                tmp_list.append(ws.cell(row=i, column=2).value)
            if ws.cell(row=i, column=3).value is not None:
                tmp_list.append(ws.cell(row=i, column=3).value)
            if ws.cell(row=i, column=4).value is not None:
                tmp_list.append(ws.cell(row=i, column=4).value)
            tmp_list.append(ws.cell(row=i, column=7).value)
        else:
            new_list = copy.copy(tmp_list)
            category_list.append(new_list)
        category_word_list = [self.morph_service.sentence_list_2_last_word_list(category, False) for category in
                              category_list]

        # 文章の結合(よくない処理)。大分類のみ。
        skill_list = []  # 単語に分割されたskillごとのlist(二次元)
        for category in category_word_list:
            tmp = list(set(category))
            skill_list.append(tmp)

        ws = skill_wb['大分類(13)']
        ws.title = "結果(大分類(13))"

        for index, skill in enumerate(skill_list):
            self.morph_service.make_text_file(skill, '大分類({})'.format(index + 1))

        # スキルで回す
        for index, skill_word_list in enumerate(skill_list):
            print('index: {}'.format(index))
            similar_count1 = 0
            similar_count2 = 0
            similar_count3 = 0
            similar_count4 = 0
            similar_count5 = 0
            similar_count6 = 0
            # 1つのスキルの単語で回す
            for skill_word in skill_word_list:
                skill_vec = self.embed_service.word_2_vec(skill_word)
                if np.allclose(skill_vec, np.zeros(300, dtype="float32")):
                    continue
                # 1つのスライドの全ての単語で回す
                for prs_word in prs_word_list:
                    prs_vec = self.embed_service.word_2_vec(prs_word)
                    if np.allclose(prs_vec, np.zeros(300, dtype="float32")):
                        continue
                    similarity = 1 - spatial.distance.cosine(skill_vec, prs_vec)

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

            ws.cell(row=index + 1, column=2).value = similar_count1
            ws.cell(row=index + 2, column=2).value = 0.70
            ws.cell(row=index + 1, column=3).value = similar_count2
            ws.cell(row=index + 2, column=3).value = 0.75
            ws.cell(row=index + 1, column=4).value = similar_count3
            ws.cell(row=index + 2, column=4).value = 0.80
            ws.cell(row=index + 1, column=5).value = similar_count4
            ws.cell(row=index + 2, column=5).value = 0.85
            ws.cell(row=index + 1, column=6).value = similar_count5
            ws.cell(row=index + 2, column=6).value = 0.90
            ws.cell(row=index + 1, column=7).value = similar_count6
            ws.cell(row=index + 2, column=7).value = 0.95

        skill_wb.close()
        return skill_wb

    def make_number_map_of_similar_sentence_6(self, skill_wb, one_prs):
        """
        １つのパワーポイントにおいて複数の閾値による類似単語の数をマップする(単語によるマッピング、下位の分類の情報を含む)
        5から少しだけ編集、パワポも重複削除

        Args:
            skill_wb: 評価基準のワークブック
            one_prs: マッピングするパワーポイント

        Returns:
            複数の閾値によりマッピングされたワークブック
        """

        # スライドをsentence_listにしてからword_listにする
        prs_sentence_list = self.pp_service.one_prs_2_sentences(one_prs)
        prs_word_list = self.morph_service.sentence_list_2_last_word_list(prs_sentence_list, False)
        prs_word_list = list(set(prs_word_list))

        # エクセルをskill_listにしてからword_listにする
        skill_wb_all = self.ex_service.get_wb("data/xlsx/ITSS+_skill_all.xlsx")
        ws = skill_wb_all.active
        # 評価項目リストの作成
        evaluation_item_list = []
        for i in range(2, ws.max_row + 1):
            evaluation_item_list.append(ws.cell(row=i, column=7).value)
        evaluation_item_word_list = self.morph_service.sentence_list_2_last_word_list(evaluation_item_list, False)
        # 小分類リストの作成
        further_sub_category_list = []
        tmp_list = []
        tmp_list.append(ws.cell(row=2, column=4).value)
        tmp_list.append(ws.cell(row=2, column=7).value)
        for i in range(3, ws.max_row + 1):
            if ws.cell(row=i, column=4).value is not None:
                new_list = copy.copy(tmp_list)
                further_sub_category_list.append(new_list)
                tmp_list.clear()
                tmp_list.append(ws.cell(row=i, column=4).value)
            tmp_list.append(ws.cell(row=i, column=7).value)
        else:
            new_list = copy.copy(tmp_list)
            further_sub_category_list.append(new_list)
        further_sub_category_word_list = [self.morph_service.sentence_list_2_last_word_list(further_sub_category, False)
                                          for
                                          further_sub_category in further_sub_category_list]
        # 中分類リストの作成
        sub_category_list = []
        tmp_list.clear()
        tmp_list.append(ws.cell(row=2, column=3).value)
        tmp_list.append(ws.cell(row=2, column=4).value)
        tmp_list.append(ws.cell(row=2, column=7).value)
        for i in range(3, ws.max_row + 1):
            if ws.cell(row=i, column=3).value is not None:
                new_list = copy.copy(tmp_list)
                sub_category_list.append(new_list)
                tmp_list.clear()
                tmp_list.append(ws.cell(row=i, column=3).value)
            if ws.cell(row=i, column=4).value is not None:
                tmp_list.append(ws.cell(row=i, column=4).value)
            tmp_list.append(ws.cell(row=i, column=7).value)
        else:
            new_list = copy.copy(tmp_list)
            sub_category_list.append(new_list)
        sub_category_word_list = [self.morph_service.sentence_list_2_last_word_list(sub_category, False) for
                                  sub_category in
                                  sub_category_list]
        # 大分類リストの作成
        category_list = []
        tmp_list.clear()
        tmp_list.append(ws.cell(row=2, column=2).value)
        tmp_list.append(ws.cell(row=2, column=3).value)
        tmp_list.append(ws.cell(row=2, column=4).value)
        tmp_list.append(ws.cell(row=2, column=7).value)
        for i in range(3, ws.max_row + 1):
            if ws.cell(row=i, column=2).value is not None:
                new_list = copy.copy(tmp_list)
                category_list.append(new_list)
                tmp_list.clear()
                tmp_list.append(ws.cell(row=i, column=2).value)
            if ws.cell(row=i, column=3).value is not None:
                tmp_list.append(ws.cell(row=i, column=3).value)
            if ws.cell(row=i, column=4).value is not None:
                tmp_list.append(ws.cell(row=i, column=4).value)
            tmp_list.append(ws.cell(row=i, column=7).value)
        else:
            new_list = copy.copy(tmp_list)
            category_list.append(new_list)
        category_word_list = [self.morph_service.sentence_list_2_last_word_list(category, False) for category in
                              category_list]

        # 文章の結合(よくない処理)。大分類のみ。
        skill_list = []  # 単語に分割されたskillごとのlist(二次元)
        for category in category_word_list:
            tmp = list(set(category))
            skill_list.append(tmp)

        ws = skill_wb['大分類(13)']
        ws.title = "結果(大分類(13))"

        for index, skill in enumerate(skill_list):
            self.morph_service.make_text_file(skill, '大分類({})'.format(index + 1))

        # スキルで回す
        for index, skill_word_list in enumerate(skill_list):
            print('index: {}'.format(index))
            similar_count1 = 0
            similar_count2 = 0
            similar_count3 = 0
            similar_count4 = 0
            similar_count5 = 0
            similar_count6 = 0
            # 1つのスキルの単語で回す
            for skill_word in skill_word_list:
                skill_vec = self.embed_service.word_2_vec(skill_word)
                if np.allclose(skill_vec, np.zeros(300, dtype="float32")):
                    continue
                # 1つのスライドの全ての単語で回す
                for prs_word in prs_word_list:
                    prs_vec = self.embed_service.word_2_vec(prs_word)
                    if np.allclose(prs_vec, np.zeros(300, dtype="float32")):
                        continue
                    similarity = 1 - spatial.distance.cosine(skill_vec, prs_vec)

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

            ws.cell(row=index + 1, column=2).value = similar_count1
            ws.cell(row=index + 2, column=2).value = 0.70
            ws.cell(row=index + 1, column=3).value = similar_count2
            ws.cell(row=index + 2, column=3).value = 0.75
            ws.cell(row=index + 1, column=4).value = similar_count3
            ws.cell(row=index + 2, column=4).value = 0.80
            ws.cell(row=index + 1, column=5).value = similar_count4
            ws.cell(row=index + 2, column=5).value = 0.85
            ws.cell(row=index + 1, column=6).value = similar_count5
            ws.cell(row=index + 2, column=6).value = 0.90
            ws.cell(row=index + 1, column=7).value = similar_count6
            ws.cell(row=index + 2, column=7).value = 0.95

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

    def sentence_2_identified_vec(self, sentence):
        """
        文章を特定の品詞のみで平均化した特徴ベクトルに変換する(単語の分散表現の平均を使用)

        Args:
            sentence (str): 文章

        Returns:
            特定の品詞における文章の特徴ベクトル
        """
        # 名詞だけの単語リスト
        identified_word_list = []
        for identified_word in self.morph_service.sentence_2_identified_words(sentence, '名詞'):
            identified_word_list.append(identified_word)
        # 名詞だけかつ前処理をした単語リスト
        identified_preprocessed_word_list = []
        for identified_word in identified_word_list:
            identified_preprocessed_word_list.append(self.morph_service.preprocess_word(identified_word))
        # # 最終的な単語リスト
        last_word_list = []
        for word in identified_preprocessed_word_list:
            if self.morph_service.preprocess_word(word) == '':
                continue
            last_word_list.append(self.morph_service.preprocess_word(word))

        if not last_word_list:
            vec = np.zeros(300, dtype="float32")
        else:
            vec = self.embed_service.word_list_2_vec(last_word_list)
        return vec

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

    def make_result_summary(self):
        """
        F値などの結果をまとめてアウトプットする(未完成)
        Returns:
            F値などがまとまったExcel
        """
        print("sample world")

    def make_all_mapping(self, one_prs):
        """
        現在のマッピングを全て行い保存(今はerror_wordの重複削除も置いておきます)
        Args:
            one_prs: 1つのスライド
        """
        skill_wb = self.ex_service.get_skill_wb()  # シートの別れたITSS+のwb
        mapped_1 = self.make_number_map_of_similar_sentence(skill_wb, one_prs)
        mapped_1.save("result/mapped_1.xlsx")
        skill_wb = self.ex_service.get_skill_wb()  # シートの別れたITSS+のwb
        mapped_2 = self.make_number_map_of_similar_sentence_2(skill_wb, one_prs)
        mapped_2.save("result/mapped_2.xlsx")
        skill_wb = self.ex_service.get_skill_wb()  # シートの別れたITSS+のwb
        mapped_3 = self.make_number_map_of_similar_sentence_3(skill_wb, one_prs, 0.70)
        mapped_3.save("result/mapped_3.xlsx")
        skill_wb = self.ex_service.get_skill_wb()  # シートの別れたITSS+のwb
        mapped_4 = self.make_number_map_of_similar_sentence_4(skill_wb, one_prs)
        mapped_4.save("result/mapped_4.xlsx")
        skill_wb = self.ex_service.get_skill_wb()  # シートの別れたITSS+のwb
        mapped_5 = self.make_number_map_of_similar_sentence_5(skill_wb, one_prs)
        mapped_5.save("result/mapped_5.xlsx")
        mapped_6 = self.make_number_map_of_similar_sentence_6(skill_wb, one_prs)
        mapped_6.save("result/mapped_6.xlsx")

        on_off_wb_1 = self.number_map_2_on_off_map(mapped_1)
        on_off_wb_1.save("result/on_off_1.xlsx")
        on_off_wb_2 = self.number_map_2_on_off_map(mapped_2)
        on_off_wb_2.save("result/on_off_2.xlsx")

        on_off_wb_4 = self.number_map_2_on_off_map(mapped_4)
        on_off_wb_4.save("result/on_off_4.xlsx")
        on_off_wb_5 = self.number_map_2_on_off_map(mapped_5)
        on_off_wb_5.save("result/on_off_5.xlsx")
        on_off_wb_6 = self.number_map_2_on_off_map(mapped_6)
        on_off_wb_6.save("result/on_off_6.xlsx")

        with open('data/txt/error_sentence_word(all).txt', 'r', encoding='utf-8') as all_file:
            with open('data/txt/error_sentence_word.txt', 'w', encoding='utf-8') as file:
                file.writelines(set(all_file.readlines()))

        with open('data/txt/error_word(all).txt', 'r', encoding='utf-8') as all_file:
            with open('data/txt/error_word.txt', 'w', encoding='utf-8') as file:
                file.writelines(set(all_file.readlines()))
