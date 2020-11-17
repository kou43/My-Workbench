from django.db import models


class Material(models.Model):
    """
    Materialのテーブル(スライドもシラバスも組み込みたい)
    """

    class Meta:
        ordering = ['id']

    department = models.CharField('所属', max_length=255)
    type = models.CharField('形式', max_length=255)
    file_type = models.CharField('ファイル形式', max_length=255)
    title = models.CharField('講座名', max_length=255)
    subtitle = models.CharField('表題', max_length=255, null=True, blank=True)
    reference = models.CharField('参照', max_length=255, null=True, blank=True)
    number = models.IntegerField('授業回数', null=True, blank=True)
    note = models.CharField('備考', max_length=255, null=True, blank=True)

    def __str__(self):
        return self.subtitle


class MaterialPage(models.Model):
    """
    教材とページの対応モデル
    """

    class Meta:
        ordering = ['id']

    material_id = models.IntegerField('教材のID')


class MaterialSentence(models.Model):
    """
    ページと文章の対応モデル
    """

    class Meta:
        ordering = ['id']

    material_id = models.IntegerField('教材のID')
    material_page_id = models.IntegerField('ページのID')
    sentence = models.CharField('文章', max_length=255)
    sentence_style = models.CharField('文章のスタイル', max_length=255, null=True, blank=True)


class MaterialWord(models.Model):
    """
    教材ごとに含まれている単語のテーブル
    """

    class Meta:
        ordering = ['id']

    material_id = models.IntegerField('教材のID')
    material_page_id = models.IntegerField('ページのID')
    material_sentence_id = models.IntegerField('文章のID')
    word = models.CharField('単語', max_length=255)
    word_style = models.CharField('単語のスタイル', max_length=255, null=True, blank=True)


class ITSS(models.Model):
    """
    ITSSの全項目をモデル化
    """

    class Meta:
        ordering = ['id']

    classification = models.CharField('分類', max_length=255)
    item = models.CharField('項目', max_length=255)

    def __str__(self):
        return self.item


class Mapping(models.Model):
    """
    マッピング結果のモデル
    """
    material_id = models.IntegerField('教材のID')
    learning_standard_id = models.IntegerField('学習基準のID')
    method_id = models.IntegerField('手法のID')


class Evaluation(models.Model):
    """
    結果を評価する際のモデル
    """
    method_id = models.IntegerField('手法のID')
    tn = models.IntegerField('True Negative')
    fp = models.IntegerField('False Positive')
    fn = models.IntegerField('False Negative')
    tp = models.IntegerField('True Positive')
    precision = models.FloatField('精度')
    recall = models.FloatField('再現率')
    f_measure = models.FloatField('F値')
    last_update_date = models.DateTimeField(blank=True, null=True)


class Method(models.Model):
    """
    マッピングする際の方法に関するモデル
    """
    material_format = models.CharField('教材の形式', max_length=255)
    material_type = models.CharField('マッピング対象', max_length=255)
    selected_material = models.CharField('対象教材(Power Point or PDF)', max_length=255, null=True, blank=True)
    learning_standard_type = models.CharField('学習基準', max_length=255)
    selected_learning_standard = models.CharField('対象学習基準(Excel)', max_length=255, null=True, blank=True)
    mapping_method = models.CharField('マッピング手法', max_length=255)
    characterization_method = models.CharField('特徴化手法', max_length=255)
    weighting = models.CharField('重み付け', max_length=255)
    similarity_threshold = models.FloatField('コサイン類似度の閾値', null=True, blank=True)
    similar_word_threshold = models.FloatField('類似単語数の閾値', null=True, blank=True)
    last_update_date = models.DateTimeField(blank=True, null=True)
    evaluation_id = models.IntegerField('評価のID', blank=True, null=True)


class CorrectMap(models.Model):
    """
    正解マップのモデル
    """
    material_id = models.IntegerField('教材のID')
    learning_standard_id = models.IntegerField('学習基準のID')


class Dictionary(models.Model):
    """
    gensimでいうdictionary、存在する全ての単語のテーブル、その単語を含むlectureも保持
    """
    lecture_id = models.IntegerField('講義のID')
    word = models.CharField('単語', max_length=255)


class ITSSCategoryLectureByNLP(models.Model):
    """
    学習済みモデル手法による大分類のマッピング結果
    """
    itss_category_id = models.IntegerField('大分類のID')
    lecture_id = models.IntegerField('講義のID')


class ITSSCategoryLectureByML(models.Model):
    """
    機械学習手法による大分類のマッピング結果
    """
    itss_category_id = models.IntegerField('大分類のID')
    lecture_id = models.IntegerField('講義のID')
