from django import forms
from django.forms import ModelForm

from sample.models import Book


class EmbeddingForm(forms.Form):
    mapping_file = forms.FileField(
        label='マッピング対象',
    )

    mapping_way = forms.ChoiceField(
        label='マッピング方法',
        widget=forms.RadioSelect,
        choices=(
            ('way_1', '方法1'),
            ('way_2', '方法2')
        ),
        required=True,
    )
