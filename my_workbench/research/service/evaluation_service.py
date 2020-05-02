from openpyxl import load_workbook
from django.shortcuts import render
from django.views import View
from openpyxl import load_workbook
from sklearn.metrics import confusion_matrix

from research.models import ITSSCategoryLectureByML, ITSSCategoryLectureByNLP, CorrectMap
from research.service import material_service, learning_standard_service, preprocessing_service


class EvaluationService:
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

        mate_service = material_service.MaterialService()
        ls_service = learning_standard_service.LearningStandardService()
        prepro_service = preprocessing_service.PreprocessingService()

    def get(self, request):
        wb = load_workbook("tmp/xlsx/on_off_wb.xlsx")
        ws = wb.worksheets[0]
        # evaluation_dictionary = self.evaluate(wb)

        # selected_ml_mapping = ITSSCategoryLectureByML.objects.filter(lecture_id=9)
        # mapped_itss_category_id_list = []
        # for ml_mapping in selected_ml_mapping:
        #     mapped_itss_category_id_list.append(ml_mapping.itss_category_id)
        # self.evaluate_with_database(9, mapped_itss_category_id_list)
        #

        test_lecture_id = [49, 18, 65, 28, 52, 54, 38, 41, 24, 29]

        # 重ね合わせの結果
        mixed_tn_all = mixed_fp_all = mixed_fn_all = mixed_tp_all = 0
        result_dictionary = self.mix_result()
        for key in result_dictionary['mixed_result_dictionary'].keys():
            tn, fp, fn, tp = self.evaluate_with_database(key, result_dictionary['mixed_result_dictionary'][key])
            mixed_tn_all += tn
            mixed_fp_all += fp
            mixed_fn_all += fn
            mixed_tp_all += tp

        # オール0のつじつま合わせ
        for lecture_id in test_lecture_id:
            if not lecture_id in result_dictionary['mixed_result_dictionary'].keys():
                print('オールゼロは{}'.format(lecture_id))
                print('keysは{}'.format(result_dictionary.keys()))
                tmp = [0] * 13
                selected_correct_map = CorrectMap.objects.filter(lecture_id=lecture_id)
                correct_itss_category_id_list = []
                for correct_map in selected_correct_map:
                    correct_itss_category_id_list.append(correct_map.itss_category_id)
                correct_list = [0] * 13
                for index in correct_itss_category_id_list:
                    correct_list[index - 1] = 1
                tn, fp, fn, tp = confusion_matrix(correct_list, tmp).ravel()
                mixed_tn_all += tn
                mixed_fp_all += fp
                mixed_fn_all += fn
                mixed_tp_all += tp

        mixed_precision, mixed_recall, mixed_f_measure = self.calculate_evaluation(mixed_tn_all, mixed_fp_all,
                                                                                   mixed_fn_all, mixed_tp_all)

        # 機械学習の結果
        ml_tn_all = ml_fp_all = ml_fn_all = ml_tp_all = 0
        ml_result = ITSSCategoryLectureByML.objects.all().order_by('id')
        ml_result_dictionary = {}
        for result in ml_result:
            if result.lecture_id in ml_result_dictionary.keys():
                ml_result_dictionary[result.lecture_id].append(result.itss_category_id)
                ml_result_dictionary[result.lecture_id] = list(set(ml_result_dictionary[result.lecture_id]))
            else:
                itss_list = [result.itss_category_id]
                ml_result_dictionary[result.lecture_id] = itss_list
        for key in ml_result_dictionary.keys():
            tn, fp, fn, tp = self.evaluate_with_database(key, ml_result_dictionary[key])
            ml_tn_all += tn
            ml_fp_all += fp
            ml_fn_all += fn
            ml_tp_all += tp
        # オール0のつじつま合わせ
        for lecture_id in test_lecture_id:
            if not lecture_id in ml_result_dictionary.keys():
                tmp = [0] * 13
                selected_correct_map = CorrectMap.objects.filter(lecture_id=lecture_id)
                correct_itss_category_id_list = []
                for correct_map in selected_correct_map:
                    correct_itss_category_id_list.append(correct_map.itss_category_id)
                correct_list = [0] * 13
                for index in correct_itss_category_id_list:
                    correct_list[index - 1] = 1
                tn, fp, fn, tp = confusion_matrix(correct_list, tmp).ravel()
                ml_tn_all += tn
                ml_fp_all += fp
                ml_fn_all += fn
                ml_tp_all += tp

        ml_precision, ml_recall, ml_f_measure = self.calculate_evaluation(ml_tn_all, ml_fp_all, ml_fn_all,
                                                                          ml_tp_all)

        # 分散表現の結果
        embed_tn_all = embed_fp_all = embed_fn_all = embed_tp_all = 0
        embed_result = ITSSCategoryLectureByNLP.objects.all().order_by('id')
        embed_result_dictionary = {}
        for result in embed_result:
            if result.lecture_id in embed_result_dictionary.keys():
                embed_result_dictionary[result.lecture_id].append(result.itss_category_id)
            else:
                itss_list = [result.itss_category_id]
                embed_result_dictionary[result.lecture_id] = itss_list
        for key in embed_result_dictionary.keys():
            tn, fp, fn, tp = self.evaluate_with_database(key, embed_result_dictionary[key])
            embed_tn_all += tn
            embed_fp_all += fp
            embed_fn_all += fn
            embed_tp_all += tp
        # オール0のつじつま合わせ
        for lecture_id in test_lecture_id:
            if not lecture_id in embed_result_dictionary.keys():
                tmp = [0] * 13
                selected_correct_map = CorrectMap.objects.filter(lecture_id=lecture_id)
                correct_itss_category_id_list = []
                for correct_map in selected_correct_map:
                    correct_itss_category_id_list.append(correct_map.itss_category_id)
                correct_list = [0] * 13
                for index in correct_itss_category_id_list:
                    correct_list[index - 1] = 1
                tn, fp, fn, tp = confusion_matrix(correct_list, tmp).ravel()
                embed_tn_all += tn
                embed_fp_all += fp
                embed_fn_all += fn
                embed_tp_all += tp
        embed_precision, embed_recall, embed_f_measure = self.calculate_evaluation(embed_tn_all, embed_fp_all,
                                                                                   embed_fn_all, embed_tp_all)

        d = {
            # 'evaluation_dictionary': evaluation_dictionary,
            'mixed_result_dictionary': result_dictionary['mixed_result_dictionary'],
            'error_result_dictionary': result_dictionary['error_result_dictionary'],
            'mixed_precision': mixed_precision,
            'mixed_recall': mixed_recall,
            'mixed_f_measure': mixed_f_measure,
            'ml_precision': ml_precision,
            'ml_recall': ml_recall,
            'ml_f_measure': ml_f_measure,
            'embed_precision': embed_precision,
            'embed_recall': embed_recall,
            'embed_f_measure': embed_f_measure,
        }

        return render(request, 'research/evaluation.html', d)

    def post(self, request):
        d = {
            'sample': 'hello',
        }

        return render(request, 'research/preprocessing.html', d)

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
        correct_wb = self.ls_service.get_correct_wb()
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

    @staticmethod
    def mix_result():
        results_by_embedding = ITSSCategoryLectureByNLP.objects.all().order_by('id')
        results_by_machine_learning = ITSSCategoryLectureByML.objects.all().order_by('id')

        # これは最終的な結果のdictionary、スライドに対して対応する全てのitssを返す
        mixed_result_dictionary = {}
        error_result_dictionary = {}

        # # ここで先にembeddingのリザルトを代入しておく
        # for result in results_by_embedding:
        #     if result.lecture_id in mixed_result_dictionary.keys():
        #         mixed_result_dictionary[result.lecture_id].append(result.itss_category_id)
        #     else:
        #         itss_list = [result.itss_category_id]
        #         mixed_result_dictionary[result.lecture_id] = itss_list

        # # embeddingのリザルトを元に重ね合わせ(機械学習の結果を追加)するよ
        # for result in results_by_machine_learning:
        #     if result.lecture_id in mixed_result_dictionary.keys():
        #         if result.itss_category_id in mixed_result_dictionary.values():
        #             pass
        #         else:
        #             mixed_result_dictionary[result.lecture_id].append(result.itss_category_id)
        #             mixed_result_dictionary[result.lecture_id] = list(set(mixed_result_dictionary[result.lecture_id]))
        #     else:
        #         print('embeddingの結果の中に存在していないmlの結果があります')
        #         if result.lecture_id in error_result_dictionary.keys():
        #             error_result_dictionary[result.lecture_id].append(result.itss_category_id)
        #             error_result_dictionary[result.lecture_id] = list(set(error_result_dictionary[result.lecture_id]))
        #         else:
        #             itss_list = [result.itss_category_id]
        #             error_result_dictionary[result.lecture_id] = itss_list

        # ここで先にmlのリザルトを代入しておく
        for result in results_by_machine_learning:
            if result.lecture_id in mixed_result_dictionary.keys():
                mixed_result_dictionary[result.lecture_id].append(result.itss_category_id)
            else:
                itss_list = [result.itss_category_id]
                mixed_result_dictionary[result.lecture_id] = itss_list

        # embeddingのリザルトを元に重ね合わせ(機械学習の結果を追加)するよ
        for result in results_by_embedding:
            if result.lecture_id in mixed_result_dictionary.keys():
                if result.itss_category_id in mixed_result_dictionary.values():
                    pass
                else:
                    mixed_result_dictionary[result.lecture_id].append(result.itss_category_id)
                    mixed_result_dictionary[result.lecture_id] = list(
                        set(mixed_result_dictionary[result.lecture_id]))
            else:
                print('embeddingの結果の中に存在していないmlの結果があります')
                if result.lecture_id in error_result_dictionary.keys():
                    error_result_dictionary[result.lecture_id].append(result.itss_category_id)
                    error_result_dictionary[result.lecture_id] = list(
                        set(error_result_dictionary[result.lecture_id]))
                else:
                    itss_list = [result.itss_category_id]
                    error_result_dictionary[result.lecture_id] = itss_list

        d = {
            'mixed_result_dictionary': mixed_result_dictionary,
            'error_result_dictionary': error_result_dictionary,
        }
        return d

    @staticmethod
    def evaluate_with_database(lecture_id, mapped_itss_category_id_list):
        """
        これが全ての評価の大元になるメソッド、スライド１つと、それをマップした大分類のidのリストを渡すことで、データベースにあるcorrect_mapと比較して評価してくれる
        Args:
            lecture_id: マッピングした(評価したい)講義のid
            mapped_itss_category_id_list: その講義について、それをマップした大分類のidのリスト、これをcorrect_mapと比較する
        Returns:
            itssのエクセルで言う1つのcolumnについて評価することになるので、今回は大分類なので、13個のcellについてTPやらFNやらをまとめたdictionary?を返す
        """
        selected_correct_map = CorrectMap.objects.filter(lecture_id=lecture_id)

        correct_itss_category_id_list = []
        for correct_map in selected_correct_map:
            correct_itss_category_id_list.append(correct_map.itss_category_id)
        print(correct_itss_category_id_list)

        tn_all, fp_all, fn_all, tp_all = 0, 0, 0, 0

        predict_list = [0] * 13
        for index in mapped_itss_category_id_list:
            predict_list[index - 1] = 1

        correct_list = [0] * 13
        for index in correct_itss_category_id_list:
            correct_list[index - 1] = 1

        print(correct_list)
        print(predict_list)

        # for predict, target in zip(predict_list, correct_list):
        tn, fp, fn, tp = confusion_matrix(correct_list, predict_list).ravel()
        tn_all += tn
        fp_all += fp
        fn_all += fn
        tp_all += tp

        if tp_all + fp_all != 0:
            precision = tp_all / (tp_all + fp_all)  # precision 打った正解予想のうち当たっている率、正確性
        else:
            precision = 0
        if tp_all + fn_all != 0:
            recall = tp_all / (tp_all + fn_all)  # 本当はマークされるべき部分のうち、実際に指摘できた率、再現性
        else:
            recall = 0
        if recall + precision != 0:
            f_measure = 2 * recall * precision / (recall + precision)  # f値はprecisionとrecallのバランスを表す指標
        else:
            f_measure = 0

        print('tn:{0}, fp:{1}, fn:{2}, tp:{3}'.format(tn_all, fp_all, fn_all, tp_all))
        print('precision:{0}, recall:{1}, f_measure:{2}'.format(precision, recall, f_measure))

        return tn, fp, fn, tp

    @staticmethod
    def calculate_evaluation(tn, fp, fn, tp):
        if tp + fp != 0:
            precision = tp / (tp + fp)  # precision 打った正解予想のうち当たっている率、正確性
        else:
            precision = 0
        if tp + fn != 0:
            recall = tp / (tp + fn)  # 本当はマークされるべき部分のうち、実際に指摘できた率、再現性
        else:
            recall = 0
        if recall + precision != 0:
            f_measure = 2 * recall * precision / (recall + precision)  # f値はprecisionとrecallのバランスを表す指標
        else:
            f_measure = 0

        return precision, recall, f_measure
