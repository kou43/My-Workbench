from django.urls import path

from .views import views, ml_views, database_views, ml_with_pptx_views
from .views.evaluation_view import EvaluationView
from .views.mapping_view import MappingView
from .views.preprocessing_view import NlpView

urlpatterns = [
    # ここからviews
    # その他のメソッド(views)
    path('', views.home, name="home"),
    path('download/<str:kind>/', views.download, name="download"),

    # 機械学習関係(ml_views)
    path('ml/one_hot_ml', ml_views.one_hot_ml, name='one_hot_ml'),
    path('ml/vec_average_ml', ml_views.vec_average_ml, name='vec_average_ml'),
    path('ml/make_embed_ml', ml_views.make_embed_ml, name='make_embed_ml'),
    path('ml/add_embed_ml', ml_views.add_embed_ml, name='add_embed_ml'),
    path('map_with_trained_model', ml_views.map_with_trained_embed_model, name='map_with_trained_model'),

    # 重み付けありの機械学習関係(ml_with_pptx_views)
    path('ml/one_hot_ml_with_pptx', ml_with_pptx_views.one_hot_ml, name='one_hot_ml_with_pptx'),
    path('ml/vec_average_ml_with_pptx', ml_with_pptx_views.vec_average_ml, name='vec_average_ml_with_pptx'),
    path('ml/make_embed_ml_with_pptx', ml_with_pptx_views.make_embed_ml, name='make_embed_ml_with_pptx'),
    path('ml/add_embed_ml_with_pptx', ml_with_pptx_views.add_embed_ml, name='add_embed_ml_with_pptx'),
    path('map_with_trained_model_with_pptx', ml_with_pptx_views.map_with_trained_embed_model, name='map_with_trained_model_with_pptx'),

    # データベース編集関係(database_views)
    path('result_by_machine_learning/', database_views.result_by_machine_learning, name='result_by_machine_learning'),
    path('ml_mapping/add/', database_views.ml_mapping_edit, name='ml_mapping_add'),
    path('ml_mapping/mod/<int:result_by_machine_learning_id>/', database_views.ml_mapping_edit, name='ml_mapping_mod'),
    path('ml_mapping/del/<int:result_by_machine_learning_id>/', database_views.ml_mapping_del, name='ml_mapping_del'),
    path('ml_mapping/del/all', database_views.ml_mapping_del_all, name='ml_mapping_del_all'),

    path('result_by_embedding/', database_views.result_by_embedding, name='result_by_embedding'),
    path('embed_mapping/add/', database_views.embed_mapping_edit, name='embed_mapping_add'),
    path('embed_mapping/mod/<int:result_by_embedding_id>/', database_views.embed_mapping_edit,
         name='embed_mapping_mod'),
    path('embed_mapping/del/<int:result_by_embedding_id>/', database_views.embed_mapping_del, name='embed_mapping_del'),
    path('embed_mapping/del/all', database_views.embed_mapping_del_all, name='embed_mapping_del_all'),

    path('dictionary/', database_views.dictionary_list, name='dictionary_list'),
    path('dictionary/add/', database_views.dictionary_edit, name='dictionary_add'),
    path('dictionary/mod/<int:database_dictionary_id>/', database_views.dictionary_edit, name='dictionary_mod'),
    path('dictionary/del/<int:database_dictionary_id>/', database_views.dictionary_del, name='dictionary_del'),
    path('dictionary/make/', database_views.dictionary_make, name='make_dictionary'),
    path('dictionary/del/all', database_views.dictionary_del_all, name='dictionary_del_all'),

    # データベース確認関係(database_views)
    path('itss_category/', database_views.ITSS_category, name='itss_category'),
    path('lecture_list/', database_views.lecture_list, name='lecture_list'),
    path('correct_map/', database_views.correct_map_list, name='correct_map'),
    path('make_correct_map/', database_views.correct_map_make, name='make_correct_map'),
    path('del_correct_map/', database_views.correct_map_del_all, name='del_correct_map'),

    # ここからclass view
    path('mapping/', MappingView.as_view(), name='mapping'),
    path('nlp/', NlpView.as_view(), name='nlp'),
    path('evaluation/', EvaluationView.as_view(), name='evaluation'),
]
