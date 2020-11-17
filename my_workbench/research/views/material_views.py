import os
import ssl
from io import StringIO
from urllib import request as re

from bs4 import BeautifulSoup
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db import models
from django.shortcuts import render, redirect
from openpyxl import load_workbook
from pdfminer.converter import TextConverter
from pdfminer.layout import LAParams
from pdfminer.pdfinterp import PDFResourceManager, PDFPageInterpreter
from pdfminer.pdfpage import PDFPage
from pptx import Presentation

from research.models import Material, MaterialPage, MaterialSentence, MaterialWord, ITSS, CorrectMap
from research.service import preprocessing_service
from ..service.preprocessing_service import PreprocessingService


# # 教材に関するもの
def material_list(request):
    """
    教材のリストを表示する

    Args:
        request: リクエストオブジェクト

    Returns:
        render
    """
    material_list = Material.objects.all().order_by('id')
    page_obj = paginate_query(request, material_list, 10)
    d = {
        'material_list': material_list,
        'page_obj': page_obj,
    }
    return render(request, 'research/material_list.html', d)


def material_del_all(request):
    """
    教材を全て削除する

    Args:
        request: リクエストオブジェクト

    Returns:
        redirect
    """
    material_list = Material.objects.all().order_by('id')
    for material in material_list:
        material.delete()
    return redirect('research:material_list')


# Make関係
def smart_se_make(request):
    """
    Smart SEの教材をテーブルに保存

    Args:
        request: リクエストオブジェクト

    Returns:
        redirect
    """
    for i in range(4, 20):
        if i != 5 and i != 11:
            file_list = os.listdir('research/static/data/material/slide/smart_se/K{}'.format(i))
            arranged_file_list = [file for file in file_list if
                                  os.path.splitext(file)[1] == '.pptx' or os.path.splitext(file)[1] == '.pdf']
            arranged_file_list.sort()
            for file_index, file in enumerate(arranged_file_list):
                material = Material()
                material.department = 'smart_se'
                material.type = 'slide'
                material.file_type = os.path.splitext(file)[1].lstrip('.')
                material.title = 'K{}'.format(i)
                material.subtitle = file
                material.number = file_index + 1
                material.save()
    return redirect('research:material_list')


def smart_se_word_make(request):
    """
    Smart SEに含まれる単語をテーブルに保存

    Args:
        request: リクエストオブジェクト

    Returns:
        redirect
    """
    prepro_service = PreprocessingService()
    material_list = Material.objects.filter(department='smart_se').order_by('id')
    for index, material in enumerate(material_list):
        print('smart se: {0}/{1}'.format(index + 1, len(material_list)))
        documents, bold_documents = prepro_service.load_material_with_bold(
            'research/static/data/material/slide/smart_se/{0}/{1}'.format(material.title, material.subtitle))
        texts = prepro_service.preprocess_documents(documents)
        bold_texts = prepro_service.preprocess_documents(bold_documents)
        words = [word for text in texts for word in text]
        bold_words = [bold_word for bold_text in bold_texts for bold_word in bold_text]
        for bold_word in bold_words:
            print(bold_word)
            if bold_word in words:
                print('入っている(必ず表示)')
                words.remove(bold_word)
                smart_se_word = MaterialWord()
                smart_se_word.material_id = material.id
                smart_se_word.word = bold_word
                smart_se_word.word_style = 'bold'
                smart_se_word.save()
        for word in words:
            smart_se_word = MaterialWord()
            smart_se_word.material_id = material.id
            smart_se_word.word = word
            smart_se_word.save()

    return redirect('research:material_word_list')


def make_smart_se_slide_table(request):
    """
    Smart SEのスライドをデータベースに格納する処理のまとめ

    Args:
        request: リクエストオブジェクト
    """
    prepro_service = preprocessing_service.PreprocessingService()

    for i in range(4, 20):
        if i != 5 and i != 11:
            file_path = 'research/static/data/material/slide/smart_se/K{}'.format(i)
            file_list = os.listdir(file_path)
            arranged_file_list = [file for file in file_list if
                                  os.path.splitext(file)[1] == '.pptx' or os.path.splitext(file)[1] == '.pdf']
            arranged_file_list.sort()
            for file_index, file in enumerate(arranged_file_list):
                material = Material()
                material.department = 'smart_se'
                material.type = 'slide'
                material.file_type = os.path.splitext(file)[1].lstrip('.')
                material.title = 'K{}'.format(i)
                material.subtitle = file
                material.number = file_index + 1
                material.save()

                if file[-5:] == '.pptx':
                    prs = Presentation(file_path + '/' + file)
                    for slide in prs.slides:
                        material_page = MaterialPage()
                        material_page.material_id = material.id
                        material_page.save()

                        for shape in slide.shapes:
                            if not shape.has_text_frame:
                                continue
                            text_frame = shape.text_frame
                            if not text_frame.text:
                                continue
                            text_frame_text = text_frame.text
                            material_sentence = MaterialSentence()
                            material_sentence.material_id = material.id
                            material_sentence.material_page_id = material_page.id
                            material_sentence.sentence = text_frame_text
                            material_sentence.save()

                            text = prepro_service.preprocess_document(text_frame_text)
                            if text is not None:
                                for word in text:
                                    material_word = MaterialWord()
                                    material_word.material_id = material.id
                                    material_word.material_page_id = material_page.id
                                    material_word.material_sentence_id = material_sentence.id
                                    material_word.word = word
                                    try:
                                        material_word.save()
                                    except:
                                        print('error')

                            # 太字に関する処理は未実装
                            # for paragraph in text_frame.paragraphs:
                            #     for run in paragraph.runs:
                            #         if run.font.bold:
                            #             bold_run_text = run.text
                            # words = [word for text in texts for word in text]
                            # bold_words = [bold_word for bold_text in bold_texts for bold_word in bold_text]
                            # for bold_word in bold_words:
                            #     print(bold_word)
                            #     if bold_word in words:
                            #         print('入っている(必ず表示)')
                            #         words.remove(bold_word)
                            #         smart_se_word = MaterialWord()
                            #         smart_se_word.material_id = material.id
                            #         smart_se_word.word = bold_word
                            #         smart_se_word.word_style = 'bold'
                            #         smart_se_word.save()
                            # for word in words:
                            #     smart_se_word = MaterialWord()
                            #     smart_se_word.material_id = material.id
                            #     smart_se_word.word = word
                            #     smart_se_word.save()

                if file[-4:] == '.pdf':
                    # pdfの処理はこれから追加
                    fp = open(file_path + '/' + file, 'rb')
                    # リソースマネージャインスタンス
                    rsrcmgr = PDFResourceManager()

                    # パラメータインスタンス
                    laparams = LAParams()
                    # 縦書き文字を横並びで出力する
                    laparams.detect_vertical = True

                    # 対象ページを読み、テキスト抽出する。（maxpages：0は全ページ）
                    for page in PDFPage.get_pages(fp, pagenos=None, maxpages=0, password=None, caching=True,
                                                  check_extractable=True):

                        material_page = MaterialPage()
                        material_page.material_id = material.id
                        material_page.save()

                        # 出力先インスタンス
                        outfp = StringIO()
                        # デバイスの初期化
                        device = TextConverter(rsrcmgr, outfp, laparams=laparams)
                        # テキスト抽出インタプリタインスタンス
                        interpreter = PDFPageInterpreter(rsrcmgr, device)

                        interpreter.process_page(page)
                        # 取得したテキストをすべて読みだす
                        ret = outfp.getvalue()

                        documents = ret.split()
                        for document in documents:
                            material_sentence = MaterialSentence()
                            material_sentence.material_id = material.id
                            material_sentence.material_page_id = material_page.id
                            material_sentence.sentence = document
                            material_sentence.save()

                            text = prepro_service.preprocess_document(document)
                            if text is not None:
                                for word in text:
                                    material_word = MaterialWord()
                                    material_word.material_id = material.id
                                    material_word.material_page_id = material_page.id
                                    material_word.material_sentence_id = material_sentence.id
                                    material_word.word = word
                                    try:
                                        material_word.save()
                                    except:
                                        print('error')

                    # 後始末をしておく
                    fp.close()
                    device.close()
                    outfp.close()
                    # 空白と改行をとりさり一塊のテキストとして返す
                    ret = ret.split('\n')

    return redirect('research:material_word_list')


def make_smart_se_syllabus_table(request):
    """
    Smart SEのシラバスをデータベースに格納する処理のまとめ

    Args:
        request: リクエストオブジェクト
    """
    prepro_service = preprocessing_service.PreprocessingService()

    for index in range(4, 20):
        if index == 5 or index == 11:
            continue
        file_path = 'research/static/data/material/syllabus/smart_se/2020/syllabus2020_K{}.pdf'.format(index)
        syllabus_documents = prepro_service.load_material(
            'research/static/data/material/syllabus/smart_se/2020/syllabus2020_K{}.pdf'.format(index))
        syllabus_texts = prepro_service.preprocess_documents(syllabus_documents)

        material = Material()
        material.department = 'smart_se'
        material.type = 'syllabus'
        material.file_type = 'pdf'
        material.title = 'K{}'.format(index)
        material.subtitle = 'syllabus2020_K{}.pdf'.format(index)
        material.number = 0
        material.save()

        fp = open(file_path, 'rb')
        # リソースマネージャインスタンス
        rsrcmgr = PDFResourceManager()

        # パラメータインスタンス
        laparams = LAParams()
        # 縦書き文字を横並びで出力する
        laparams.detect_vertical = True

        # 対象ページを読み、テキスト抽出する。（maxpages：0は全ページ）
        for page in PDFPage.get_pages(fp, pagenos=None, maxpages=0, password=None, caching=True,
                                      check_extractable=True):

            material_page = MaterialPage()
            material_page.material_id = material.id
            material_page.save()

            # 出力先インスタンス
            outfp = StringIO()
            # デバイスの初期化
            device = TextConverter(rsrcmgr, outfp, laparams=laparams)
            # テキスト抽出インタプリタインスタンス
            interpreter = PDFPageInterpreter(rsrcmgr, device)

            interpreter.process_page(page)
            # 取得したテキストをすべて読みだす
            ret = outfp.getvalue()

            documents = ret.split()
            for document in documents:
                material_sentence = MaterialSentence()
                material_sentence.material_id = material.id
                material_sentence.material_page_id = material_page.id
                material_sentence.sentence = document
                material_sentence.save()

                text = prepro_service.preprocess_document(document)
                if text is not None:
                    for word in text:
                        material_word = MaterialWord()
                        material_word.material_id = material.id
                        material_word.material_page_id = material_page.id
                        material_word.material_sentence_id = material_sentence.id
                        material_word.word = word
                        try:
                            material_word.save()
                        except:
                            print('error')

            # 後始末をしておく
            fp.close()
            device.close()
            outfp.close()
            # 空白と改行をとりさり一塊のテキストとして返す
            ret = ret.split('\n')

    return redirect('research:material_word_list')


def hitachi_material_list(request):
    """
    hitachiに関する基本的な処理を実行

    Args:
        request: リクエストオブジェクト

    Returns:
        render
    """

    hitachi_material_list = Material.objects.filter(department='hitachi').order_by('id')

    d = {
        'hitachi_material_list': hitachi_material_list,
    }

    return render(request, 'research/hitachi_list.html', d)


def make_hitachi_table(request):
    """
    hitachiの教材に関するテーブルを作成する

    Args:
        request: リクエストオブジェクト

    Returns:
        redirect
    """
    hitachi_material_list = []
    hitachi_material_list = get_hitachi_material_list()
    save_hitachi_material(hitachi_material_list)

    return redirect('research:hitachi_material_list')


def get_hitachi_material_list():
    class HitachiMaterial(models.Model):
        department = models.CharField('所属', max_length=255)
        type = models.CharField('形式', max_length=255)
        file_type = models.CharField('ファイル形式', max_length=255)
        title = models.CharField('講座名', max_length=255)
        subtitle = models.CharField('表題', max_length=255, null=True, blank=True)
        number = models.IntegerField('授業回数', null=True, blank=True)
        url = models.CharField('URL', max_length=255)
        hitachi_category = models.CharField('日立の大分類', max_length=255)
        hitachi_sub_category = models.CharField('日立の中分類', max_length=255)
        documents = models.CharField('内容', max_length=255)

    # ssl証明書関係の処理、安全ではないことに注意
    ssl._create_default_https_context = ssl._create_unverified_context

    wb = load_workbook('research/static/data/correct_data/hitachi/itss_20k.xlsx')
    ws = wb.active
    hitachi_material_list = []
    valid_index_list = [2, 3, 4, 5, 6, 7, 8, 11]
    for row_num in range(2, ws.max_row + 1):
        if ws.cell(column=6, row=row_num).value is not None:
            print('row_num / max_row: {0} / {1}'.format(row_num, ws.max_row))
            hitachi_material = HitachiMaterial()
            hitachi_material.department = 'hitachi'
            hitachi_material.type = 'syllabus'
            hitachi_material.file_type = 'web'
            hitachi_material.title = ws.cell(column=7, row=row_num).value
            hitachi_material.subtitle = ws.cell(column=6, row=row_num).value
            hyperlink_object = ws.cell(column=6, row=row_num).hyperlink
            hitachi_material.hitachi_category = ws.cell(column=4, row=row_num).value
            hitachi_material.hitachi_sub_category = ws.cell(column=5, row=row_num).value
            url = hyperlink_object.display
            response = re.urlopen(url)
            soup = BeautifulSoup(response)
            tag_list = soup.find('table', class_='course_search').find_all('td')
            valid_tag_list = [tag_list[valid_index] for valid_index in valid_index_list]
            documents = [tag.text for tag in valid_tag_list]
            response.close()
            hitachi_material.url = url
            hitachi_material.documents = documents
            hitachi_material_list.append(hitachi_material)
    return hitachi_material_list


# check point
# 日立の整理はほぼ完了しているので、それらをデータベースに格納する
# さらに実際に回してみて数字の結果を出力できるところまでできれば、ひとまずMゼミ分の内容は足りるのではないか
def save_hitachi_material(hitachi_material_list):
    """
    日立の内容をmaterialに保存

    Args:
        hitachi_material_list: hitachi_materialのリスト
    """
    prepro_service = preprocessing_service.PreprocessingService()

    course_code_set = set()
    for hitachi_material in hitachi_material_list:
        tmp_subtitle = hitachi_material.subtitle
        if tmp_subtitle not in course_code_set:
            course_code_set.add(tmp_subtitle)
            material = Material()
            material.department = 'hitachi'
            material.type = 'syllabus'
            material.file_type = 'web'
            material.title = hitachi_material.title
            material.subtitle = hitachi_material.subtitle
            material.notes = hitachi_material.url
            material.save()

            material_page = MaterialPage()
            material_page.material_id = material.id
            material_page.save()

            for document in hitachi_material.documents:
                if document is not None:
                    material_sentence = MaterialSentence()
                    material_sentence.material_id = material.id
                    material_sentence.material_page_id = material_page.id
                    material_sentence.sentence = document
                    material_sentence.save()

                    text = prepro_service.preprocess_document(document)
                    if text is not None:
                        for word in text:
                            material_word = MaterialWord()
                            material_word.material_id = material.id
                            material_word.material_page_id = material_page.id
                            material_word.material_sentence_id = material_sentence.id
                            material_word.word = word
                            try:
                                material_word.save()
                            except:
                                print('error')


def make_hitachi_itss(request):
    """
    日立用の大分類と中分類をitssテーブルに保存する

    Args:
        request: リクエストオブジェクト

    Returns:
        redirect
    """
    wb = load_workbook('research/static/data/correct_data/hitachi/itss_20k.xlsx')
    ws = wb.active
    hitachi_category_set = set()
    hitachi_sub_category_set = set()
    for row_num in range(2, ws.max_row + 1):
        print('row_num / max_row: {0} / {1}'.format(row_num, ws.max_row))
        hitachi_category_set.add(ws.cell(column=4, row=row_num).value)
        hitachi_sub_category_set.add(ws.cell(column=5, row=row_num).value)

    for hitachi_category in hitachi_category_set:
        itss = ITSS()
        itss.classification = 'hitachi_category'
        itss.item = hitachi_category
        itss.save()

    for hitachi_sub_category in hitachi_sub_category_set:
        itss = ITSS()
        itss.classification = 'hitachi_sub_category'
        itss.item = hitachi_sub_category
        itss.save()

    return redirect('research:itss_list')


def make_hitachi_correct_map(request):
    """
    日立の正解マップのテーブルを作成する

    Args:
        request: リクエストオブジェクト

    Returns:
        redirect
    """
    # hitachi_material_list = []
    # hitachi_material_list = get_hitachi_material_list()
    save_hitachi_correct_map()

    return redirect('research:correct_map_list')


def save_hitachi_correct_map():
    """
    日立の正解マップのテーブルを保存する
    """
    material_query_set = Material.objects.filter(department='hitachi')
    learning_standard_category_query_set = ITSS.objects.filter(classification='hitachi_category')
    learning_standard_sub_category_query_set = ITSS.objects.filter(classification='hitachi_sub_category')

    wb = load_workbook('research/static/data/correct_data/hitachi/itss_20k.xlsx')
    ws = wb.active
    for row_num in range(2, ws.max_row + 1):
        if ws.cell(column=6, row=row_num).value is not None:
            print('row_num / max_row: {0} / {1}'.format(row_num, ws.max_row))
            subtitle = ws.cell(column=6, row=row_num).value
            hitachi_category = ws.cell(column=4, row=row_num).value
            hitachi_sub_category = ws.cell(column=5, row=row_num).value

            material = material_query_set.filter(subtitle=subtitle)
            category = learning_standard_category_query_set.filter(item=hitachi_category)
            sub_category = learning_standard_sub_category_query_set.filter(item=hitachi_sub_category)

            category_correct_map = CorrectMap()
            category_correct_map.material_id = material[0].id
            category_correct_map.learning_standard_id = category[0].id
            category_correct_map.save()

            sub_category_correct_map = CorrectMap()
            sub_category_correct_map.material_id = material[0].id
            sub_category_correct_map.learning_standard_id = sub_category[0].id
            sub_category_correct_map.save()

    # for hitachi_material in hitachi_material_list:
    #     title = hitachi_material.title
    #     category_item = hitachi_material.hitachi_category
    #     sub_category_item = hitachi_material.hitachi_sub_category
    #
    #     material = material_query_set.filter(title=title)
    #     category = learning_standard_category_query_set.filter(item=category_item)
    #     sub_category = learning_standard_sub_category_query_set.filter(item=sub_category_item)
    #
    #     category_correct_map = CorrectMap()
    #     category_correct_map.material_id = material.id
    #     category_correct_map.learning_standard_id = category.id
    #     category_correct_map.save()
    #
    #     sub_category_correct_map = CorrectMap()
    #     sub_category_correct_map.material_id = material.id
    #     sub_category_correct_map.learning_standard_id = sub_category.id
    #     sub_category_correct_map.save()


# ページネーションのメソッド
def paginate_query(request, queryset, count):
    """
    ページネーションを行うための処理

    Args:
        request: リクエストオブジェクト
        queryset: 対象のリスト
        count: ページネーションのサイズ

    Returns:
        ページネーションされたオブジェクト
    """
    paginator = Paginator(queryset, count)
    page = request.GET.get('page')
    try:
        page_obj = paginator.page(page)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)
    return page_obj
