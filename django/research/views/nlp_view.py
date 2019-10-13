from django.shortcuts import render
from django.views import View
from gensim import corpora
from gensim import models
from pptx import Presentation

from research.my_api.service import excel_service
from research.my_api.service import nlp_service
from research.my_api.service import power_point_service

# from django.contrib.auth.mixins import LoginRequiredMixin


class NlpView(View):
    # template_name = 'research/nlp.html'
    # login_url = '/accounts/login/'
    # redirect_field_name = '//'

    pp_service = power_point_service.PowerPointService()
    ex_service = excel_service.ExcelService("research/my_api/data/xlsx/ITSS+_skill.xlsx",
                                            "research/my_api/data/xlsx/ITSS+_correct_mine.xlsx")
    nlp_service = nlp_service.NlpService()

    @staticmethod
    def get(request):
        return render(request, 'research/nlp.html')

    def post(self, request):
        try:
            # uploadされたファイル(pptx)を読み込んで一時保存してから再度呼び出し
            req_file = request.FILES['file']
            destination = open('tmp/pptx/tmp.pptx', 'wb')
            for chunk in req_file.chunks():
                destination.write(chunk)
            prs = Presentation('tmp/pptx/tmp.pptx')

            # 文書の前処理
            documents = self.pp_service.prs_2_documents(prs)
            texts = self.nlp_service.documents_2_texts(documents)
            removed_marks_documents = [self.nlp_service.remove_marks(document) for document in documents]
            converted_numbers_documents = [self.nlp_service.convert_numbers(document) for document in
                                           removed_marks_documents]
            extracted_texts = [self.nlp_service.extract_identified_words(document, '名詞') for document in
                               converted_numbers_documents]
            normalized_texts = [[self.nlp_service.normalize_words(word) for word in text] for text in extracted_texts]

            # 各文書の保存
            with open('tmp/txt/documents.txt', 'w', encoding='utf-8') as file:
                file.writelines(documents)

            # gensimに関する処理
            # 辞書作成、保存
            dictionary = corpora.Dictionary(normalized_texts)
            # textsをbowしたコーパスを作成、保存
            corpus = list(map(dictionary.doc2bow, normalized_texts))
            # tf_idf modelの生成
            model = models.TfidfModel(corpus)
            # corpusへのモデル適用
            corpus_tf_idf = model[corpus]

            # id->単語へ変換
            texts_tf_idf = []
            for doc in corpus_tf_idf:
                text_tf_idf = []
                for word in doc:
                    text_tf_idf.append([dictionary[word[0]], word[1]])
                texts_tf_idf.append(text_tf_idf)
            # bowと単語の対応list作成
            texts_bow = []
            for i in corpus:
                for j in i:
                    one_bow = []
                    word = dictionary.id2token[j[0]]
                    one_bow.append(word)
                    one_bow.append(j[1])
                    texts_bow.append(one_bow)

            # tf-idfのtextを保存
            with open("tmp/txt/tf_idf_words.txt", 'w') as f:
                for text in texts_tf_idf:
                    for word in text:
                        write = word[0] + ', ' + str(word[1]) + '\n'
                        f.write(write)

            # スライドごとに分割したpageについての処理を作成予定
            # pages = self.pp_service.prs_2_pages(prs)
            # with open('tmp/pages.txt', 'w', encoding='utf-8') as file:
            #     [file.writelines(document) for document in documents]

            d = {
                'title': req_file.name,

                'documents': documents,
                'texts': texts,
                'removed_marks_documents': removed_marks_documents,
                'converted_numbers_documents': converted_numbers_documents,
                'extracted_texts': extracted_texts,
                'normalized_texts': normalized_texts,

                'dictionary': dictionary,
                'corpus': corpus,
                'model': model,
                'corpus_tf_idf': corpus_tf_idf,
                'texts_tf_idf': texts_tf_idf,
                'texts_bow': texts_bow,
            }

            return render(request, 'research/nlp.html', d)

        except KeyError:
            message = 'key error'
            d = {
                'message': message,
            }
            return render(request, 'research/nlp.html')
