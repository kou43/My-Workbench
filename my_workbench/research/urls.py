from django.urls import path

from .views import home_views, material_views, learning_standard_views, map_views, correct_map_views, dictionary_views, \
    hitachi_views, method_views
from .views.evaluation_view import EvaluationView
from .views.machine_learning_view import MachineLearningView
from .views.mapping_view import MappingView
from .views.preprocessing_view import PreprocessingView
from .views.summary_view import SummaryView

urlpatterns = [
    # views
    # home
    path('', home_views.home, name="home"),
    path('research/', home_views.home),

    path('hitachi_list', hitachi_views.hitachi_material_list, name='hitachi_material_list'),
    path('hitachi/make_material', hitachi_views.make_hitachi_table, name='make_hitachi_table'),
    path('hitachi/make_itss', hitachi_views.make_hitachi_itss, name='make_hitachi_itss'),
    path('hitachi/make_correct_map', hitachi_views.make_hitachi_correct_map, name='make_hitachi_correct_map'),

    # material
    path('material_list/', material_views.material_list, name='material_list'),
    path('material/del/all', material_views.material_del_all, name='material_del_all'),
    path('material_page_list/', material_views.material_page_list, name='material_page_list'),
    path('material_sentence_list/', material_views.material_sentence_list, name='material_sentence_list'),
    path('material_word_list/', material_views.material_word_list, name='material_word_list'),
    path('material_word/add', material_views.material_word_edit, name='material_word_add'),
    path('material_word/mod/<int:material_word_id>/', material_views.material_word_edit,
         name='material_word_mod'),
    path('material_word/del/<int:material_word_id>/', material_views.material_word_del, name='material_word_del'),
    path('material_word/del/all', material_views.material_word_del_all, name='material_word_del_all'),
    path('material_page/del/all', material_views.material_page_del_all, name='material_page_del_all'),
    path('material_sentence/del/all', material_views.material_sentence_del_all, name='material_sentence_del_all'),
    path('smart_se/make/', material_views.smart_se_make, name='smart_se_make'),
    path('smart_se_word/make', material_views.smart_se_word_make, name='smart_se_word_make'),
    path('smart_se/make/slide_table', material_views.make_smart_se_slide_table, name='make_smart_se_slide_table'),
    path('smart_se/make/syllabus_table', material_views.make_smart_se_syllabus_table,
         name='make_smart_se_syllabus_table'),
    path('delete_material', material_views.delete_material, name='delete_material'),
    path('delete_hitachi_material', material_views.delete_hitachi_material, name='delete_hitachi_material'),

    # learning standard
    path('learning_standard_list', learning_standard_views.learning_standard_list, name='learning_standard_list'),
    path('itss_list/', learning_standard_views.itss_list, name='itss_list'),
    path('itss/make/', learning_standard_views.itss_make, name='itss_make'),
    path('itss/del/all', learning_standard_views.itss_del_all, name='itss_del_all'),
    path('itss/make/sub_category', learning_standard_views.itss_sub_category_make, name='itss_sub_category_make'),

    # map
    path('mapping_list/', map_views.mapping_list, name='mapping_list'),
    path('mapping/add/', map_views.mapping_edit, name='mapping_add'),
    path('mapping/mod/<int:mapping_id>/', map_views.mapping_edit,
         name='mapping_mod'),
    path('mapping/del/<int:mapping_id>/', map_views.mapping_del, name='mapping_del'),
    path('mapping/del/all', map_views.mapping_del_all, name='mapping_del_all'),

    # correct map
    path('correct_map_list/', correct_map_views.correct_map_list, name='correct_map_list'),
    path('correct_map/make_category', correct_map_views.make_category_correct_map, name='make_category_correct_map'),
    path('correct_map/make_sub_category', correct_map_views.make_sub_category_correct_map,
         name='make_sub_category_correct_map'),
    path('correct_map/make_category_syllabus', correct_map_views.make_category_correct_map_syllabus,
         name='make_category_correct_map_syllabus'),
    path('correct_map/make_sub_category_syllabus', correct_map_views.make_sub_category_correct_map_syllabus,
         name='make_sub_category_correct_map_syllabus'),
    path('correct_map/del', correct_map_views.correct_map_del_all, name='correct_map_del'),
    path('make_sub_category_correct_data', correct_map_views.make_sub_category_correct_data,
         name='make_sub_category_correct_data'),
    path('make_syllabus_correct_data', correct_map_views.make_syllabus_correct_data, name='make_syllabus_correct_data'),
    path('delete_hitachi_correct_map', correct_map_views.delete_hitachi_correct_map, name='delete_hitachi_correct_map'),

    # method
    path('method_list/', method_views.method_list, name='method_list'),
    path('method/del/all', method_views.method_del_all, name='method_del_all'),

    # dictionary
    path('dictionary/', dictionary_views.dictionary_list, name='dictionary_list'),
    path('dictionary/add/', dictionary_views.dictionary_edit, name='dictionary_add'),
    path('dictionary/mod/<int:database_dictionary_id>/', dictionary_views.dictionary_edit, name='dictionary_mod'),
    path('dictionary/del/<int:database_dictionary_id>/', dictionary_views.dictionary_del, name='dictionary_del'),
    path('dictionary/make/', dictionary_views.dictionary_make, name='make_dictionary'),
    path('dictionary/del/all', dictionary_views.dictionary_del_all, name='dictionary_del_all'),

    # class view
    path('mapping/', MappingView.as_view(), name='mapping'),
    path('preprocessing/', PreprocessingView.as_view(), name='preprocessing'),
    path('evaluation/', EvaluationView.as_view(), name='evaluation'),
    path('machine_learning/', MachineLearningView.as_view(), name='machine_learning'),
    path('summary/', SummaryView.as_view(), name='summary'),
]
