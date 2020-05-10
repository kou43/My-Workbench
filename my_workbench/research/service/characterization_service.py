import gensim
import numpy as np


# model = gensim.models.KeyedVectors.load_word2vec_format(
#     'research/static/data/model/embedding_model/bin_model.vec', binary=True)


class CharacterizationService:
    """
    特徴化に関する操作を行う

    Attributes:
        model: 学習済み分散表現モデル
    """

    def __init__(self):
        self.model = gensim.models.KeyedVectors.load_word2vec_format(
            'research/static/data/model/embedding_model/bin_model.vec', binary=True)

    def word_2_vec(self, word):
        """
        エラー単語を別処理しながら単語をベクトルに変換する

        Args:
            word (str): 単語

        Returns:
            単語のベクトル
        """
        error_word_list = []
        try:
            vec = self.model.wv[word]
        except Exception as e:
            error_word_list.append(word + '\n')
            vec = np.zeros(300, dtype="float32")
        with open('tmp/txt/error_word(all).txt', 'a', encoding='utf-8') as file:
            file.writelines(error_word_list)
        return vec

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
                vec = np.add(vec, self.model.wv[word_list[i]])
                word_count += 1
            except Exception as e:
                error_word_count += 1
                error_word_list.append(word_list[i] + '\n')
        if word_count > 0:
            vec = np.divide(vec, word_count)
        else:
            vec = np.zeros(300, dtype="float32")
        # with open('data/txt/error_sentence_word(all).txt', 'a', encoding='utf-8') as file:
        #     file.writelines(error_word_list)
        return vec
