from django.shortcuts import render
from django.views import View
from gensim import corpora
from gensim import matutils
from gensim import models
from pptx import Presentation

from research.service import power_point_service, excel_service, nlp_service

from django.urls import reverse_lazy
from django.views import generic
# from ..forms import SingleUploadModelForm
from ..models import UploadFile

class NlpView(View):
    # template_name = 'research/preprocessing.html'
    # login_url = '/accounts/login/'
    # redirect_field_name = '//'

    pp_service = power_point_service.PowerPointService()
    ex_service = excel_service.ExcelService("research/static/data/xlsx/ITSS+_skill.xlsx",
                                            "research/static/data/xlsx/ITSS+_correct_mine.xlsx")
    nlp_service = nlp_service.NlpService()

    @staticmethod
    def get(request):
        return render(request, 'research/preprocessing.html')

    def post(self, request):
        try:

            bold_list = None
            documents = None
            # uploadされたファイル(pptx)を読み込んで一時保存してから再度呼び出し
            req_file = request.FILES['file']
            if req_file.name[-5:] == '.pptx':
                destination = open('tmp/pptx/tmp.pptx', 'wb')
                for chunk in req_file.chunks():
                    destination.write(chunk)
                prs = Presentation('tmp/pptx/tmp.pptx')
                documents = self.pp_service.prs_2_documents(prs)
            if req_file.name[-4:] == '.pdf':
                destination = open('tmp/pdf/tmp.pdf', 'wb')
                for chunk in req_file.chunks():
                    destination.write(chunk)
                documents = self.pp_service.load_pdf('tmp/pdf/tmp.pdf')

            # destination = open('tmp/pptx/tmp.pptx', 'wb')
            # for chunk in req_file.chunks():
            #     destination.write(chunk)
            # prs = Presentation('tmp/pptx/tmp.pptx')

            # 文書の前処理
            # documents, bold_list = self.pp_service.prs_2_documents_with_bold_list(prs)
            texts = self.nlp_service.documents_2_texts(documents)
            removed_marks_documents = [self.nlp_service.remove_marks(document) for document in documents]
            converted_numbers_documents = [self.nlp_service.convert_numbers(document) for document in
                                           removed_marks_documents]
            extracted_texts = [self.nlp_service.extract_identified_words(document, '名詞') for document in
                               converted_numbers_documents]
            normalized_texts = [[self.nlp_service.normalize_words(word) for word in text] for text in extracted_texts]

            print(bold_list)

            # 各文書の保存
            with open('tmp/txt/documents.txt', 'w', encoding='utf-8') as file:
                file.writelines(documents)

            # gensimに関する処理
            # 辞書作成、保存
            dictionary = corpora.Dictionary(normalized_texts)

            # # no_berow: 使われてる文章がno_berow個以下の単語無視
            # # no_above: 使われてる文章の割合がno_above以上の場合無視
            # dictionary.filter_extremes(no_below=20, no_above=0.3)

            # dictionaryのsave
            # 今はdictionary元の単語も少ないし、保存場所もtmpにしておく
            dictionary.save_as_text('tmp/txt/one_dictionary.txt')
            # ちなみにロード
            # dictionary = corppra.Dictionary.load_from_text('file')

            # textsをbowしたコーパスを作成、保存
            corpus = list(map(dictionary.doc2bow, normalized_texts))
            print(len(corpus))

            dense_list = []
            for sentence in corpus:
                dense = list(matutils.corpus2dense([sentence], num_terms=len(dictionary)).T[0])
                dense_list.append(dense)

            # 1つのスライドに含まれる全ての文章ごとの特徴ベクトル(1つ目のスライドは478個
            data_train = dense_list
            # print(data_train[477])

            # 正解のラベル
            list1 = [1] * 200
            list2 = [2] * 200
            list3 = [3] * 78
            label_train = list1 + list2 + list3

            # estimator = RandomForestClassifier()
            #
            # # 学習させる
            # estimator.fit(data_train, label_train)
            # print("学習しました")
            #
            # # 作成したモデルで予測してみる
            # label_predict = estimator.predict(data_train)
            # # print(label_train)
            # # print(label_predict)
            # print(estimator.score(data_train, label_train))
            # print(len(data_train))
            # print(len(label_train))
            # # print(data_train)
            # # print(label_train)
            #
            # print(cross_val_score(estimator, data_train, label_train))
            #
            # # print(estimator.predict(data_train))
            #
            # data_train_s, data_test_s, label_train_s, label_test_s = train_test_split(data_train, label_train, test_size=0.4)
            # new_estimator = RandomForestClassifier()
            # new_estimator.fit(data_train_s, label_train_s)
            # # print(new_estimator.score(data_test_s, label_test_s))
            # # print(data_train_s)
            # # print(label_train_s)
            #
            # # tf_idf modelの生成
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
                'bold_list': bold_list,
            }

            return render(request, 'research/preprocessing.html', d)

        except KeyError as e:
            d = {
                'error': e,
            }
            return render(request, 'research/preprocessing.html', d)


# class SingleUploadWithModelView(generic.CreateView):
#     model = UploadFile
#     form_class = SingleUploadModelForm
#     template_name = 'research/upload.html'
#     success_url = reverse_lazy('research:file_list')

class FileListView(generic.ListView):
    model = UploadFile