from openpyxl import load_workbook


class ExcelService:
    """
    エクセルに関する操作を行う

    Attributes:
        skill_path: 評価基準だけのワークブックのパス
        correct_path: 人手の正解が記述されたワークブックのパス
    """

    def __init__(self, skill_path, correct_path):
        """
        Args:
            skill_path (str): 評価基準ワークブックのパス
            correct_path (str): 正解ワークブックのパス
        """
        self.skill_path = skill_path
        self.correct_path = correct_path

    def get_skill_wb(self):
        """
        評価基準のワークブックを取得する

        Returns:
            評価基準のワークブック
        """
        return load_workbook(self.skill_path)

    def get_correct_wb(self):
        """
        正解が記述されたワークブックを取得する

        Returns:
            正解が記述されたワークブック
        """
        return load_workbook(self.correct_path)

    # @staticmethod
    # def get_wb(excel_path):
    #     """
    #     指定されたパスのワークブックを取得する
    #
    #     Args:
    #         excel_path (str): 取得したいワークブックのパス
    #
    #     Returns:
    #         指定されたワークブック
    #     """
    #     return load_workbook(excel_path)
    #
    # @staticmethod
    # def make_wb():
    #     """
    #     新しいワークブックを作成する
    #
    #     Returns:
    #         新しいワークブック
    #     """
    #     return openpyxl.Workbook()
