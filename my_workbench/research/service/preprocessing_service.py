# coding: utf-8
import os
import re
import unicodedata
from io import StringIO

import MeCab
import jaconv
from openpyxl import load_workbook
from pdfminer.converter import TextConverter
from pdfminer.layout import LAParams
from pdfminer.pdfinterp import PDFResourceManager, PDFPageInterpreter
from pdfminer.pdfpage import PDFPage
from pptx import Presentation


class PreprocessingService:
    """
    前処理に関する操作を行う(Power Point, PDF, Excelの操作を含む)

    Attributes:
        mecab: 辞書を読みこんだエンティティ
    """

    def __init__(self):
        self.mecab = MeCab.Tagger("-Ochasen -d research/static/data/mecab-ipadic-neologd/")

    # 言語の前処理(MeCab, gensim(多分増える))
    def document_2_text(self, document):
        """
        文章を単語リストに変換する(単純な分かち書き)

        Args:
            document (str): 1つの文章

        Returns:
            単語の1次元リスト、txt
        """
        text = []
        word_inf_list = self.mecab.parse(document).split('\n')
        for i in range(0, len(word_inf_list) - 2):
            one_word_inf = word_inf_list[i].split()
            text.append(one_word_inf[0])
        return text

    def documents_2_texts(self, documents):
        """
        gensimに合わせたメソッド、documents(sentence_list)を二次元リストであるtextsに変換する

        Args:
            documents: 文章の一次元リスト

        Returns:
            二次元のリスト、texts(gensimのdictionary形式)
        """
        texts = [self.document_2_text(document) for document in documents]
        return texts

    # 前処理関係
    @staticmethod
    def remove_marks(document):
        """
        記号を取り除く
        Args:
            document (str): 処理を行いたい文章

        Returns:
            記号を取り除いた文章
        """
        removed_document = re.sub(r'[!"“#$%&()*+\-.,/:;<=>?@\[\\\]^_`{|}~]', '', document)
        removed_document = re.sub(r'[\r\t\n]', '', removed_document)
        removed_document = re.sub(r'　', '', removed_document)
        return removed_document

    @staticmethod
    def convert_numbers(document):
        """
        数字を0に変換する
        Args:
            document (str): 処理を行いたい文章

        Returns:
            数字を0に変換した文章
        """
        converted_document = re.sub(r'[123456789]', '0', document)
        return converted_document

    def extract_identified_words(self, document, part):
        """
        特定の品詞のみ抽出する
        Args:
            document (str): 処理を行いたい文章
            part (str): 抽出したい品詞

        Returns:
            特定の品詞のみ抽出したwordのlist(1次元リスト、空リストの場合有り)
        """
        word_list = []
        node = self.mecab.parseToNode(document)
        while node:
            hinshi = node.feature.split(',')[0]
            if hinshi == part:
                word_list.append(node.surface)
            node = node.next
        return word_list

    def sentence_2_identified_words(self, sentence, part):
        """
        文章を指定した品詞の単語リストに変換する

        Args:
            sentence (str): 文章
            part (str): 品詞

        Returns:
            単語のリスト
        """
        word_list = []
        word_inf_list = self.mecab.parse(sentence).split('\n')
        for i in range(0, len(word_inf_list) - 2):
            one_word_inf = word_inf_list[i].split()
            if len(one_word_inf) < 3:
                continue
            if one_word_inf[3].startswith(part):
                word_list.append(one_word_inf[0])
        return word_list

    @staticmethod
    def normalize_words(word):
        """
        単語を正規化する(半角カナを全角カナに変換)
        Args:
            word (str): 処理を行いたい単語

        Returns:
            正規化した単語
        """
        if unicodedata.east_asian_width(word[0]) == 'H':
            normalized_word = (jaconv.h2z(word, digit=True, ascii=True))
        else:
            normalized_word = word
        return normalized_word

    def preprocess_document(self, document):
        """
        documentを前処理する
        Args:
            document (str): 1つの文章

        Returns:
            前処理されたtext(1次元リスト)
        """
        removed_marks_document = self.remove_marks(document)
        converted_numbers_document = self.convert_numbers(removed_marks_document)
        extracted_text = self.extract_identified_words(converted_numbers_document, '名詞')
        normalized_text = [self.normalize_words(word) for word in extracted_text]
        preprocessed_text = normalized_text

        return preprocessed_text

    def preprocess_documents(self, documents):
        """
        documentsから前処理を行ったtexts(文章ごとに区切りのある単語の2次元リスト)にする処理のまとめ

        Args:
            documents: documents(文書のリスト)

        Returns:
            preprocessed_texts(単語の2次元リスト)
        """
        # 文書の前処理
        valid_documents = [document for document in documents if document != '']
        removed_marks_documents = [self.remove_marks(document) for document in valid_documents]
        converted_numbers_documents = [self.convert_numbers(document) for document in
                                       removed_marks_documents]
        extracted_texts = [self.extract_identified_words(document, '名詞') for document in
                           converted_numbers_documents if
                           self.extract_identified_words(document, '名詞') != '']
        # ストップワードの処理、これは独立させたい
        stop_words = ['cid', '0', '00', '000', '0000', '00000', '000000', '0000000', '00000000', '000000000',
                      '0000000000', '00000000000', '000000000000', '0000000000000', '00000000000000', '000000000000000',
                      '0000000000000000', '00000000000000000', '000000000000000000', '0000000000000000000000000']
        extracted_texts_without_stop_word = [[word for word in extracted_text if word not in stop_words] for
                                             extracted_text in extracted_texts]
        normalized_texts = [[self.normalize_words(word) for word in text] for text in
                            extracted_texts_without_stop_word]
        preprocessed_texts = normalized_texts
        return preprocessed_texts

    # 教材に関する処理
    def load_directory(self, directory_path):
        """
        ディレクトリの中にあるファイルをそれぞれdocumentsにする

        Args:
            directory_path (str): 教材(pdf or pptx)が入ったディレクトリのパス

        Returns:
            documents_list(ファイルをそれぞれdocumentsにしたリスト)
        """
        files = os.listdir(directory_path)
        files.sort()
        documents_list = []
        for file in files:
            if file[-5:] == '.pptx':
                prs = Presentation(directory_path + "/" + file)
                documents = self.prs_2_documents(prs)
                documents_list.append(documents)
            if file[-4:] == '.pdf':
                documents_list.append(self.pdf_2_documents(directory_path + '/' + file))
        return documents_list

    def load_material(self, material_path):
        """
        Args:
            material_path (str): 教材(pdf or pptx)のパス
        Returns:
            documents(文章のリスト)
        """
        # documents = None
        # file = os.listdir(material_path)
        # if file[-5:] == '.pptx':
        #     prs = Presentation(file)
        #     documents = self.prs_2_documents(prs)
        # if file[-4:] == '.pdf':
        #     documents = self.pdf_2_documents(file)
        # return documents

        documents = None
        if material_path[-5:] == '.pptx':
            prs = Presentation(material_path)
            documents = self.prs_2_documents(prs)
        if material_path[-4:] == '.pdf':
            documents = self.pdf_2_documents(material_path)
        return documents

    def load_material_with_bold(self, material_path):
        """
        教材をdocumentsにする(pptxのみ太字を倍の重み付け)

        Args:
            material_path (str): 教材(pdf or pptx)のパス
        Returns:
            documentsとbold_documents
        """

        documents = None
        bold_documents = []
        if material_path[-5:] == '.pptx':
            prs = Presentation(material_path)
            documents, bold_documents = self.prs_2_documents_with_bold_list(prs)
        if material_path[-4:] == '.pdf':
            documents = self.pdf_2_documents(material_path)
        return documents, bold_documents

    def load_directory_with_bold(self, directory_path):
        """
        Args:
            directory_path (str): 教材(pdf or pptx)が入ったディレクトリのパス
        Returns:
            documents(文章のリスト)
        """
        files = os.listdir(directory_path)
        files.sort()
        documents = []
        for file in files:
            if file[-5:] == '.pptx':
                prs = Presentation(directory_path + "/" + file)
                one_documents, bold_list = self.prs_2_documents_with_bold_list(prs)
                one_documents += bold_list
                documents.append(one_documents)
            if file[-4:] == '.pdf':
                documents.append(self.pdf_2_documents(directory_path + '/' + file))
        return documents

    # Power Pointに関する処理
    @staticmethod
    def prs_2_documents(prs):
        """
        パワーポイントをdocumentに変換する

        Args:
            prs: パワーポイント

        Returns:
            document(文章の1次元リスト)
        """
        documents = []
        for slide in prs.slides:
            for shape in slide.shapes:
                if not shape.has_text_frame:
                    continue
                text_frame = shape.text_frame
                if not text_frame.text:
                    continue
                text = text_frame.text
                # if isinstance(txt, str):
                documents.append(text)
        return documents

    @staticmethod
    def prs_2_documents_with_bold_list(prs):
        """

        Args:
            prs: パワーポイント

        Returns:
        """
        documents = []
        bold_run_list = []
        for slide in prs.slides:
            for shape in slide.shapes:
                if not shape.has_text_frame:
                    continue
                text_frame = shape.text_frame
                if not text_frame.text:
                    continue
                text = text_frame.text
                # if isinstance(txt, str):
                documents.append(text)

                for paragraph in text_frame.paragraphs:
                    for run in paragraph.runs:
                        if run.font.bold:
                            bold_run_list.append(run.text)
        return documents, bold_run_list

    @staticmethod
    def prs_2_pages(prs):
        """
        パワーポイントを、スライドごとにリストを分けてdocumentに変換する

        Args:
            prs: パワーポイント

        Returns:
            スライドごとに分けたdocumentの2次元リスト
        """
        pages = [
            [shape.text_frame.text for shape in slide.shapes if shape.has_text_frame and shape.text_frame.text] for
            slide
            in prs.slides]
        return pages

    # @staticmethod
    # def load_directory(pptx_directory_path):
    #     """
    #     Args:
    #         pptx_directory_path (str): パワーポイントが入ったディレクトリのパス
    #     Returns:
    #         プレゼンテーションのリスト
    #     """
    #     files = os.listdir(pptx_directory_path)
    #     files.sort()
    #     prs_list = []
    #     for file in files:
    #         if file[-5:] == '.pptx':
    #             prs_list.append(Presentation(pptx_directory_path + "/" + file))
    #     return prs_list

    # PDFに関する処理
    @staticmethod
    def pdf_2_documents(path):
        """
        pdfをloadするメソッド
        Args:
            path: pdfファイルのパス
        Returns:
            pdfをdocumentとしたファイル
        """
        fp = open(path, 'rb')

        # リソースマネージャインスタンス
        rsrcmgr = PDFResourceManager()
        # 出力先インスタンス
        outfp = StringIO()
        # パラメータインスタンス
        laparams = LAParams()
        # 縦書き文字を横並びで出力する
        laparams.detect_vertical = True
        # デバイスの初期化
        device = TextConverter(rsrcmgr, outfp, laparams=laparams)
        # テキスト抽出インタプリタインスタンス
        interpreter = PDFPageInterpreter(rsrcmgr, device)
        # 対象ページを読み、テキスト抽出する。（maxpages：0は全ページ）
        for page in PDFPage.get_pages(fp, pagenos=None, maxpages=0, password=None, caching=True,
                                      check_extractable=True):
            interpreter.process_page(page)
        # 取得したテキストをすべて読みだす
        ret = outfp.getvalue()
        # 後始末をしておく
        fp.close()
        device.close()
        outfp.close()
        # 空白と改行をとりさり一塊のテキストとして返す
        ret = ret.split('\n')

        return ret

    # Excelに関する処理
    @staticmethod
    def get_skill_wb():
        """
        評価基準のワークブックを取得する

        Returns:
            評価基準のワークブック
        """
        skill_path = "research/static/data/learning_standard/itss/ITSS+_skill.xlsx"
        return load_workbook(skill_path)

    @staticmethod
    def get_correct_wb():
        """
        正解が記述されたワークブックを取得する

        Returns:
            正解が記述されたワークブック
        """
        correct_path = "research/static/data/correct_data/smart_se/ITSS+_correct_mine.xlsx"
        return load_workbook(correct_path)

    # @staticmethod
    # def gensim_test(texts):
    #     """
    #     gensimに関する基本的な処理(現在testだがBOWコーパスととTF-IDFモデルを保存)
    #     ファイルを作成して保持
    #     ここに(相対)パスを書いているのは良くない
    #     Args:
    #         texts: 二次元のtextsリスト(gensimのdictionary形式)
    #     """
    #     # 辞書作成、保存
    #     dictionary = corpora.Dictionary(texts)
    #     dictionary.save_as_text('research/static/data/corpus/texts.dict.txt')
    #     dictionary.save_as_text('tmp/texts.dict.txt')
    #     # textsをbowしたコーパスを作成、保存
    #     corpus = list(map(dictionary.doc2bow, texts))
    #     corpora.MmCorpus.serialize('research/static/data/corpus/bag_of_words.mm', corpus)
    #     corpora.MmCorpus.serialize('tmp/bag_of_words.mm', corpus)
    #     # tf_idf modelの生成
    #     model = models.TfidfModel(corpus)
    #     # corpusへのモデル適用
    #     corpus_tf_idf = model[corpus]
    #
    #     # id->単語へ変換
    #     texts_tf_idf = []
    #     for doc in corpus_tf_idf:
    #         text_tf_idf = []
    #         for word in doc:
    #             text_tf_idf.append([dictionary[word[0]], word[1]])
    #         texts_tf_idf.append(text_tf_idf)
    #
    #     # tf-idfのtextを保存
    #     with open("research/static/data/corpus/tf_idf_words.txt", 'w') as f:
    #         for txt in texts_tf_idf:
    #             for word in txt:
    #                 write = word[0] + ', ' + str(word[1]) + '\n'
    #                 f.write(write)
    #
    #     with open("tmp/tf_idf_words.txt", 'w') as f:
    #         for txt in texts_tf_idf:
    #             for word in txt:
    #                 write = word[0] + ', ' + str(word[1]) + '\n'
    #                 f.write(write)

    # @staticmethod
    # def preprocess_string(string):
    #     """
    #     文章の前処理を行う
    #     Args:
    #         string (str): 前処理を行いたい文章
    #
    #     Returns:
    #         前処理された文章
    #     """
    #     string = re.sub(r'[!"“#$%&()*+\-.,/:;<=>?@\[\\\]^_`{|}~]', '', string)
    #     string = re.sub(r'[\r\t]', '', string)
    #     string = re.sub(r'　', '', string)
    #     return string



    # def sentence_2_last_word_list(self, sentence):
    #     """
    #     文章を前処理を済ませた単語リストに変換する
    #     Args:
    #         sentence (str): 文章
    #
    #     Returns:
    #         前処理を済ませた単語の一次元リスト
    #     """
    #     # 文章の前処理
    #     preprocessed_sentence = self.preprocess_sentence(sentence)
    #     # 名詞だけの単語リスト
    #     identified_word_list = []
    #     for identified_word in self.sentence_2_identified_words(preprocessed_sentence, '名詞'):
    #         identified_word_list.append(identified_word)
    #     # 名詞だけかつ前処理をした単語リスト
    #     identified_preprocessed_word_list = []
    #     for identified_word in identified_word_list:
    #         identified_preprocessed_word_list.append(self.preprocess_word(identified_word))
    #     # 最終的な単語リスト
    #     last_word_list = []
    #     for word in identified_preprocessed_word_list:
    #         if self.preprocess_word(word) == '':
    #             continue
    #         last_word_list.append(self.preprocess_word(word))
    #
    #     return last_word_list

    # def documents_2_texts_with_processing(self, sentence_list):
    #     """
    #     documents(sentence_list)を二次元のtextsリストに変換する
    #     Args:
    #         sentence_list: 文章の一次元リスト
    #
    #     Returns:
    #         二次元のtextsリスト(gensimのdictionary形式)
    #     """
    #     preprocessed_sentence_list = [self.preprocess_sentence(sentence) for sentence in sentence_list]
    #     texts = [self.sentence_2_identified_words(sentence, '名詞') for sentence in
    #              preprocessed_sentence_list]
    #     preprocessed_texts = [[self.preprocess_word(word) for word in new_word_list] for new_word_list in
    #                           texts]
    #     preprocessed_texts = [list(filter(lambda w: w != '', txt)) for txt in preprocessed_texts]
    #     return preprocessed_texts

    # def sentence_list_2_last_word_list(self, sentence_list, save_flg):
    #     """
    #     文章リストを前処理を済ませた単語リストに変換する(同時にテキストファイルの保存)
    #     Args:
    #         sentence_list: 文章の一次元リスト
    #         save_flg (bool): trueでテキストファイルを保存、falseで何も保存しない
    #
    #     Returns:
    #         前処理を済ませた単語の一次元リスト
    #     """
    #     # 文章リストの前処理
    #     preprocessed_sentence_list = []
    #     for sentence in sentence_list:
    #         if type(sentence) is not str:
    #             continue
    #         preprocessed_sentence_list.append(self.preprocess_sentence(sentence))
    #     # 名詞だけの単語リスト
    #     identified_word_list = []
    #     for sentence in preprocessed_sentence_list:
    #         for identified_word in self.sentence_2_identified_words(sentence, '名詞'):
    #             identified_word_list.append(identified_word)
    #     # 名詞だけかつ前処理をした単語リスト
    #     identified_preprocessed_word_list = []
    #     for identified_word in identified_word_list:
    #         identified_preprocessed_word_list.append(self.preprocess_word(identified_word))
    #     # 最終的な単語リスト
    #     last_word_list = []
    #     for word in identified_preprocessed_word_list:
    #         if self.preprocess_word(word) == '':
    #             continue
    #         last_word_list.append(self.preprocess_word(word))
    #     # save_flgがtrueならテキストファイルの保存
    #     if save_flg:
    #         self.make_text_file(sentence_list, "sentence")
    #         self.make_text_file(preprocessed_sentence_list, "preprocessed_sentence")
    #         self.make_text_file(identified_word_list, "identified_word")
    #         self.make_text_file(identified_preprocessed_word_list, "identified_preprocessed_word")
    #         self.make_text_file(last_word_list, "last_word")
    #
    #     return last_word_list

    # @staticmethod
    # def make_text_file(text_list, name):
    #     """
    #     一次元stringリスト(改行なし)からテキストファイルを作成する
    #     Args:
    #         text_list: 一次元のstringリスト(改行なし)
    #         name: 保存するテキストファイルの名前
    #     """
    #     new_text_list = [txt + '\n' for txt in text_list]
    #     with open('data/txt/{}.txt'.format(name), 'w', encoding='utf-8') as file:
    #         file.writelines(new_text_list)
    #
    # @staticmethod
    # def preprocess_sentence(sentence):
    #     """
    #     文章の前処理を行う
    #     Args:
    #         sentence (str): 前処理を行いたい文章
    #
    #     Returns:
    #         前処理された文章
    #     """
    #     sentence = re.sub(r'[!"“#$%&()*+\-.,/:;<=>?@\[\\\]^_`{|}~]', '', sentence)
    #     sentence = re.sub(r'[\r\t]', '', sentence)
    #     sentence = re.sub(r'　', '', sentence)
    #     return sentence
    #
    # @staticmethod
    # def preprocess_word(word):
    #     """
    #     単語の前処理を行う
    #     Args:
    #         word (str): 前処理を行いたい単語
    #
    #     Returns:
    #         前処理された単語
    #     """
    #     word = re.sub(r'[!"“#$%&()*+\-.,/:;<=>?@\[\\\]^_`{|}~・、。＞＜（）･【】「」．：⇓→]', '', word)
    #     word = re.sub(r'[\n\r\t]', '', word)
    #     word = re.sub(r'　', '', word)
    #     return word

    # def gensim_test_2(self, slide_list):
    #     """
    #     スライドを保持しているgensimのdictionary_listを作成する処理
    #     Args:
    #         slide_list: 文章の二次元リスト(スライド番号を保持)
    #     """
    #     # スライドを保持したまま単語リストへ
    #
    #     preprocessed_sentence_list = [[self.preprocess_sentence(sentence) for sentence in slide] for slide in
    #                                   slide_list]
    #     identified_word_list = [[self.sentence_2_identified_words(sentence, '名詞') for sentence in slide] for
    #                             slide
    #                             in preprocessed_sentence_list]
    #     identified_preprocessed_word_list = [
    #         [[self.preprocess_word(word) for word in sentence] for sentence in slide] for slide in
    #         identified_word_list]
    #     dictionary_list = [corpora.Dictionary(texts) for texts in identified_preprocessed_word_list]
