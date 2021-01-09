from django.shortcuts import render
from django.views import View
from django.utils import timezone

from ..models import Evaluation, Method


class SummaryView(View):

    @staticmethod
    def get(request):
        """
        実験結果のまとめ
        Args:
            request: リクエストオブジェクト

        Returns:
            render
        """

        class Summary:
            date = timezone.now()
            evaluation_id = 0
            method_id = 0
            precision = 0.0
            recall = 0.0
            f_measure = 0.0
            material_type = ''
            learning_standard_type = ''
            mapping_method = ''
            characterization_method = ''

        evaluation_list = Evaluation.objects.all().order_by('id')

        summary_list = []
        for evaluation in evaluation_list:
            method = Method.objects.filter(id=evaluation.method_id)

            summary = Summary()
            summary.date = evaluation.date
            summary.evaluation_id = evaluation.id
            summary.method_id = evaluation.method_id
            summary.precision = evaluation.precision
            summary.recall = evaluation.recall
            summary.f_measure = evaluation.f_measure
            summary.material_type = method[0].material_type
            summary.learning_standard_type = method[0].learning_standard_type
            summary.mapping_method = method[0].mapping_method
            summary.characterization_method = method[0].characterization_method

            summary_list.append(summary)

        d = {
            'summary_list': summary_list
        }
        return render(request, 'research/summary_list.html', d)

    def post(self, request):
        pass
