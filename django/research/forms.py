from django import forms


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
        required=True,
    )

    excel_processing = forms.ChoiceField(
        label='エクセルの言語処理',
        widget=forms.RadioSelect,
        initial='way_1',
        choices=(
            ('way_1', '方法1'),
            ('way_2', '方法2')
        ),
        required=True,
    )

    itss_processing = forms.ChoiceField(
        label='ITSSの処理',
        widget=forms.RadioSelect,
        initial='way_1',
        choices=(
            ('way_1', '方法1'),
            ('way_2', '方法2')
        ),
        required=True,
    )
