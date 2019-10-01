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


class EmbeddingView(View):
    pp_service = power_point_service.PowerPointService()
    ex_service = excel_service.ExcelService("research/my_api/data/xlsx/ITSS+_skill.xlsx",
                                            "research/my_api/data/xlsx/ITSS+_correct_mine.xlsx")
    morph_service = morphology_service.MorphologyService()

    embed_service = embedding_service.EmbeddingService('research/my_api/data/new_model.vec')

    def get(self, request):
        embedding_form = EmbeddingForm(request.GET or None)
        if embedding_form.is_valid():
            message = 'データ検証に成功しました'
        else:
            message = 'データ検証に失敗しました'
        d = {
            'form': embedding_form,
            'message': message,
        }
        return render(request, 'research/embed.html', d)

    def post(self, request):
        # サーバ内での処理の例 アップロードされたファイルを保存
        # try:
        #     req_file = request.FILES['file']
        #     destination = open('tmp/tmp.pptx', 'wb')
        #     for chunk in req_file.chunks():
        #         destination.write(chunk)
        #     prs = Presentation('tmp/tmp.pptx')
        #
        #     # ファイルを返却
        #     # response = HttpResponse(open('.tmp.pptx', 'rb').read(), content_type='ファイルのMIME type')
        #     # response['Content-Disposition'] = 'attachment; filename="返却時のファイルの名称"'
        #
        #     d = {
        #         'text': prs.slides[1].shapes[1].text
        #     }
        #
        #     return render(request, 'research/embed.html', d)
        #
        # except KeyError:
        #     print('key error')
        #     return render(request, 'research/embed.html')



        embedding_form = EmbeddingForm(request.POST, request.FILES or None)
        if embedding_form.is_valid():
            message = 'データ検証に成功しました'

            mapping_file = embedding_form.cleaned_data['mapping_file']
            mapping_way = embedding_form.cleaned_data['mapping_way']
            destination = open('tmp/tmp.pptx', 'wb')
            for chunk in mapping_file.chunks():
                destination.write(chunk)
            prs = Presentation('tmp/tmp.pptx')
            documents = self.pp_service.prs_2_documents(prs)

            d = {
                'form': embedding_form,
                'message': message,
                'mapping_file': mapping_file,
                'mapping_way': mapping_way,
                'documents': documents,
            }
            return render(request, 'research/embed.html', d)

        else:
            message = 'データ検証に失敗しました'
        d = {
            'form': embedding_form,
            'message': message,
        }
        return render(request, 'research/embed.html', d)

    # def make_number_map_of_similar_sentence_new(self, one_prs):
    #     """
    #     １つのパワーポイントにおいて複数の閾値による類似文章の数をマップする(単語の分散表現の平均を使用)
    #
    #     Args:
    #         one_prs: マッピングするパワーポイント
    #
    #     Returns:
    #         複数の閾値によりマッピングされたワークブック
    #     """
    #
    #     skill_wb = self.ex_service.get_skill_wb()
    #
    #     # スライドをsentence_listにする
    #     one_prs_texts = self.pp_service.one_prs_2_sentences(one_prs)
    #     sentence_list = []
    #     for sentence in one_prs_texts:
    #         sentence_list.append(self.morph_service.preprocess_sentence(sentence))
    #
    #     # シートで回す
    #     sheet_names = skill_wb.sheetnames
    #     for sheet_name in sheet_names:
    #         ws = skill_wb[sheet_name]
    #         ws.title = "結果(%s)" % sheet_name
    #
    #         # スキルで回す
    #         for row_num in range(1, ws.max_row + 1):
    #             similar_count1 = 0
    #             similar_count2 = 0
    #             similar_count3 = 0
    #             similar_count4 = 0
    #             similar_count5 = 0
    #             similar_count6 = 0
    #             one_skill = ws.cell(row=row_num, column=1).value
    #             one_skill_vec = self.sentence_2_identified_vec(one_skill)
    #             if np.allclose(one_skill_vec, np.zeros(300, dtype="float32")):
    #                 continue
    #
    #             # スライド内のテキストボックスで回す
    #             for i in range(0, len(sentence_list)):
    #                 one_prs_vec = self.sentence_2_identified_vec(sentence_list[i])
    #                 if np.allclose(one_prs_vec, np.zeros(300, dtype="float32")):
    #                     continue
    #                 similarity = 1 - spatial.distance.cosine(one_skill_vec, one_prs_vec)
    #
    #                 # 今まで全部elifだった・・・
    #                 # if 0.95 <= similarity:
    #                 #     similar_count6 += 1
    #                 # elif 0.90 <= similarity:
    #                 #     similar_count5 += 1
    #                 # elif 0.85 <= similarity:
    #                 #     similar_count4 += 1
    #                 # elif 0.80 <= similarity:
    #                 #     similar_count3 += 1
    #                 # elif 0.75 <= similarity:
    #                 #     similar_count2 += 1
    #                 # elif 0.70 <= similarity:
    #                 #     similar_count1 += 1
    #
    #                 if 0.95 <= similarity:
    #                     similar_count6 += 1
    #                 if 0.90 <= similarity:
    #                     similar_count5 += 1
    #                 if 0.85 <= similarity:
    #                     similar_count4 += 1
    #                 if 0.80 <= similarity:
    #                     similar_count3 += 1
    #                 if 0.75 <= similarity:
    #                     similar_count2 += 1
    #                 if 0.70 <= similarity:
    #                     similar_count1 += 1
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
    #
    # def sentence_2_identified_vec(self, sentence):
    #     """
    #     文章を特定の品詞のみで平均化した特徴ベクトルに変換する(単語の分散表現の平均を使用)
    #
    #     Args:
    #         sentence (str): 文章
    #
    #     Returns:
    #         特定の品詞における文章の特徴ベクトル
    #     """
    #     # 名詞だけの単語リスト
    #     identified_word_list = []
    #     for identified_word in self.morph_service.sentence_2_identified_words(sentence, '名詞'):
    #         identified_word_list.append(identified_word)
    #     # 名詞だけかつ前処理をした単語リスト
    #     identified_preprocessed_word_list = []
    #     for identified_word in identified_word_list:
    #         identified_preprocessed_word_list.append(self.morph_service.preprocess_word(identified_word))
    #     # # 最終的な単語リスト
    #     last_word_list = []
    #     for word in identified_preprocessed_word_list:
    #         if self.morph_service.preprocess_word(word) == '':
    #             continue
    #         last_word_list.append(self.morph_service.preprocess_word(word))
    #
    #     if not last_word_list:
    #         vec = np.zeros(300, dtype="float32")
    #     else:
    #         vec = self.embed_service.word_list_2_vec(last_word_list)
    #     return vec
