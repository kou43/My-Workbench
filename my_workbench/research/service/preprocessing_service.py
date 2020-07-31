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

from research.models import MaterialWord, MaterialSentence


class PreprocessingService:
    """
    前処理に関する操作を行う(Power Point, PDF, Excelの操作を含む)

    Attributes:
        mecab: 辞書を読みこんだエンティティ
    """

    def __init__(self):
        self.mecab = MeCab.Tagger("-Ochasen -d research/static/data/mecab-ipadic-neologd/")
        stop_words = ['cid', '0', '00', '000', '0000', '00000', '000000', '0000000', '00000000', '000000000',
                      '0000000000', '00000000000', '000000000000', '0000000000000', '00000000000000', '000000000000000',
                      '0000000000000000', '00000000000000000', '000000000000000000', '0000000000000000000000000']
        stop_words_append = ['0回', '座', '学', '演習', '年度', '科目', '領域', '分類', 'K', '概要', '担当者', '鷲崎弘宜', '岡崎', '正一', '大黒',
                             '篤', '以下', '準備', '学習', '前提', '履修', '最終', '内平', '直志', 'WASEDA', 'NEO', '教室', '早稲田大学', '開講',
                             '計画', '場所', '時数', 'コマ', '到達', '目標', '名', '内容', '理解', 'こと', '増倉', '孝一', 'ミネルヴァ書房', '著',
                             'ID', '領', '域', '分', '類']
        self.all_stop_words = stop_words + stop_words_append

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
        word_list = [word for word in word_list if word != '']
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
        # normalized_text = [self.normalize_words(word) for word in extracted_text]
        # preprocessed_text = normalized_text

        # ストップワードの処理、これは独立させたい
        stop_words = self.all_stop_words
        extracted_text_without_stop_word = [word for word in extracted_text if word not in stop_words]
        normalized_text = [self.normalize_words(word) for word in extracted_text_without_stop_word]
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
        stop_words = self.all_stop_words
        extracted_texts_without_stop_word = [[word for word in extracted_text if word not in stop_words] for
                                             extracted_text in extracted_texts]
        normalized_texts = [[self.normalize_words(word) for word in text] for text in
                            extracted_texts_without_stop_word]
        preprocessed_texts = normalized_texts
        preprocessed_texts = [preprocessed_text for preprocessed_text in preprocessed_texts if
                              len(preprocessed_text) != 0]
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
        教材(pptx, pdf)をdocumentsにする

        Args:
            material_path (str): 教材(pdf or pptx)のパス

        Returns:
            documents(文章のリスト)
        """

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
        ディレクトリに存在する教材をそれぞれdocumentsにする

        Args:
            directory_path (str): 教材(pdf or pptx)が入ったディレクトリのパス

        Returns:
            documentsのlist(多分2次元のリスト)
        """
        files = os.listdir(directory_path)
        files.sort()
        documents_list = []
        for file in files:
            if file[-5:] == '.pptx':
                prs = Presentation(directory_path + "/" + file)
                one_documents, bold_list = self.prs_2_documents_with_bold_list(prs)
                one_documents += bold_list
                documents_list.append(one_documents)
            if file[-4:] == '.pdf':
                documents_list.append(self.pdf_2_documents(directory_path + '/' + file))
        return documents_list

    @staticmethod
    def get_material_words(material_id):
        """
        教材のIDから、教材中に含まれる全ての単語のリストを取得する

        Args:
            material_id: 教材のID

        Returns:
            words(単語の1次元リスト)
        """
        material_word_list = MaterialWord.objects.filter(material_id=material_id).order_by('id')
        material_words = [material_word.word for material_word in material_word_list]
        return material_words

    def get_material_texts(self, material_id):
        """
        教材のIDから、教材のtextsを取得する

        Args:
            material_id: 教材のID

        Returns:
            texts(2次元リスト)
        """
        material_sentence_list = MaterialSentence.objects.filter(material_id=material_id).order_by('id')
        material_documents = [material_sentence.sentence for material_sentence in material_sentence_list]
        material_texts = self.documents_2_texts(material_documents)
        return material_texts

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
        パワーポイントを読み込んでdocumentsとbold_run_listを返す

        Args:
            prs: パワーポイント

        Returns:
            documentsとbold_run_list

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
