from django.db import models


class ITSSCategory(models.Model):
    """ITSSの大分類をモデル化"""

    class Meta:
        ordering = ['id']

    category = models.CharField('大分類', max_length=255)

    def __str__(self):
        return self.category


class SmartSELecture(models.Model):
    """講義スライドのテーブル"""

    class Meta:
        ordering = ['id']

    name = models.CharField('講義名', max_length=255)
    number = models.IntegerField('授業回数')

    def __str__(self):
        return self.name  # 要修正


class ITSSCategoryLectureByNLP(models.Model):
    """学習済みモデル手法による大分類のマッピング結果"""
    itss_category_id = models.IntegerField('大分類のID')
    lecture_id = models.IntegerField('講義のID')


class ITSSCategoryLectureByML(models.Model):
    """機械学習手法による大分類のマッピング結果"""
    itss_category_id = models.IntegerField('大分類のID')
    lecture_id = models.IntegerField('講義のID')


class Dictionary(models.Model):
    """gensimでいうdictionary、存在する全ての単語のテーブル、その単語を含むlectureも保持"""
    lecture_id = models.IntegerField('講義のID')
    word = models.CharField('単語', max_length=255)


class CorrectMap(models.Model):
    itss_category_id = models.IntegerField('大分類のID')
    lecture_id = models.IntegerField('講義のID')


class UploadFile(models.Model):
    file = models.FileField('アップロードされたファイル')

    def __str__(self):
        return self.file.url
