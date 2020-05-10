# My-Workbench

gitにpushする際には容量の重いものを退避する(2つのディレクトリ)  
my_workbench/research/static/data  
my_workbench/tmp  

研究を進めやすくするためのGUI作成  
現在実行環境としてpythonのvenvとdockerを用意している
pycharmと連携しているのはvenvのみ

<実行方法>  
* mysql  
mysql.server start  
mysql.server stop  

* django  
source web_env/bin/activate  
deactivate  
python manage.py runserver  
Ctrl + c  

* MAMP  
GUIで起動と停止

* docker 
イメージからコンテナを作成して実行する
Dockerfileからイメージを作成(現在Dockerfile中のpip installでエラーが発生中)
docker build  -t <Dockerイメージ名> <Dockerfileが存在するディレクトリ>
イメージからコンテナを作成、同時に実行
docker run -it -d name <名前> <イメージの指定>
コンテナの停止
docker stop
コンテナの起動
docker start  

<ディレクトリ構成>  
以下2つはサイズが大きいためadd, commit, pushをする前に退避させる  
* my_workbench/research/static/data (独立して意味を持つことができるデータ )  
* my_workbench/tmp (人手で確認する必要がないデータ)  

* treeの一部 (research関係)  
my_workbench  
├── research  
│   ├── admin.py  
│   ├── apps.py  
│   ├── forms.py  
│   ├── middleware.py  
│   ├── migrations  
│   ├── models.py  
│   ├── service  
│   │   ├── characterization_service.py  
│   │   ├── evaluation_service.py  
│   │   ├── machine_learning_service.py  
│   │   ├── mapping_service.py  
│   │   └── preprocessing_service.py  
│   ├── static  
│   │   ├── data  
│   │   │   ├── correct_data  
│   │   │   ├── dictionary  
│   │   │   ├── learning_standard  
│   │   │   ├── material  
│   │   │   ├── mecab-ipadic-neologd  
│   │   │   ├── model  
│   │   │   └── np  
│   │   └── research  
│   ├── tests.py  
│   ├── urls.py  
│   └── views  
│       ├── database_views.py  
│       ├── evaluation_view.py  
│       ├── machine_learning_view.py  
│       ├── mapping_view.py  
│       ├── preprocessing_view.py  
│       └── views.py  
├── templates  
│   ├── base.html  
│   ├── home.html  
│   ├── research  
│   │   ├── correct_map.html  
│   │   ├── dictionary_edit.html  
│   │   ├── dictionary_list.html  
│   │   ├── evaluation.html  
│   │   ├── itss_list.html  
│   │   ├── machine_learning.html  
│   │   ├── mapping.html  
│   │   ├── mapping_edit.html  
│   │   ├── mapping_list.html  
│   │   ├── material_list.html  
│   │   ├── material_word_edit.html  
│   │   ├── material_word_list.html  
│   │   └── preprocessing.html  
└── tmp  
    ├── learning_standard  
    ├── material  
    └── txt  

