from django.db import models


class Material(models.Model):
    """
    Materialのテーブル(スライドもシラバスも組み込みたい)
    """

    class Meta:
        ordering = ['id']

    department = models.CharField('所属', max_length=255)
    type = models.CharField('形式', max_length=255)
    title = models.CharField('講座名', max_length=255)
    subtitle = models.CharField('表題', max_length=255, null=True, blank=True)
    number = models.IntegerField('授業回数', null=True, blank=True)

    def __str__(self):
        return self.subtitle


class MaterialWord(models.Model):
    """
    教材ごとに含まれている単語のテーブル
    """

    class Meta:
        ordering = ['id']

    material_id = models.IntegerField('教材のID')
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
