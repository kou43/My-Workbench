import gensim
import numpy as np
from gensim import corpora, matutils, models

from research.models import MaterialWord
from research.service import preprocessing_service


class CharacterizationService:
    """
    特徴化に関する操作を行う

    Attributes:
        model: 学習済み分散表現モデル
    """

    def __init__(self):
        self.model = gensim.models.KeyedVectors.load_word2vec_format(
            'research/static/data/model/embedding_model/bin_model.vec', binary=True)
        self.prepro_service = preprocessing_service.PreprocessingService()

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
        # with open('tmp/txt/error_word(all).txt', 'a', encoding='utf-8') as file:
        #     file.writelines(error_word_list)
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

    def material_2_vec(self, material, weighting=None):
        """
        分散表現の平均で教材を特徴ベクトルに変換する

        Args:
            material: 教材(Power Point or PDF)
            weighting: 重み付け手法

        Returns:
            1つの特徴ベクトル
        """
        material_word_queryset = MaterialWord.objects.filter(material_id=material.id).order_by('id')
        material_words = [material_word.word for material_word in material_word_queryset]
        if weighting == 'bold':
            material_bold_words = [material_word.word for material_word in material_word_queryset if
                                   material_word.word_style == 'bold']
            material_words += material_bold_words
        material_vec = self.word_list_2_vec(material_words)
        return material_vec

    def sentence_2_vec(self, sentence):
        """
        分散表現の平均で特徴ベクトルに変換する

        Args:
            sentence: 文章

        Returns:
            1つの特徴ベクトル
        """
        sentence_words = self.prepro_service.sentence_2_identified_words(sentence, '名詞')
        sentence_vec = self.word_list_2_vec(sentence_words)
        return sentence_vec

    def material_list_and_learning_standard_list_2_each_vec_list(self, material_list, learning_standard_list,
                                                                 characterization_method, weighting=None):
        """
        教材のリストを指定の特徴化手法で特徴ベクトルのリストにする

        Args:
            material_list: 教材のリスト
            learning_standard_list: 学習基準のリスト
            characterization_method: 特徴化手法
            weighting: 重み付け

        Returns:
            教材をそれぞれ特徴ベクトルに変換したリストと学習基準をそれぞれ特徴ベクトルに変換したリスト(サイズが異なることに注意)
        """

        # 教材と学習基準を合わせたdictionaryを作成
        texts = []
        for material in material_list:
            material_word_queryset = MaterialWord.objects.filter(material_id=material.id).order_by('id')
            material_words = [material_word.word for material_word in material_word_queryset]
            texts.append(material_words)
        for learning_standard in learning_standard_list:
            learning_standard_words = self.prepro_service.sentence_2_identified_words(learning_standard.item,
                                                                                      '名詞')
            texts.append(learning_standard_words)
        dictionary = corpora.Dictionary(texts)

        if characterization_method == 'tf_idf':
            material_vec_list = []
            for material in material_list:
                material_vec = [0] * len(dictionary)
                material_documents = self.prepro_service.load_material(material)
                material_texts = self.prepro_service.documents_2_texts(material_documents)
                material_corpus = list(map(dictionary.doc2bow, material_texts))
                # # tf_idf modelの生成
                tf_idf_model = models.TfidfModel(material_corpus)
                # corpusへのモデル適用
                corpus_tf_idf = tf_idf_model[material_corpus]

                for doc in corpus_tf_idf:
                    for word in doc:
                        material_vec[word[0]] += word[1]
                material_vec_list.append(material_vec)
        else:
            # material_vec_listの作成
            material_vec_list = []
            for material in material_list:
                material_word_queryset = MaterialWord.objects.filter(material_id=material.id).order_by('id')
                material_words = [material_word.word for material_word in material_word_queryset]
                if characterization_method == 'embedding_learned':
                    if weighting == 'bold':
                        material_bold_words = [material_word.word for material_word in material_word_queryset if
                                               material_word.word_style == 'bold']
                        material_words += material_bold_words
                    material_vec = self.word_list_2_vec(material_words)
                    material_vec_list.append(material_vec)
                elif characterization_method == 'bow':
                    material_vec = list(
                        matutils.corpus2dense([dictionary.doc2bow(material_words)], num_terms=len(dictionary)).T[0])
                    material_vec_list.append(material_vec)
                # elif characterization_method == 'tf_idf':
                #     id_list = list(
                #         matutils.corpus2dense([dictionary.doc2bow(material_words)], num_terms=len(dictionary)).T[0])
                #     material_vec = [for id in id_list]
                #     material_vec_list.append(material_vec)
                else:
                    print('想定されていない手法です。ゼロベクトルを返します。(教材)')
                    material_vec = np.zeros(300, dtype="float32")
                    material_vec_list.append(material_vec)

        # learning_standard_vec_listの作成
        learning_standard_vec_list = []
        for learning_standard in learning_standard_list:
            if characterization_method == 'embedding_learned':
                learning_standard_vec = self.sentence_2_vec(learning_standard.item)
                learning_standard_vec_list.append(learning_standard_vec)
            elif characterization_method == 'bow' or characterization_method == 'tf_idf':
                learning_standard_words = self.prepro_service.sentence_2_identified_words(learning_standard.item,
                                                                                          '名詞')
                learning_standard_vec = list(
                    matutils.corpus2dense([dictionary.doc2bow(learning_standard_words)],
                                          num_terms=len(dictionary)).T[0])
                learning_standard_vec_list.append(learning_standard_vec)
            else:
                print('想定されていない手法です。ゼロベクトルを返します。(学習基準)')
                material_vec = np.zeros(300, dtype="float32")
                material_vec_list.append(material_vec)

        return material_vec_list, learning_standard_vec_list
