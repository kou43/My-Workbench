from django import forms
from django.forms import ModelForm

from research.models import ITSSCategoryLectureByML, ITSSCategoryLectureByNLP
from research.models import Dictionary

from .models import UploadFile


class EmbeddingForm(forms.Form):
    mapping_file = forms.FileField(
        label='マッピング対象',
    )

    power_point_processing = forms.ChoiceField(
        label='パワーポイントの言語処理',
        widget=forms.RadioSelect,
        initial='way_1',
        choices=(
            ('way_1', '方法1'),
            ('way_2', '方法2')
        ),
    )

    excel_processing = forms.ChoiceField(
        label='エクセルの言語処理',
        widget=forms.RadioSelect,
        initial='way_1',
        choices=(
            ('way_1', '方法1'),
            ('way_2', '方法2')
        ),
    )

    itss_processing = forms.ChoiceField(
        label='ITSSの処理',
        widget=forms.RadioSelect,
        initial='way_1',
        choices=(
            ('way_1', '方法1'),
            ('way_2', '方法2')
        ),
    )


class MlMappingForm(ModelForm):
    """手動マッピングのフォーム"""

    class Meta:
        model = ITSSCategoryLectureByML
        fields = ('lecture_id', 'itss_category_id',)


class EmbedMappingForm(ModelForm):
    """手動マッピングのフォーム"""

    class Meta:
        model = ITSSCategoryLectureByNLP
        fields = ('lecture_id', 'itss_category_id',)


class NewMappingForm(forms.Form):
    lecture_id = forms.IntegerField
    itss_caetgory_id = forms.IntegerField


class DictionaryForm(ModelForm):
    """データベースにdictionaryを作成するためのフォーム"""

    class Meta:
        model = Dictionary
        fields = ('lecture_id', 'word',)

    def __init__(self, *args, **kwargs):
        super(ModelForm, self).__init__(*args, **kwargs)
        self.fields['lecture_id'].required = False


# class SingleUploadModelForm(forms.ModelForm):
#     class Meta:
#         model = UploadFile
#         field = '__all__'
