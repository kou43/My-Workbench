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


class NlpView(View):
    pp_service = power_point_service.PowerPointService()
    ex_service = excel_service.ExcelService("research/my_api/data/xlsx/ITSS+_skill.xlsx",
                                            "research/my_api/data/xlsx/ITSS+_correct_mine.xlsx")
    morph_service = morphology_service.MorphologyService()

    @staticmethod
    def get(request):
        return render(request, 'research/nlp.html')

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
            # preprocessed_documents = [self.morph_service.remove_marks(document) for document in documents]
            # preprocessed_texts = [[self.morph_service.remove_marks(word) for word in text] for text in texts]
            # preprocessed_pages = [[self.morph_service.remove_marks(document) for document in documents] for
            #                       documents in pages]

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

            removed_marks_documents = [self.morph_service.remove_marks(document) for document in documents]
            converted_numbers_documents = [self.morph_service.convert_numbers(document) for document in
                                           removed_marks_documents]
            extracted_texts = [self.morph_service.extract_identified_words(document, '名詞') for document in
                               converted_numbers_documents]
            normalized_texts = [self.morph_service.normalize_words(document) for document in extracted_texts]

            # 辞書作成、保存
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

            d = {
                'title': req_file.name,
                'documents': documents,
                'texts': texts,
                'pages': pages,

                'dictionary': dictionary,
                'corpus': corpus,
                'model': model,
                'corpus_tf_idf': corpus_tf_idf,
                'texts_tf_idf': texts_tf_idf,
                'texts_bow': texts_bow,

                'removed_marks_documents': removed_marks_documents,
                'converted_numbers_documents': converted_numbers_documents,
                'extracted_texts': extracted_texts,
                'normalized_texts': normalized_texts,

                'texts_tf_idf2': texts_tf_idf2,
            }

            return render(request, 'research/nlp.html', d)

        except KeyError:
            print('key error')
            return render(request, 'research/upload.html')
