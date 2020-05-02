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

* ディレクトリ構成
(ツリー表示を追加)  
my_workbench/research/static/data  
独立して意味を持つことができるデータ  

my_workbench/tmp  
人手で確認する必要がないデータ  