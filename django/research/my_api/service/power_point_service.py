# from pptx import Presentation
# from pathlib import Path


class PowerPointService:
    """
    パワーポイントに関する操作を行う
    """

    @staticmethod
    def prs_2_documents(prs):
        """
        残すのはこれだけだと思う、gensimに合っている
        パワーポイントをsentence_listに変換する

        Args:
            prs: パワーポイント

        Returns:
            文章のリスト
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
                # if isinstance(text, str):
                documents.append(text)
        return documents

    @staticmethod
    def prs_2_pages(prs):
        """
        パワーポイントをsentence_listに変換する(スライド番号を保持したまま)

        Args:
            prs: パワーポイント

        Returns:
            文章の二次元リスト(スライド番号を保持)
        """
        pages = [
            [shape.text_frame.text for shape in slide.shapes if shape.has_text_frame and shape.text_frame.text] for
            slide
            in prs.slides]
        return pages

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
    #             if not text_frame.text:
    #                 continue
    #             text = text_frame.text
    #             # if isinstance(text, str):
    #             text_list.append(text)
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
    #         [shape.text_frame.text for shape in slide.shapes if shape.has_text_frame and shape.text_frame.text] for
    #         slide
    #         in one_prs.slides]
    #     return slide_list

    # def __init__(self, pptx_path):
    #     """
    #     Args:
    #         pptx_path (str): パワーポイントが入ったディレクトリのパス
    #     """
    #     dir_p = Path(pptx_path)
    #     self.prsList = []
    #     for file_p in sorted(dir_p.glob("*")):
    #         self.prsList.append(Presentation(file_p))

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
    #             if not text_frame.text:
    #                 continue
    #             one_text = text_frame.text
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
