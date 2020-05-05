from django.db import models


class SmartSE(models.Model):
    """Smart SEのテーブル(スライドもシラバスも組み込みたい)(現在は講義を一意に特定できることが大事)"""

    class Meta:
        ordering = ['id']

    title = models.CharField('講座名', max_length=255)
    subtitle = models.CharField('表題', max_length=255, null=True, blank=True)
    number = models.IntegerField('授業回数', null=True, blank=True)

    def __str__(self):
        return self.title


class SmartSEWord(models.Model):
    """Smart SEの教材ごとに含まれている単語のテーブル"""

    class Meta:
        ordering = ['id']

    smart_se_id = models.IntegerField('Smart SEのID')
    word = models.CharField('単語', max_length=255)


class ITSS(models.Model):
    """ITSSの全項目をモデル化"""

    class Meta:
        ordering = ['id']

    classification = models.CharField('分類', max_length=255)
    item = models.CharField('項目', max_length=255)

    def __str__(self):
        return self.item


class Mapping(models.Model):
    material_id = models.IntegerField('教材のID')
    learning_standard_id = models.IntegerField('学習基準のID')


class CorrectMap(models.Model):
    itss_category_id = models.IntegerField('大分類のID')
    lecture_id = models.IntegerField('講義のID')


class Dictionary(models.Model):
    """gensimでいうdictionary、存在する全ての単語のテーブル、その単語を含むlectureも保持"""
    lecture_id = models.IntegerField('講義のID')
    word = models.CharField('単語', max_length=255)


class ITSSCategoryLectureByNLP(models.Model):
    """学習済みモデル手法による大分類のマッピング結果"""
    itss_category_id = models.IntegerField('大分類のID')
    lecture_id = models.IntegerField('講義のID')


class ITSSCategoryLectureByML(models.Model):
    """機械学習手法による大分類のマッピング結果"""
    itss_category_id = models.IntegerField('大分類のID')
    lecture_id = models.IntegerField('講義のID')
