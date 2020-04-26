# Docker Hubにあるpythonイメージをベースにする
FROM python:3.7

# 環境変数を設定する
ENV PYTHONUNBUFFERED 1

# コンテナ内にcodeディレクトリを作り、そこをワークディレクトリとする
RUN mkdir /code
WORKDIR /code

# ホストPCにあるrequirements.txtをコンテナ内のcodeディレクトリにコピーする
# コピーしたrequirements.txtを使ってパッケージをインストールする
COPY requirements.txt /code/
RUN pip3 install -r requirements.txt

# 実行ファイルをコピーする
COPY my_workbench /code/