from openpyxl import load_workbook

skill_path = "research/static/data/learning_standard/itss/ITSS+_skill.xlsx",
correct_path = "research/static/data/correct_data/smart_se/ITSS+_correct_mine.xlsx"


class LearningStandardService:
    """
    エクセルに関する操作を行う
    """

    @staticmethod
    def get_skill_wb():
        """
        評価基準のワークブックを取得する

        Returns:
            評価基準のワークブック
        """
        return load_workbook(skill_path)

    @staticmethod
    def get_correct_wb():
        """
        正解が記述されたワークブックを取得する

        Returns:
            正解が記述されたワークブック
        """
        return load_workbook(correct_path)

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
