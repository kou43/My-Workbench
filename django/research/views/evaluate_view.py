import numpy as np
from django.shortcuts import render
from django.views import View
from scipy import spatial
from gensim import corpora
from gensim import models

from pptx import Presentation

from research.my_api.service import power_point_service
from research.my_api.service import excel_service
from research.my_api.service import morphology_service

from openpyxl import load_workbook


class EvaluateView(View):
    pp_service = power_point_service.PowerPointService()
    ex_service = excel_service.ExcelService("research/my_api/data/xlsx/ITSS+_skill.xlsx",
                                            "research/my_api/data/xlsx/ITSS+_correct_mine.xlsx")
    morph_service = morphology_service.MorphologyService()

    @staticmethod
    def get(request):
        wb = load_workbook("tmp/on_off_wb.xlsx")
        ws = wb.worksheets[0]
        values = [cell.value for cell in tuple(ws.columns)[2]]

        d = {
            'values': values,
        }

        return render(request, 'research/evaluate.html', d)

    def post(self, request):
        try:
            req_file = request.FILES['file']
            destination = open('tmp/tmp.pptx', 'wb')
            for chunk in req_file.chunks():
                destination.write(chunk)
            prs = Presentation('tmp/tmp.pptx')

            documents = self.pp_service.prs_2_documents(prs)
            texts = self.morph_service.documents_2_texts(documents)
            pages = self.pp_service.prs_2_pages(prs)
            with open('tmp/documents.txt', 'w', encoding='utf-8') as file:
                file.writelines(documents)
            with open('tmp/texts.txt', 'w', encoding='utf-8') as file:
                [file.writelines(text) for text in texts]
            with open('tmp/pages.txt', 'w', encoding='utf-8') as file:
                [file.writelines(document) for document in documents]

            # pages != [page, page, page]
            # pages == [documents, documents, documents]
            # pageという概念は、documentsを区切りなく繋いだものである
            preprocessed_documents = [self.morph_service.preprocess_string(document) for document in documents]
            preprocessed_texts = [[self.morph_service.preprocess_string(word) for word in text] for text in texts]
            preprocessed_pages = [[self.morph_service.preprocess_string(document) for document in documents] for
                                  documents in pages]

            self.morph_service.gensim_test(texts)

            ### 以下gensim_testの内容の一部 ###
            # 辞書作成、保存
            dictionary = corpora.Dictionary(texts)
            # textsをbowしたコーパスを作成、保存
            corpus = list(map(dictionary.doc2bow, texts))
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

            texts_bow = []
            for i in corpus:
                for j in i:
                    one_bow = []
                    word = dictionary.id2token[j[0]]
                    one_bow.append(word)
                    one_bow.append(j[1])
                    texts_bow.append(one_bow)

            # tf = [flatten for inner in texts_tf_idf for flatten in inner]

            d = {
                'title': req_file.name,
                'documents': documents,
                'texts': texts,
                'pages': pages,
                'preprocessed_documents': preprocessed_documents,
                'preprocessed_texts': preprocessed_texts,
                'preprocessed_pages': preprocessed_pages,

                'dictionary': dictionary,
                'corpus': corpus,
                'model': model,
                'corpus_tf_idf': corpus_tf_idf,
                'texts_tf_idf': texts_tf_idf,
                'texts_bow': texts_bow,
            }

            return render(request, 'research/nlp.html', d)

        except KeyError:
            print('key error')
            return render(request, 'research/upload.html')
