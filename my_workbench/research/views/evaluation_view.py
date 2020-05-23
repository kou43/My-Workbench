from django.shortcuts import render
from django.views import View
from openpyxl import load_workbook
from sklearn.metrics import confusion_matrix

from research.forms import EvaluationForm
from research.models import ITSSCategoryLectureByML, ITSSCategoryLectureByNLP, CorrectMap, Evaluation, Mapping
from research.service import preprocessing_service, evaluation_service


class EvaluationView(View):
    prepro_service = preprocessing_service.PreprocessingService()
    evalu_service = evaluation_service.EvaluationService()

    def get(self, request):
        # wb = load_workbook("tmp/xlsx/on_off_wb.xlsx")
        # ws = wb.worksheets[0]
        # # evaluation_dictionary = self.evaluate(wb)
        #
        # # selected_ml_mapping = ITSSCategoryLectureByML.objects.filter(lecture_id=9)
        # # mapped_itss_category_id_list = []
        # # for ml_mapping in selected_ml_mapping:
        # #     mapped_itss_category_id_list.append(ml_mapping.itss_category_id)
        # # self.evaluate_with_database(9, mapped_itss_category_id_list)
        # #
        #
        # test_lecture_id = [49, 18, 65, 28, 52, 54, 38, 41, 24, 29]
        #
        # # 重ね合わせの結果
        # mixed_tn_all = mixed_fp_all = mixed_fn_all = mixed_tp_all = 0
        # result_dictionary = self.mix_result()
        # for key in result_dictionary['mixed_result_dictionary'].keys():
        #     tn, fp, fn, tp = self.evaluate_with_database(key, result_dictionary['mixed_result_dictionary'][key])
        #     mixed_tn_all += tn
        #     mixed_fp_all += fp
        #     mixed_fn_all += fn
        #     mixed_tp_all += tp
        #
        # # オール0のつじつま合わせ
        # for lecture_id in test_lecture_id:
        #     if not lecture_id in result_dictionary['mixed_result_dictionary'].keys():
        #         print('オールゼロは{}'.format(lecture_id))
        #         print('keysは{}'.format(result_dictionary.keys()))
        #         tmp = [0] * 13
        #         selected_correct_map = CorrectMap.objects.filter(lecture_id=lecture_id)
        #         correct_itss_category_id_list = []
        #         for correct_map in selected_correct_map:
        #             correct_itss_category_id_list.append(correct_map.itss_category_id)
        #         correct_list = [0] * 13
        #         for index in correct_itss_category_id_list:
        #             correct_list[index - 1] = 1
        #         tn, fp, fn, tp = confusion_matrix(correct_list, tmp).ravel()
        #         mixed_tn_all += tn
        #         mixed_fp_all += fp
        #         mixed_fn_all += fn
        #         mixed_tp_all += tp
        #
        # mixed_precision, mixed_recall, mixed_f_measure = self.calculate_evaluation(mixed_tn_all, mixed_fp_all,
        #                                                                            mixed_fn_all, mixed_tp_all)
        #
        # # 機械学習の結果
        # ml_tn_all = ml_fp_all = ml_fn_all = ml_tp_all = 0
        # ml_result = ITSSCategoryLectureByML.objects.all().order_by('id')
        # ml_result_dictionary = {}
        # for result in ml_result:
        #     if result.lecture_id in ml_result_dictionary.keys():
        #         ml_result_dictionary[result.lecture_id].append(result.itss_category_id)
        #         ml_result_dictionary[result.lecture_id] = list(set(ml_result_dictionary[result.lecture_id]))
        #     else:
        #         itss_list = [result.itss_category_id]
        #         ml_result_dictionary[result.lecture_id] = itss_list
        # for key in ml_result_dictionary.keys():
        #     tn, fp, fn, tp = self.evaluate_with_database(key, ml_result_dictionary[key])
        #     ml_tn_all += tn
        #     ml_fp_all += fp
        #     ml_fn_all += fn
        #     ml_tp_all += tp
        # # オール0のつじつま合わせ
        # for lecture_id in test_lecture_id:
        #     if not lecture_id in ml_result_dictionary.keys():
        #         tmp = [0] * 13
        #         selected_correct_map = CorrectMap.objects.filter(lecture_id=lecture_id)
        #         correct_itss_category_id_list = []
        #         for correct_map in selected_correct_map:
        #             correct_itss_category_id_list.append(correct_map.itss_category_id)
        #         correct_list = [0] * 13
        #         for index in correct_itss_category_id_list:
        #             correct_list[index - 1] = 1
        #         tn, fp, fn, tp = confusion_matrix(correct_list, tmp).ravel()
        #         ml_tn_all += tn
        #         ml_fp_all += fp
        #         ml_fn_all += fn
        #         ml_tp_all += tp
        #
        # ml_precision, ml_recall, ml_f_measure = self.calculate_evaluation(ml_tn_all, ml_fp_all, ml_fn_all, ml_tp_all)
        #
        # # 分散表現の結果
        # embed_tn_all = embed_fp_all = embed_fn_all = embed_tp_all = 0
        # embed_result = ITSSCategoryLectureByNLP.objects.all().order_by('id')
        # embed_result_dictionary = {}
        # for result in embed_result:
        #     if result.lecture_id in embed_result_dictionary.keys():
        #         embed_result_dictionary[result.lecture_id].append(result.itss_category_id)
        #     else:
        #         itss_list = [result.itss_category_id]
        #         embed_result_dictionary[result.lecture_id] = itss_list
        # for key in embed_result_dictionary.keys():
        #     tn, fp, fn, tp = self.evaluate_with_database(key, embed_result_dictionary[key])
        #     embed_tn_all += tn
        #     embed_fp_all += fp
        #     embed_fn_all += fn
        #     embed_tp_all += tp
        # # オール0のつじつま合わせ
        # for lecture_id in test_lecture_id:
        #     if not lecture_id in embed_result_dictionary.keys():
        #         tmp = [0] * 13
        #         selected_correct_map = CorrectMap.objects.filter(lecture_id=lecture_id)
        #         correct_itss_category_id_list = []
        #         for correct_map in selected_correct_map:
        #             correct_itss_category_id_list.append(correct_map.itss_category_id)
        #         correct_list = [0] * 13
        #         for index in correct_itss_category_id_list:
        #             correct_list[index - 1] = 1
        #         tn, fp, fn, tp = confusion_matrix(correct_list, tmp).ravel()
        #         embed_tn_all += tn
        #         embed_fp_all += fp
        #         embed_fn_all += fn
        #         embed_tp_all += tp
        # embed_precision, embed_recall, embed_f_measure = self.calculate_evaluation(embed_tn_all, embed_fp_all,
        #                                                                            embed_fn_all, embed_tp_all)
        #
        # d = {
        #     # 'evaluation_dictionary': evaluation_dictionary,
        #     'mixed_result_dictionary': result_dictionary['mixed_result_dictionary'],
        #     'error_result_dictionary': result_dictionary['error_result_dictionary'],
        #     'mixed_precision': mixed_precision,
        #     'mixed_recall': mixed_recall,
        #     'mixed_f_measure': mixed_f_measure,
        #     'ml_precision': ml_precision,
        #     'ml_recall': ml_recall,
        #     'ml_f_measure': ml_f_measure,
        #     'embed_precision': embed_precision,
        #     'embed_recall': embed_recall,
        #     'embed_f_measure': embed_f_measure,
        # }
        evaluation_list = Evaluation.objects.all().order_by('id')
        evaluation_form = EvaluationForm()
        d = {
            'evaluation_form': evaluation_form,
            'evaluation_list': evaluation_list
        }

        return render(request, 'research/evaluation.html', d)

    def post(self, request):

        mapping_list = []
        correct_map_list = []
        if request.POST.get('del_all'):
            evaluation_list = Evaluation.objects.all().order_by('id')
            for evaluation in evaluation_list:
                evaluation.delete()

        if request.POST.get('method_id'):
            self.evalu_service.evaluate(method_id=request.POST.get('method_id'))
            mapping_list = Mapping.objects.filter(method_id=request.POST.get('method_id')).order_by('id')
            material_id_set = {mapping.material_id for mapping in mapping_list}
            correct_map_list = [CorrectMap.objects.filter(material_id=selected_material_id).order_by('id') for
                                selected_material_id in
                                sorted(material_id_set)]

        else:
            pass

        evaluation_form = EvaluationForm()
        evaluation_list = Evaluation.objects.all().order_by('id')
        d = {
            'evaluation_form': evaluation_form,
            'evaluation_list': evaluation_list,
            'mapping_list': mapping_list,
            'correct_map_list': correct_map_list,
        }

        return render(request, 'research/evaluation.html', d)
