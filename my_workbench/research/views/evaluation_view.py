from django.shortcuts import get_object_or_404
from django.shortcuts import render
from django.views import View

from research.forms import EvaluationForm
from research.models import CorrectMap, Evaluation, Mapping
from research.service import preprocessing_service, evaluation_service
from . import views


class EvaluationView(View):
    prepro_service = preprocessing_service.PreprocessingService()
    evalu_service = evaluation_service.EvaluationService()

    def get(self, request, evaluation_id=None):
        if evaluation_id is not None:
            evaluation = get_object_or_404(Evaluation, pk=evaluation_id)
            evaluation.delete()

        evaluation_list = Evaluation.objects.all().order_by('id').reverse()
        evaluation_form = EvaluationForm()

        page_obj = views.paginate_query(request, evaluation_list, 15)

        d = {
            'evaluation_form': evaluation_form,
            'evaluation_list': evaluation_list,
            'page_obj': page_obj,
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
        evaluation_list = Evaluation.objects.all().order_by('id').reverse()
        page_obj = views.paginate_query(request, evaluation_list, 15)
        d = {
            'evaluation_form': evaluation_form,
            'evaluation_list': evaluation_list,
            'mapping_list': mapping_list,
            'correct_map_list': correct_map_list,
            'page_obj': page_obj,
        }

        return render(request, 'research/evaluation.html', d)
