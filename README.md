# My-Workbench

研究を進めやすくするためのGUI作成  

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

* docker imageを実行する際のコマンド
docker run -it -p 8000:8000 --name sample kou43/my_docker:ver1.0 python manage.py runserver 0.0.0.0:8000