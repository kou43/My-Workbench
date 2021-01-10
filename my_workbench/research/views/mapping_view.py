import time

from django.shortcuts import render
from django.utils import timezone
from django.views import View

from research.service import characterization_service
from research.service import preprocessing_service, mapping_service
from ..forms import MappingForm
from ..models import Material, LearningStandard, Method


class MappingView(View):
    prepro_service = preprocessing_service.PreprocessingService()
    char_service = characterization_service.CharacterizationService()
    map_service = mapping_service.MappingService()

    @staticmethod
    def get(request):
        """
        マッピングフォームの表示

        Args:
            request: リクエストオブジェクト

        Returns:
            render
        """
        mapping_form = MappingForm(request.GET or None)
        d = {
            'form': mapping_form,
        }
        return render(request, 'research/mapping.html', d)

    def post(self, request):
        """
        マッピングフォームにしたがって、指定のファイルを呼び出し、マッピングを実行する

        Args:
            request: リクエストオブジェクト

        Returns:
            render
        """
        mapping_form = MappingForm(request.POST, request.FILES or None)
        if mapping_form.is_valid():
            # フォームからの読み取り
            material_type = mapping_form.cleaned_data['material_type']
            learning_standard_type = mapping_form.cleaned_data['learning_standard_type']
            characterization_method = mapping_form.cleaned_data['characterization_method']
            mapping_method = mapping_form.cleaned_data['mapping_method']
            weighting = mapping_form.cleaned_data['weighting']

            # 教材の呼び出し
            material_list = []
            if material_type == 'smart_se_slide':
                material_list = Material.objects.filter(department='smart_se', type="slide").order_by('id')
            elif material_type == 'smart_se_syllabus':
                material_list = Material.objects.filter(department='smart_se', type="syllabus").order_by('id')
            elif material_type == 'hitachi':
                material_list = Material.objects.filter(department="hitachi").order_by('id')

            # 学習基準の呼び出し
            learning_standard_list = []
            if learning_standard_type == 'itss_category':
                learning_standard_list = LearningStandard.objects.filter(classification='category').order_by('id')
            elif learning_standard_type == 'itss_sub_category':
                learning_standard_list = LearningStandard.objects.filter(classification='sub_category').order_by('id')
            elif learning_standard_type == 'icd':
                learning_standard_list = LearningStandard.objects.filter(department="hitachi").order_by('id')

            # 手法の保存
            method = Method()
            method.date = timezone.now()
            method.material_type = material_type
            method.learning_standard_type = learning_standard_type
            method.mapping_method = mapping_method
            method.characterization_method = characterization_method
            method.weighting = weighting
            method.save()

            print(material_list, learning_standard_list)

            # マッピングの実行
            print('start mapping')
            start_time = time.time()

            result_dictionary, evaluation = self.map_service.map(material_list, learning_standard_list, method)

            print('mapping done')
            end_time = time.time()
            processing_time = end_time - start_time

            mapping_dictionary = {
                'form': mapping_form,
                'processing_time': processing_time,
                'method': method,
                'result_dictionary': result_dictionary,
                'evaluation': evaluation,
            }

            return render(request, 'research/mapping.html', mapping_dictionary)

        else:
            d = {
                'form': mapping_form,
            }
            return render(request, 'research/mapping.html', d)
