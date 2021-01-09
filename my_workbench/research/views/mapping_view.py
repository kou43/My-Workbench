from django.shortcuts import render
from django.views import View
from openpyxl import load_workbook
from django.utils import timezone

from research.service import characterization_service
from research.service import preprocessing_service, mapping_service
from ..forms import MappingForm
from ..models import Material, ITSS, MaterialWord, Method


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
        マッピングフォームを受け取った際の処理、主にデータベースとサービスを扱う

        Args:
            request: リクエストオブジェクト

        Returns:
            render
        """
        mapping_form = MappingForm(request.POST, request.FILES or None)
        if mapping_form.is_valid():
            material_type = mapping_form.cleaned_data['material_type']
            learning_standard_type = mapping_form.cleaned_data['learning_standard_type']
            characterization_method = mapping_form.cleaned_data['characterization_method']
            mapping_method = mapping_form.cleaned_data['mapping_method']
            weighting = mapping_form.cleaned_data['weighting']

            # 教材の呼び出し
            material_list = []
            if material_type == 'smart_se_slide' or material_type == 'smart_se_syllabus':
                material_list = Material.objects.filter(department='smart_se').order_by('id')
            elif material_type == 'hitachi':
                pass

            # 現在は縦に一行のエクセルファイルのactiveなwsしか対応していない
            if learning_standard_type == 'itss_category':
                learning_standard_list = ITSS.objects.filter(classification='大分類').order_by('id')
            elif learning_standard_type == 'itss_sub_category':
                learning_standard_list = ITSS.objects.filter(classification='中分類').order_by('id')
            elif learning_standard_type == 'icd':
                pass

            # 手法の保存
            method = Method()
            method.date = timezone.now()
            method.material_type = material_type
            method.learning_standard_type = learning_standard_type
            method.mapping_method = mapping_method
            method.characterization_method = characterization_method
            method.weighting = weighting
            method.save()

            # マッピングの実行
            print('start mapping')

            result_dictionary = self.map_service.map(material_list, learning_standard_list, method)

            print('mapping done')
            print('result_dictionary: ', result_dictionary)

            mapping_dictionary = {
                'form': mapping_form,
                'material_type': material_type,
                'learning_standard_type': learning_standard_type,
                'characterization_method': characterization_method,
                'mapping_method': mapping_method,
                'weighting': weighting,
                'result_dictionary': result_dictionary,
                'method_id': method.id,
            }

            return render(request, 'research/mapping.html', mapping_dictionary)

        else:
            d = {
                'form': mapping_form,
            }
            return render(request, 'research/mapping.html', d)
