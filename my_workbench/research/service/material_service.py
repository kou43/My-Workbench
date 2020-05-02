import os
from pptx import Presentation
from pdfminer.pdfinterp import PDFResourceManager, PDFPageInterpreter
from pdfminer.converter import TextConverter
from pdfminer.layout import LAParams
from pdfminer.pdfpage import PDFPage
from io import StringIO


class MaterialService:
    """
    パワーポイントに関する操作を行う
    """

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
        パワーポイントをdocumentに変換する

        Args:
            prs: パワーポイント

        Returns:
            document(文章の1次元リスト)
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
    # def load_by_directory(pptx_directory_path):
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

    def load_by_directory(self, directory_path):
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
                one_documents = self.prs_2_documents(prs)
                documents.append(one_documents)
            if file[-4:] == '.pdf':
                documents.append(self.load_pdf(directory_path + '/' + file))
        return documents

    def load_material(self, material_path):
        """
        Args:
            material_path (str): 教材(pdf or pptx)のパス
        Returns:
            document(文章のリスト)
        """
        # documents = None
        # file = os.listdir(material_path)
        # if file[-5:] == '.pptx':
        #     prs = Presentation(file)
        #     documents = self.prs_2_documents(prs)
        # if file[-4:] == '.pdf':
        #     documents = self.load_pdf(file)
        # return documents

        documents = None
        if material_path[-5:] == '.pptx':
            prs = Presentation(material_path)
            documents = self.prs_2_documents(prs)
        if material_path[-4:] == '.pdf':
            documents = self.load_pdf(material_path)
        return documents

    def load_by_directory_with_bold(self, directory_path):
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
                documents.append(self.load_pdf(directory_path + '/' + file))
        return documents

    @staticmethod
    def load_pdf(path):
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
        device = TextConverter(rsrcmgr, outfp, codec='utf-8', laparams=laparams)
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

    # @staticmethod
    # def one_prs_2_sentences(one_prs):
    #     """
    #     パワーポイントをsentence_listに変換する
    #
    #     Args:
    #         one_prs: パワーポイント
    #
    #     Returns:
    #         文章のリスト
    #     """
    #     text_list = []
    #     for slide in one_prs.slides:
    #         for shape in slide.shapes:
    #             if not shape.has_text_frame:
    #                 continue
    #             text_frame = shape.text_frame
    #             if not text_frame.txt:
    #                 continue
    #             txt = text_frame.txt
    #             # if isinstance(txt, str):
    #             text_list.append(txt)
    #     return text_list
    #
    # @staticmethod
    # def one_prs_2_sentences_with_index(one_prs):
    #     """
    #     パワーポイントをsentence_listに変換する(スライド番号を保持したまま)
    #
    #     Args:
    #         one_prs: パワーポイント
    #
    #     Returns:
    #         文章の二次元リスト(スライド番号を保持)
    #     """
    #     slide_list = [
    #         [shape.text_frame.txt for shape in slide.shapes if shape.has_text_frame and shape.text_frame.txt] for
    #         slide
    #         in one_prs.slides]
    #     return slide_list

    # def add_one_prs(self, pptx_path):
    #     """
    #     prsListにパワーポイントを追加
    #
    #     Args:
    #         pptx_path (str): パワーポイントのパス
    #     """
    #     self.prsList.append(pptx_path)

    # def show_one_prs(self, index):
    #     """
    #     １つのパワーポイントの中身の単語を表示する
    #
    #     Args:
    #         index (int): prsListにおけるindex
    #     """
    #     prs = self.prsList[index]
    #     for slide in prs.slides:
    #         for shape in slide.shapes:
    #             if not shape.has_text_frame:
    #                 continue
    #             text_frame = shape.text_frame
    #             if not text_frame.txt:
    #                 continue
    #             one_text = text_frame.txt
    #             print(one_text)

    # def get_all_prs(self):
    #     """
    #     全てのパワーポイントを取得する
    #
    #     Returns:
    #         全てのパワーポイント
    #     """
    #     return self.prsList

    # def get_one_prs(self, index):
    #     """
    #     指定のパワーポイントを1つ取得する
    #     Args:
    #         index (int): パワーポイントのindex
    #
    #     Returns:
    #         1つのパワーポイント
    #
    #     """
    #     return self.prsList[index]
