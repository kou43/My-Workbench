from django.shortcuts import render
from django.views import View
from openpyxl import load_workbook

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
            material_format = mapping_form.cleaned_data['material_format']
            material_type = mapping_form.cleaned_data['material_type']
            selected_material = mapping_form.cleaned_data['selected_material']
            learning_standard_type = mapping_form.cleaned_data['learning_standard_type']
            selected_learning_standard = mapping_form.cleaned_data['selected_learning_standard']
            characterization_method = mapping_form.cleaned_data['characterization_method']
            mapping_method = mapping_form.cleaned_data['mapping_method']
            weighting = mapping_form.cleaned_data['weighting']

            # 教材の呼び出し
            material_list = []
            if material_type == 'select':
                material_name = str(selected_material)
                material_path = ''
                if material_name[-5:] == '.pptx':
                    destination = open('tmp/material/selected_material.pptx', 'wb')
                    material_path = 'tmp/material/selected_material.pptx'
                    for chunk in selected_material.chunks():
                        destination.write(chunk)
                if material_name[-4:] == '.pdf':
                    destination = open('tmp/material/selected_material.pdf', 'wb')
                    material_path = 'tmp/material/selected_material.pdf'
                    for chunk in selected_material.chunks():
                        destination.write(chunk)
                if weighting == 'bold':
                    documents, bold_documents = self.prepro_service.load_material_with_bold(material_path)
                else:
                    documents = self.prepro_service.load_material(material_path)
                    bold_documents = []
                preprocessed_texts = self.prepro_service.preprocess_documents(documents)
                preprocessed_bold_texts = self.prepro_service.preprocess_documents(bold_documents)
                words = [word for text in preprocessed_texts for word in text]
                bold_words = [bold_word for bold_text in preprocessed_bold_texts for bold_word in bold_text]
                material = Material()
                material.department = 'select'
                material.type = material_type
                material.subtitle = material_name
                material.save()
                material_list.append(material)
                for bold_word in bold_words:
                    if bold_word in words:
                        words.remove(bold_word)
                        material_word = MaterialWord()
                        material_word.material_id = material.id
                        material_word.word = bold_word
                        material_word.word_style = 'bold'
                        material_word.save()
                for word in words:
                    material_word = MaterialWord()
                    material_word.material_id = material.id
                    material_word.word = word
                    material_word.save()
            elif material_type == 'smart_se':
                material_list = Material.objects.filter(department='smart_se').order_by('id')
            elif material_type == 'hitachi':
                pass

            # 学習基準の呼び出し
            learning_standard_list = []
            # 現在は縦に一行のエクセルファイルのactiveなwsしか対応していない
            if learning_standard_type == 'select':
                destination = open('tmp/learning_standard/selected_learning_standard.xlsx', 'wb')
                for chunk in selected_learning_standard.chunks():
                    destination.write(chunk)
                learning_standard_path = 'tmp/learning_standard/selected_learning_standard.xlsx'
                learning_standard_wb = load_workbook(learning_standard_path)
                active_ws = learning_standard_wb.active
                # スキルで回す
                for row_num in range(1, active_ws.max_row + 1):
                    learning_standard_list.append(active_ws.cell(row=row_num, column=1).value)
            elif learning_standard_type == 'itss':
                learning_standard_list = ITSS.objects.filter(classification='大分類').order_by('id')
            elif learning_standard_type == 'icd':
                pass

            # 手法の保存
            method = Method()
            method.material_format = material_format
            method.material_type = material_type
            method.selected_material = selected_material
            method.learning_standard_type = learning_standard_type
            method.selected_learning_standard = selected_learning_standard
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
                'material_format': material_format,
                'material_type': material_type,
                'selected_material': selected_material,
                'learning_standard_type': learning_standard_type,
                'selected_learning_standard': selected_learning_standard,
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
