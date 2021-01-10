import pickle

from django.utils import timezone
from sklearn.metrics import confusion_matrix

from research.models import ITSSCategoryLectureByML, ITSSCategoryLectureByNLP, CorrectMap, Evaluation, Mapping, LearningStandard, \
    Method, Material


class EvaluationService:
    """
    評価に関する操作を行う
    """

    def evaluate(self, method_id):
        """
        evaluationテーブルを作成する

        Args:
            method_id: 手法のID

        Returns:
            evaluationのモデル
        """

        # mapping_list = Mapping.objects.filter(method_id=method_id).order_by('id')
        # material_id_set = {mapping.material_id for mapping in mapping_list}
        method = Method.objects.filter(id=method_id).order_by('id')

        tn_all, fp_all, fn_all, tp_all = 0, 0, 0, 0

        if method[0].material_type.startswith('smart_se') and method[0].mapping_method == 'random_forest':
            f = open('research/static/data/numerical_value/learned_material_id_bow_list.txt', 'rb')
            learned_material_id_bow_list = pickle.load(f)
            material_list = Material.objects.all().order_by('id')
            material_list = [material for material in material_list if
                             material.id not in learned_material_id_bow_list]
            itss_list = LearningStandard.objects.filter(classification='category').order_by('id')
            # マッピング対象の教材で全て回す。その度に正解のリストも作成する。そして１つ１つの教材について、自動マッピング結果が存在するか確認する。
            # このループ1回で13のカウントを行う必要がある
            for smart_se in material_list:
                tn, fp, fn, tp = 0, 0, 0, 0
                correct_map_list = CorrectMap.objects.filter(material_id=smart_se.id).order_by('id')
                correct_learning_standard_list = [correct_map.learning_standard_id for correct_map in correct_map_list]

                mapping_list = Mapping.objects.filter(material_id=smart_se.id, method_id=method_id).order_by('id')
                for mapping in mapping_list:
                    if mapping.learning_standard_id in correct_learning_standard_list:
                        tp += 1
                        correct_learning_standard_list.remove(mapping.learning_standard_id)
                    else:
                        fp += 1
                # 次に、正解データの残りが存在すれば、FNとしてカウントできる
                fn += len(correct_learning_standard_list)
                # 最後に、ITSS全ての個数からTP, FP, FNを引いてTNを出す(この処理は要修正)
                tn += len(itss_list) - tp - fp - fn
                tn_all += tn
                fp_all += fp
                fn_all += fn
                tp_all += tp

        elif method[0].material_type.startswith('smart_se') and method[0].learning_standard_type == 'itss_category':
            smart_se_list = Material.objects.filter(department='smart_se').order_by('id')
            itss_list = LearningStandard.objects.filter(classification='category').order_by('id')
            # マッピング対象の教材で全て回す。その度に正解のリストも作成する。そして１つ１つの教材について、自動マッピング結果が存在するか確認する。
            # このループ1回で13のカウントを行う必要がある
            for smart_se in smart_se_list:
                tn, fp, fn, tp = 0, 0, 0, 0
                correct_map_list = CorrectMap.objects.filter(material_id=smart_se.id).order_by('id')
                correct_learning_standard_list = [correct_map.learning_standard_id for correct_map in correct_map_list]

                mapping_list = Mapping.objects.filter(material_id=smart_se.id, method_id=method_id).order_by('id')
                for mapping in mapping_list:
                    if mapping.learning_standard_id in correct_learning_standard_list:
                        tp += 1
                        correct_learning_standard_list.remove(mapping.learning_standard_id)
                    else:
                        fp += 1
                # 次に、正解データの残りが存在すれば、FNとしてカウントできる
                fn += len(correct_learning_standard_list)
                # 最後に、ITSS全ての個数からTP, FP, FNを引いてTNを出す(この処理は要修正)
                tn += len(itss_list) - tp - fp - fn
                tn_all += tn
                fp_all += fp
                fn_all += fn
                tp_all += tp

        # for mapping in mapping_list:
        #     correct_map_list = CorrectMap.objects.filter(material_id=mapping.material_id).order_by('id')
        #     correct_learning_standard_list = [correct_map.learning_standard_id for correct_map in correct_map_list]
        #     # はじめに、マッピング結果を元にループを回して、それが正解データと一致すればTP、しなければFPとしてカウント
        #     if mapping.learning_standard_id in correct_learning_standard_list:
        #         tp += 1
        #         correct_learning_standard_list.remove(mapping.learning_standard_id)
        #     else:
        #         fp += 1
        #     # 次に、正解データの残りが存在すれば、FNとしてカウントできる
        #     fn += len(correct_learning_standard_list)
        #     # 最後に、ITSS全ての個数からTP, FP, FNを引いてTNを出す(この処理は要修正)
        # itss_list = ITSS.objects.all().order_by('id')
        # tn = len(itss_list) * len(material_id_set) - tp - fp - fn

        evaluation = Evaluation()
        evaluation.date = timezone.now()
        evaluation.method_id = method_id
        precision, recall, f_measure = self.calculate_evaluation(tn_all, fp_all, fn_all, tp_all)
        evaluation.tn = tn_all
        evaluation.fp = fp_all
        evaluation.fn = fn_all
        evaluation.tp = tp_all
        evaluation.precision = precision
        evaluation.recall = recall
        evaluation.f_measure = f_measure
        evaluation.save()
        return evaluation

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
        correct_wb = self.prepro_service.get_correct_wb()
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
        """
        結果の重ね合わせ
        """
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
        """
        精度、再現性、F値を計算する
        Args:
            tn: true negative
            fp: false positive
            fn: false negative
            tp: true positive

        Returns:
            precision, recall, f_measure
        """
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
