from django.urls import path

from .views import views, database_views
from .views.evaluation_view import EvaluationView
from .views.machine_learning_view import MachineLearningView
from .views.mapping_view import MappingView
from .views.preprocessing_view import PreprocessingView

urlpatterns = [
    # ここからviews
    # 基本的なviews
    path('', views.home, name="home"),
    path('download/<str:kind>/', views.download, name="download"),

    # データベース確認関係(database_views)
    # 教材
    path('material_list/', database_views.material_list, name='material_list'),
    path('material/del/all', database_views.material_del_all, name='material_del_all'),
    path('material_word_list/', database_views.material_word_list, name='material_word_list'),
    path('material_word/add', database_views.material_word_edit, name='material_word_add'),
    path('material_word/mod/<int:material_word_id>/', database_views.material_word_edit,
         name='material_word_mod'),
    path('material_word/del/<int:material_word_id>/', database_views.material_word_del, name='material_word_del'),
    path('material_word/del/all', database_views.material_word_del_all, name='material_word_del_all'),
    path('smart_se/make/', database_views.smart_se_make, name='smart_se_make'),
    path('smart_se_word/make', database_views.smart_se_word_make, name='smart_se_word_make'),
    # 学習基準
    path('itss_list/', database_views.itss_list, name='itss_list'),
    path('itss/make/', database_views.itss_make, name='itss_make'),
    path('itss/del/all', database_views.itss_del_all, name='itss_del_all'),
    # マッピング結果
    path('mapping_list/', database_views.mapping_list, name='mapping_list'),
    path('mapping/add/', database_views.mapping_edit, name='mapping_add'),
    path('mapping/mod/<int:mapping_id>/', database_views.mapping_edit,
         name='mapping_mod'),
    path('mapping/del/<int:mapping_id>/', database_views.mapping_del, name='mapping_del'),
    path('mapping/del/all', database_views.mapping_del_all, name='mapping_del_all'),
    # 正解マップ
    path('correct_map_list/', database_views.correct_map_list, name='correct_map_list'),
    path('correct_map/make', database_views.correct_map_make, name='correct_map_make'),
    path('correct_map/del', database_views.correct_map_del_all, name='correct_map_del'),
    # 学習モデル用のdictionary
    path('dictionary/', database_views.dictionary_list, name='dictionary_list'),
    path('dictionary/add/', database_views.dictionary_edit, name='dictionary_add'),
    path('dictionary/mod/<int:database_dictionary_id>/', database_views.dictionary_edit, name='dictionary_mod'),
    path('dictionary/del/<int:database_dictionary_id>/', database_views.dictionary_del, name='dictionary_del'),
    path('dictionary/make/', database_views.dictionary_make, name='make_dictionary'),
    path('dictionary/del/all', database_views.dictionary_del_all, name='dictionary_del_all'),

    # ここからclass view
    path('mapping/', MappingView.as_view(), name='mapping'),
    path('preprocessing/', PreprocessingView.as_view(), name='preprocessing'),
    path('evaluation/', EvaluationView.as_view(), name='evaluation'),
    path('machine_learning/', MachineLearningView.as_view(), name='machine_learning'),
]
