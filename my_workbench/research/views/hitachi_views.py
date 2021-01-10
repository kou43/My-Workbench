# # @login_required
# import ssl
# from inspect import getmembers
# from django.db import models
#
# from django.shortcuts import render, redirect
# from openpyxl import load_workbook
# from bs4 import BeautifulSoup
# from urllib import request as re
#
# from research.models import Material, MaterialPage, MaterialSentence, MaterialWord, ITSS, CorrectMap
# from research.service import preprocessing_service
#
#
# def hitachi_material_list(request):
#     """
#     hitachiに関する基本的な処理を実行
#
#     Args:
#         request: リクエストオブジェクト
#
#     Returns:
#         render
#     """
#
#     hitachi_material_list = Material.objects.filter(department='hitachi').order_by('id')
#
#     d = {
#         'hitachi_material_list': hitachi_material_list,
#     }
#
#     return render(request, 'research/hitachi_list.html', d)
#
#
# def make_hitachi_table(request):
#     """
#     hitachiの教材に関するテーブルを作成する
#
#     Args:
#         request: リクエストオブジェクト
#
#     Returns:
#         redirect
#     """
#     hitachi_material_list = []
#     hitachi_material_list = get_hitachi_material_list()
#     save_hitachi_material(hitachi_material_list)
#
#     return redirect('research:hitachi_material_list')
#
#
# def get_hitachi_material_list():
#     class HitachiMaterial(models.Model):
#         department = models.CharField('所属', max_length=255)
#         type = models.CharField('形式', max_length=255)
#         file_type = models.CharField('ファイル形式', max_length=255)
#         title = models.CharField('講座名', max_length=255)
#         subtitle = models.CharField('表題', max_length=255, null=True, blank=True)
#         number = models.IntegerField('授業回数', null=True, blank=True)
#         url = models.CharField('URL', max_length=255)
#         hitachi_category = models.CharField('日立の大分類', max_length=255)
#         hitachi_sub_category = models.CharField('日立の中分類', max_length=255)
#         documents = models.CharField('内容', max_length=255)
#
#     # ssl証明書関係の処理、安全ではないことに注意
#     ssl._create_default_https_context = ssl._create_unverified_context
#
#     wb = load_workbook('research/static/data/correct_data/hitachi/itss_20k.xlsx')
#     ws = wb.active
#     hitachi_material_list = []
#     valid_index_list = [2, 3, 4, 5, 6, 7, 8, 11]
#     for row_num in range(2, ws.max_row + 1):
#         if ws.cell(column=6, row=row_num).value is not None:
#             print('row_num / max_row: {0} / {1}'.format(row_num, ws.max_row))
#             hitachi_material = HitachiMaterial()
#             hitachi_material.department = 'hitachi'
#             hitachi_material.type = 'syllabus'
#             hitachi_material.file_type = 'web'
#             hitachi_material.title = ws.cell(column=7, row=row_num).value
#             hitachi_material.subtitle = ws.cell(column=6, row=row_num).value
#             hyperlink_object = ws.cell(column=6, row=row_num).hyperlink
#             hitachi_material.hitachi_category = ws.cell(column=4, row=row_num).value
#             hitachi_material.hitachi_sub_category = ws.cell(column=5, row=row_num).value
#             url = hyperlink_object.display
#             response = re.urlopen(url)
#             soup = BeautifulSoup(response)
#             tag_list = soup.find('table', class_='course_search').find_all('td')
#             valid_tag_list = [tag_list[valid_index] for valid_index in valid_index_list]
#             documents = [tag.text for tag in valid_tag_list]
#             response.close()
#             hitachi_material.url = url
#             hitachi_material.documents = documents
#             hitachi_material_list.append(hitachi_material)
#     return hitachi_material_list
#
#
# # check point
# # 日立の整理はほぼ完了しているので、それらをデータベースに格納する
# # さらに実際に回してみて数字の結果を出力できるところまでできれば、ひとまずMゼミ分の内容は足りるのではないか
# def save_hitachi_material(hitachi_material_list):
#     """
#     日立の内容をmaterialに保存
#
#     Args:
#         hitachi_material_list: hitachi_materialのリスト
#     """
#     prepro_service = preprocessing_service.PreprocessingService()
#
#     course_code_set = set()
#     for hitachi_material in hitachi_material_list:
#         tmp_subtitle = hitachi_material.subtitle
#         if tmp_subtitle not in course_code_set:
#             course_code_set.add(tmp_subtitle)
#             material = Material()
#             material.department = 'hitachi'
#             material.type = 'syllabus'
#             material.file_type = 'web'
#             material.title = hitachi_material.title
#             material.subtitle = hitachi_material.subtitle
#             material.notes = hitachi_material.url
#             material.save()
#
#             material_page = MaterialPage()
#             material_page.material_id = material.id
#             material_page.save()
#
#             for document in hitachi_material.documents:
#                 if document is not None:
#                     material_sentence = MaterialSentence()
#                     material_sentence.material_id = material.id
#                     material_sentence.material_page_id = material_page.id
#                     material_sentence.sentence = document
#                     material_sentence.save()
#
#                     text = prepro_service.preprocess_document(document)
#                     if text is not None:
#                         for word in text:
#                             material_word = MaterialWord()
#                             material_word.material_id = material.id
#                             material_word.material_page_id = material_page.id
#                             material_word.material_sentence_id = material_sentence.id
#                             material_word.word = word
#                             try:
#                                 material_word.save()
#                             except:
#                                 print('error')
#
#
# def make_hitachi_itss(request):
#     """
#     日立用の大分類と中分類をitssテーブルに保存する
#
#     Args:
#         request: リクエストオブジェクト
#
#     Returns:
#         redirect
#     """
#     wb = load_workbook('research/static/data/correct_data/hitachi/itss_20k.xlsx')
#     ws = wb.active
#     hitachi_category_set = set()
#     hitachi_sub_category_set = set()
#     for row_num in range(2, ws.max_row + 1):
#         print('row_num / max_row: {0} / {1}'.format(row_num, ws.max_row))
#         hitachi_category_set.add(ws.cell(column=4, row=row_num).value)
#         hitachi_sub_category_set.add(ws.cell(column=5, row=row_num).value)
#
#     for hitachi_category in hitachi_category_set:
#         itss = ITSS()
#         itss.classification = 'hitachi_category'
#         itss.item = hitachi_category
#         itss.save()
#
#     for hitachi_sub_category in hitachi_sub_category_set:
#         itss = ITSS()
#         itss.classification = 'hitachi_sub_category'
#         itss.item = hitachi_sub_category
#         itss.save()
#
#     return redirect('research:itss_list')
#
#
# def make_hitachi_correct_map(request):
#     """
#     日立の正解マップのテーブルを作成する
#
#     Args:
#         request: リクエストオブジェクト
#
#     Returns:
#         redirect
#     """
#     # hitachi_material_list = []
#     # hitachi_material_list = get_hitachi_material_list()
#     save_hitachi_correct_map()
#
#     return redirect('research:correct_map_list')
#
#
# def save_hitachi_correct_map():
#     """
#     日立の正解マップのテーブルを保存する
#     """
#     material_query_set = Material.objects.filter(department='hitachi')
#     learning_standard_category_query_set = ITSS.objects.filter(classification='hitachi_category')
#     learning_standard_sub_category_query_set = ITSS.objects.filter(classification='hitachi_sub_category')
#
#     wb = load_workbook('research/static/data/correct_data/hitachi/itss_20k.xlsx')
#     ws = wb.active
#     for row_num in range(2, ws.max_row + 1):
#         if ws.cell(column=6, row=row_num).value is not None:
#             print('row_num / max_row: {0} / {1}'.format(row_num, ws.max_row))
#             subtitle = ws.cell(column=6, row=row_num).value
#             hitachi_category = ws.cell(column=4, row=row_num).value
#             hitachi_sub_category = ws.cell(column=5, row=row_num).value
#
#             material = material_query_set.filter(subtitle=subtitle)
#             category = learning_standard_category_query_set.filter(item=hitachi_category)
#             sub_category = learning_standard_sub_category_query_set.filter(item=hitachi_sub_category)
#
#             category_correct_map = CorrectMap()
#             category_correct_map.material_id = material[0].id
#             category_correct_map.learning_standard_id = category[0].id
#             category_correct_map.save()
#
#             sub_category_correct_map = CorrectMap()
#             sub_category_correct_map.material_id = material[0].id
#             sub_category_correct_map.learning_standard_id = sub_category[0].id
#             sub_category_correct_map.save()
#
#     # for hitachi_material in hitachi_material_list:
#     #     title = hitachi_material.title
#     #     category_item = hitachi_material.hitachi_category
#     #     sub_category_item = hitachi_material.hitachi_sub_category
#     #
#     #     material = material_query_set.filter(title=title)
#     #     category = learning_standard_category_query_set.filter(item=category_item)
#     #     sub_category = learning_standard_sub_category_query_set.filter(item=sub_category_item)
#     #
#     #     category_correct_map = CorrectMap()
#     #     category_correct_map.material_id = material.id
#     #     category_correct_map.learning_standard_id = category.id
#     #     category_correct_map.save()
#     #
#     #     sub_category_correct_map = CorrectMap()
#     #     sub_category_correct_map.material_id = material.id
#     #     sub_category_correct_map.learning_standard_id = sub_category.id
#     #     sub_category_correct_map.save()
