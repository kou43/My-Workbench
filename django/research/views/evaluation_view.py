from django.shortcuts import render
from django.views import View
from openpyxl import load_workbook

from research.my_api.service import excel_service
from research.my_api.service import nlp_service
from research.my_api.service import power_point_service


class EvaluationView(View):
    pp_service = power_point_service.PowerPointService()
    ex_service = excel_service.ExcelService("research/my_api/data/xlsx/ITSS+_skill.xlsx",
                                            "research/my_api/data/xlsx/ITSS+_correct_mine.xlsx")
    nlp_service = nlp_service.NlpService()

    def get(self, request):
        wb = load_workbook("tmp/xlsx/on_off_wb.xlsx")
        ws = wb.worksheets[0]
        evaluation_dictionary = self.evaluate(wb)

        d = {
            'evaluation_dictionary': evaluation_dictionary,
        }

        return render(request, 'research/evaluation.html', d)

    def post(self, request):
        d = {
            'sample': 'hello',
        }

        return render(request, 'research/nlp.html', d)

    def evaluate(self, wb):
        """
        これ自体でマッピング結果の部分を読んで綺麗な評価結果を返す処理を作成予定
        Args:
            wb: 評価したいワークブック
        Returns:
            評価のマップ
        """
        sheet_names = wb.sheetnames

        evaluation_dictionary = {1: self.evaluate_ws(wb[sheet_names[5]], 0)}

        marking_criterion = 5
        for sheet_name in sheet_names[6:16]:
            evaluate_dictionary_list = self.evaluate_ws(wb[sheet_name], 0)
            evaluation_dictionary[marking_criterion] = evaluate_dictionary_list
            marking_criterion += 5

        return evaluation_dictionary

    def evaluate_ws(self, ws, index):
        """
        マッピングの評価を返す

        Args:
            ws: 評価したいシート
            index (int): 使用する正解ワークシートのindex
        Returns:
            評価結果のdictionaryのリスト
        """
        sheet_name = "name"
        if index == 0:
            sheet_name = "大分類(13)"
        elif index == 1:
            sheet_name = "中分類(31)"
        elif index == 2:
            sheet_name = "小分類(83)"
        elif index == 3:
            sheet_name = "評価項目抜粋(83)"
        elif index == 4:
            sheet_name = "評価項目(293)"
        correct_wb = self.ex_service.get_correct_wb()
        correct_ws = correct_wb[sheet_name]

        result_dictionary_list = []

        similar_criterion = 0.7
        # 類似文章の閾値で回す
        for column_index in range(0, 6):
            TP = FP = FN = TN = 0

            # スキルで回す
            for row_num in range(1, ws.max_row + 1):
                if ws.cell(row=row_num, column=column_index + 2).value == "○":
                    if ws.cell(row=row_num, column=column_index + 2).value == correct_ws.cell(row=row_num,
                                                                                              column=3).value:
                        TP += 1
                    else:
                        FP += 1
                elif correct_ws.cell(row=row_num, column=3).value == "○":
                    FN += 1
                else:
                    TN += 1

            # 一つのパワーポイントで評価
            if TP + FP != 0:
                precision = TP / (TP + FP)
            else:
                precision = 0
            if TP + FN != 0:
                recall = TP / (TP + FN)
            else:
                recall = 0
            if recall + precision != 0:
                f_measure = 2 * recall * precision / (recall + precision)
            else:
                f_measure = 0
            ws.cell(row=1 + column_index * 2, column=9).value = "TP"
            ws.cell(row=1 + column_index * 2, column=10).value = "FP"
            ws.cell(row=1 + column_index * 2, column=11).value = "FN"
            ws.cell(row=1 + column_index * 2, column=12).value = "TN"
            ws.cell(row=1 + column_index * 2, column=13).value = "precision"
            ws.cell(row=1 + column_index * 2, column=14).value = "recall"
            ws.cell(row=1 + column_index * 2, column=15).value = "f_measure"

            ws.cell(row=2 + column_index * 2, column=9).value = TP
            ws.cell(row=2 + column_index * 2, column=10).value = FP
            ws.cell(row=2 + column_index * 2, column=11).value = FN
            ws.cell(row=2 + column_index * 2, column=12).value = TN
            ws.cell(row=2 + column_index * 2, column=13).value = precision
            ws.cell(row=2 + column_index * 2, column=14).value = recall
            ws.cell(row=2 + column_index * 2, column=15).value = f_measure

            evaluate_dictionary = {
                'similar_criterion': similar_criterion,
                'TP': TP,
                'FP': FP,
                'FN': FN,
                'TN': TN,
                'precision': precision,
                'recall': recall,
                'f_measure': f_measure,
            }
            result_dictionary_list.append(evaluate_dictionary)

            similar_criterion += 0.05
            similar_criterion = round(similar_criterion, 5)
        return result_dictionary_list
