import os
from io import StringIO

from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db import models
from django.shortcuts import get_object_or_404, redirect
from django.shortcuts import render
from pdfminer.converter import TextConverter
from pdfminer.layout import LAParams
from pdfminer.pdfinterp import PDFResourceManager, PDFPageInterpreter
from pdfminer.pdfpage import PDFPage
from pptx import Presentation

from ..forms import MaterialWordForm, MaterialWordSearchForm
from ..models import Material, MaterialWord
from ..models import MaterialPage, MaterialSentence
from ..service import preprocessing_service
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


def material_page_list(request):
    """
    教材のページのリストを表示する
    Args:
        request: リクエストオブジェクト
    Returns:
        render
    """
    material_page_list = MaterialPage.objects.all().order_by('id')

    page_obj = paginate_query(request, material_page_list, 10)
    d = {
        'material_page_list': material_page_list,
        'page_obj': page_obj,
    }
    return render(request, 'research/material_page_list.html', d)


def material_sentence_list(request):
    """
    教材の文章のリストを表示する
    Args:
        request: リクエストオブジェクト
    Returns:
        render
    """
    material_sentence_list = MaterialSentence.objects.all().order_by('id')[0:100]

    page_obj = paginate_query(request, material_sentence_list, 10)
    d = {
        'material_sentence_list': material_sentence_list,
        'page_obj': page_obj,
    }
    return render(request, 'research/material_sentence_list.html', d)


def material_word_list(request):
    """
    教材に含まれる単語のリストを表示する
    Args:
        request: リクエストオブジェクト
    Returns:
        render
    """

    class MaterialWordDto(models.Model):
        department = models.CharField('所属', max_length=255, null=True, blank=True)
        material_id = models.IntegerField('教材のID')
        material_page_id = models.IntegerField('教材のID')
        material_sentence_id = models.IntegerField('教材のID')
        word = models.CharField('単語', max_length=255)
        word_style = models.CharField('単語のスタイル', max_length=255, null=True, blank=True)

    if request.GET.get('material_id'):
        material_word_list = MaterialWord.objects.filter(material_id=request.GET.get('material_id')).order_by('id')
    else:
        material_word_list = MaterialWord.objects.all().order_by('id')[0:100]
    material_word_dto_list = []
    for material_word in material_word_list:
        material_word_dto = MaterialWordDto()
        material_word_dto.id = material_word.id
        if Material.objects.filter(id=material_word.material_id):
            material_word_dto.department = Material.objects.filter(id=material_word.material_id)[0].department
        material_word_dto.material_id = material_word.material_id
        material_word_dto.material_page_id = material_word.material_page_id
        material_word_dto.material_sentence_id = material_word.material_sentence_id
        material_word_dto.word = material_word.word
        material_word_dto.word_style = material_word.word_style
        material_word_dto_list.append(material_word_dto)

    page_obj = paginate_query(request, material_word_dto_list, 10)
    material_word_search_form = MaterialWordSearchForm()
    d = {
        'material_word_dto_list': material_word_dto_list,
        'page_obj': page_obj,
        'material_word_search_form': material_word_search_form,
    }
    return render(request, 'research/material_word_list.html', d)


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


def material_word_edit(request, material_word_id=None):
    """
    教材に含まれる単語を編集する
    Args:
        request: リクエストオブジェクト
        material_word_id: 単語のID
    Returns:
        render
    """
    if material_word_id:
        material_word = get_object_or_404(MaterialWord, pk=material_word_id)
    else:
        material_word = MaterialWord()
    if request.method == 'POST':
        form = MaterialWordForm(request.POST, instance=material_word)
        if form.is_valid():
            print('入ってるよね')
            material_word = form.save(commit=False)
            material_word.save()
            return redirect('research:material_word_list')
    else:
        form = MaterialWordForm(instance=material_word)
    return render(request, 'research/material_word_edit.html',
                  dict(form=form, selected_id=material_word_id))


def material_word_del(request, material_word_id):
    """
    教材に含まれる単語を削除する
    Args:
        request: リクエストオブジェクト
        material_word_id: 単語のiD
    Returns:
        redirect
    """
    material_word = get_object_or_404(MaterialWord, pk=material_word_id)
    material_word.delete()
    return redirect('research:material_word_list')


def material_word_del_all(request):
    """
    教材に含まれる単語を全て削除する
    Args:
        request: リクエストオブジェクト
    Returns:
        redirect
    """
    material_word_list = MaterialWord.objects.all().order_by('id')
    for material_word in material_word_list:
        material_word.delete()
    return redirect('research:material_word_list')


def material_page_del_all(request):
    """
    教材のページを全て削除する
    Args:
        request: リクエストオブジェクト
    Returns:
        redirect
    """
    material_page_list = MaterialPage.objects.all().order_by('id')
    for material_page in material_page_list:
        material_page.delete()
    return redirect('research:material_page_list')


def material_sentence_del_all(request):
    """
    教材の文章を全て削除する
    Args:
        request: リクエストオブジェクト
    Returns:
        redirect
    """
    material_sentence_list = MaterialSentence.objects.all().order_by('id')
    for material_sentence in material_sentence_list:
        material_sentence.delete()
    return redirect('research:material_sentence_list')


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


def delete_material(request):
    """
    materialとそれに関するwordまで削除

    Args:
        request: リクエストオブジェクト

    Returns:
        redirect
    """
    material_id = int(request.POST.get('material_id'))

    material_list = Material.objects.filter(id=material_id)
    material_list.delete()

    material_page_list = MaterialPage.objects.filter(material_id=material_id)
    material_page_list.delete()

    material_sentence_list = MaterialSentence.objects.filter(material_id=material_id)
    material_sentence_list.delete()

    material_word_list = MaterialWord.objects.filter(material_id=material_id)
    material_word_list.delete()

    return redirect('research:home')


def delete_hitachi_material(request):
    """
    日立に関するmaterial全般を削除

    Args:
        request: リクエストオブジェクト

    Returns:
        redirect
    """

    material_list = Material.objects.filter(department='hitachi')
    for material in material_list:
        material_id = material.id

        material_page_list = MaterialPage.objects.filter(material_id=material_id)
        material_page_list.delete()

        material_sentence_list = MaterialSentence.objects.filter(material_id=material_id)
        material_sentence_list.delete()

        material_word_list = MaterialWord.objects.filter(material_id=material_id)
        material_word_list.delete()
        material.delete()

    return redirect('research:home')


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
