from django import forms
from django.forms import ModelForm

from research.models import Dictionary
from research.models import ITSSCategoryLectureByML, ITSSCategoryLectureByNLP, Mapping, MaterialWord


class MappingForm(forms.Form):
    """
    マッピングを行う際のフォーム
    """
    material_type = forms.ChoiceField(
        label='マッピング対象',
        widget=forms.Select,
        initial='smart_se',
        choices=(
            ('smart_se_slide', 'Smart SE スライド'),
            ('smart_se_syllabus', 'Smart SE シラバス'),
            ('hitachi_syllabus', '日立研修 シラバス'),
        ),
    )

    learning_standard_type = forms.ChoiceField(
        label='学習基準',
        widget=forms.Select,
        initial='itss',
        choices=(
            ('itss_category', 'ITSS+(大分類)'),
            ('itss_sub_category', 'ITSS+(中分類)'),
            ('icd', 'iCD'),
        ),
    )

    mapping_method = forms.ChoiceField(
        label='マッピング手法',
        widget=forms.Select,
        initial='cosine_average',
        choices=(
            ('cosine_word', 'コサイン類似度(全単語)'),
            ('cosine_average', 'コサイン類似度(平均)'),
            ('random_forest', 'ランダムフォレスト'),
        )
    )

    characterization_method = forms.ChoiceField(
        label='特徴化手法',
        widget=forms.Select,
        initial='embedding_learned',
        choices=(
            ('bow', 'BoW'),
            ('tf_idf', 'TF-IDF'),
            ('embedding_learned', '分散表現(既存)'),
            ('embedding_make', '分散表現(自作)'),
            ('embedding_append', '分散表現(既存+自作)')
        )
    )

    weighting = forms.ChoiceField(
        label='重み付け',
        widget=forms.Select,
        required=False,
        initial='',
        choices={
            ('', 'なし'),
            ('bold', '太字'),
        }
    )


class MaterialWordForm(ModelForm):
    """
    Smrat SE Word編集用のフォーム
    """

    class Meta:
        model = MaterialWord
        fields = ('material_id', 'word')


class MaterialWordSearchForm(ModelForm):
    """
    教材の単語を検索するフォーム
    """

    class Meta:
        model = MaterialWord
        fields = ('material_id',)


class MappingEditForm(ModelForm):
    """
    マッピング結果の編集フォーム
    """

    class Meta:
        model = Mapping
        fields = ('material_id', 'learning_standard_id',)


class MachineLearningForm(forms.Form):
    """
    機械学習に関するフォーム
    """
    model_kind = forms.ChoiceField(
        label='作成するモデル',
        widget=forms.Select,
        initial='bow',
        choices={
            ('bow', 'BoW'),
            ('tf_idf', 'TF-IDF'),
            ('embedding_learned', '分散表現(学習済み)'),
            ('embedding_make', '分散表現(その場で作成)'),
            ('embedding_append', '分散表現(学習済みに追加)')
        }
    )

    weighting = forms.ChoiceField(
        label='重み付け',
        widget=forms.Select,
        initial='none',
        choices={
            ('none', 'なし'),
            ('bold', '太字を強調(現在pptxのみ)')
        }
    )


class EvaluationForm(forms.Form):
    """
    評価に関するフォーム
    """
    method_id = forms.IntegerField(
        label='手法のID',
    )


class DictionaryForm(ModelForm):
    """
    データベースにdictionaryを作成するためのフォーム
    """

    class Meta:
        model = Dictionary
        fields = ('lecture_id', 'word')

    def __init__(self, *args, **kwargs):
        super(ModelForm, self).__init__(*args, **kwargs)
        self.fields['lecture_id'].required = False
