import gensim
import numpy as np
import time


class EmbeddingService:
    """
    分散表現に関する操作を行う

    Attributes:
        model: ベクトルモデル
    """

    def __init__(self, model_path):
        """
        Args:
            model_path (str): ベクトルモデルのパス
        """
        t1 = time.time()
        self.model = gensim.models.KeyedVectors.load_word2vec_format(model_path, binary=True)
        t2 = time.time()
        # 経過時間を表示
        elapsed_time = t2 - t1
        print(f"経過時間：{elapsed_time}")

    def show_word_vec(self, word):
        """
        単語の分散表現を表示する

        Args:
            word (str): 単語
        """
        try:
            print(self.model[word])
        except Exception as e:
            print("Error")
            print(str(e))

    def word_list_2_vec(self, word_list):
        """
        単語のリストを１つのベクトルに変換する

        Args:
            word_list (list[str]): 単語のリスト

        Returns:
            リスト全体のベクトル
        """
        word_count = 0
        error_word_count = 0
        error_word_list = []
        vec = np.zeros(300, dtype="float32")
        for i in range(0, len(word_list)):
            try:
                vec = np.add(vec, self.model[word_list[i]])
                word_count += 1
            except Exception as e:
                error_word_count += 1
                error_word_list.append(word_list[i] + '\n')
        if word_count > 0:
            vec = np.divide(vec, word_count)
        else:
            vec = np.zeros(300, dtype="float32")
        with open('data/text/error_sentence_word(all).txt', 'a', encoding='utf-8') as file:
            file.writelines(error_word_list)
        return vec

    def word_2_vec(self, word):
        """
        単語をベクトルに変換する
        Args:
            word (str): 単語

        Returns:
            単語のベクトル
        """
        error_word_list = []
        try:
            vec = self.model[word]
        except Exception as e:
            error_word_list.append(word + '\n')
            vec = np.zeros(300, dtype="float32")
        with open('data/text/error_word(all).txt', 'a', encoding='utf-8') as file:
            file.writelines(error_word_list)
        return vec
