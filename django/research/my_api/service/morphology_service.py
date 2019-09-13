# coding: utf-8
import MeCab
import re
from gensim import corpora
from gensim import models


class MorphologyService:
    """
    形態素解析に関する操作を行う

    Attributes:
        mecab: 辞書を読みこんだエンティティ
    """

    def __init__(self, dic):
        """
        Args:
            dic: 辞書データ
        """
        self.mecab = MeCab.Tagger(dic)

    def sentence_2_words(self, sentence):
        """
        文章を単語リストに変換する(単純な分かち書き)

        Args:
            sentence (str): 文章

        Returns:
            単語のリスト
        """
        word_list = []
        word_inf_list = self.mecab.parse(sentence).split('\n')
        for i in range(0, len(word_inf_list) - 2):
            one_word_inf = word_inf_list[i].split()
            word_list.append(one_word_inf[0])
        return word_list

    def sentence_2_identified_words(self, sentence, part):
        """
        文章を指定した品詞の単語リストに変換する

        Args:
            sentence (str): 文章
            part (str): 品詞

        Returns:
            単語のリスト
        """
        word_list = []
        word_inf_list = self.mecab.parse(sentence).split('\n')
        for i in range(0, len(word_inf_list) - 2):
            one_word_inf = word_inf_list[i].split()
            if len(one_word_inf) < 3:
                continue
            if one_word_inf[3].startswith(part):
                word_list.append(one_word_inf[0])
        return word_list

    def sentence_2_last_word_list(self, sentence):
        """
        文章を前処理を済ませた単語リストに変換する
        Args:
            sentence (str): 文章

        Returns:
            前処理を済ませた単語の一次元リスト
        """
        # 文章の前処理
        preprocessed_sentence = self.preprocess_sentence(sentence)
        # 名詞だけの単語リスト
        identified_word_list = []
        for identified_word in self.sentence_2_identified_words(preprocessed_sentence, '名詞'):
            identified_word_list.append(identified_word)
        # 名詞だけかつ前処理をした単語リスト
        identified_preprocessed_word_list = []
        for identified_word in identified_word_list:
            identified_preprocessed_word_list.append(self.preprocess_word(identified_word))
        # 最終的な単語リスト
        last_word_list = []
        for word in identified_preprocessed_word_list:
            if self.preprocess_word(word) == '':
                continue
            last_word_list.append(self.preprocess_word(word))

        return last_word_list

    def documents_2_texts(self, sentence_list):
        """
        documents(sentence_list)を二次元のtextsリストに変換する
        Args:
            sentence_list: 文章の一次元リスト

        Returns:
            二次元のtextsリスト(gensimのdictionary形式)
        """
        preprocessed_sentence_list = [self.preprocess_sentence(sentence) for sentence in sentence_list]
        texts = [self.sentence_2_identified_words(sentence, '名詞') for sentence in
                 preprocessed_sentence_list]
        preprocessed_texts = [[self.preprocess_word(word) for word in new_word_list] for new_word_list in
                              texts]
        preprocessed_texts = [list(filter(lambda w: w != '', text)) for text in preprocessed_texts]
        return preprocessed_texts

    def sentence_list_2_last_word_list(self, sentence_list, save_flg):
        """
        文章リストを前処理を済ませた単語リストに変換する(同時にテキストファイルの保存)
        Args:
            sentence_list: 文章の一次元リスト
            save_flg (bool): trueでテキストファイルを保存、falseで何も保存しない

        Returns:
            前処理を済ませた単語の一次元リスト
        """
        # 文章リストの前処理
        preprocessed_sentence_list = []
        for sentence in sentence_list:
            if type(sentence) is not str:
                continue
            preprocessed_sentence_list.append(self.preprocess_sentence(sentence))
        # 名詞だけの単語リスト
        identified_word_list = []
        for sentence in preprocessed_sentence_list:
            for identified_word in self.sentence_2_identified_words(sentence, '名詞'):
                identified_word_list.append(identified_word)
        # 名詞だけかつ前処理をした単語リスト
        identified_preprocessed_word_list = []
        for identified_word in identified_word_list:
            identified_preprocessed_word_list.append(self.preprocess_word(identified_word))
        # 最終的な単語リスト
        last_word_list = []
        for word in identified_preprocessed_word_list:
            if self.preprocess_word(word) == '':
                continue
            last_word_list.append(self.preprocess_word(word))
        # save_flgがtrueならテキストファイルの保存
        if save_flg:
            self.make_text_file(sentence_list, "sentence")
            self.make_text_file(preprocessed_sentence_list, "preprocessed_sentence")
            self.make_text_file(identified_word_list, "identified_word")
            self.make_text_file(identified_preprocessed_word_list, "identified_preprocessed_word")
            self.make_text_file(last_word_list, "last_word")

        return last_word_list

    def gensim_test_2(self, slide_list):
        """
        スライドを保持しているgensimのdictionary_listを作成する処理
        Args:
            slide_list: 文章の二次元リスト(スライド番号を保持)
        """
        # スライドを保持したまま単語リストへ

        preprocessed_sentence_list = [[self.preprocess_sentence(sentence) for sentence in slide] for slide in
                                      slide_list]
        identified_word_list = [[self.sentence_2_identified_words(sentence, '名詞') for sentence in slide] for
                                slide
                                in preprocessed_sentence_list]
        identified_preprocessed_word_list = [
            [[self.preprocess_word(word) for word in sentence] for sentence in slide] for slide in
            identified_word_list]
        dictionary_list = [corpora.Dictionary(texts) for texts in identified_preprocessed_word_list]

    @staticmethod
    def gensim_test(texts):
        """
        gensimに関する基本的な処理(現在testだがBOWコーパスととTF-IDFモデルを保存)
        Args:
            texts: 二次元のtextsリスト(gensimのdictionary形式)
        """
        # 辞書作成、保存
        dictionary = corpora.Dictionary(texts)
        dictionary.save_as_text('data/corpus/texts.dict.txt')
        # textsをbowしたコーパスを作成、保存
        corpus = list(map(dictionary.doc2bow, texts))
        corpora.MmCorpus.serialize('data/corpus/bag_of_words.mm', corpus)
        # tfidf modelの生成
        test_model = models.TfidfModel(corpus)
        # corpusへのモデル適用
        corpus_tfidf = test_model[corpus]
        # id->単語へ変換
        texts_tfidf = []
        for doc in corpus_tfidf:
            text_tfidf = []
            for word in doc:
                text_tfidf.append([dictionary[word[0]], word[1]])
            texts_tfidf.append(text_tfidf)
        # tf-idfのtextを保存
        with open("data/corpus/tf_idf_words.txt", 'w') as f:
            for text in texts_tfidf:
                for word in text:
                    write = word[0] + ', ' + str(word[1]) + '\n'
                    f.write(write)

    @staticmethod
    def make_text_file(text_list, name):
        """
        一次元stringリスト(改行なし)からテキストファイルを作成する
        Args:
            text_list: 一次元のstringリスト(改行なし)
            name: 保存するテキストファイルの名前
        """
        new_text_list = [text + '\n' for text in text_list]
        with open('data/text/{}.txt'.format(name), 'w', encoding='utf-8') as file:
            file.writelines(new_text_list)

    @staticmethod
    def preprocess_sentence(sentence):
        """
        文章の前処理を行う
        Args:
            sentence (str): 前処理を行いたい文章

        Returns:
            前処理された文章
        """
        sentence = re.sub(r'[!"“#$%&()*+\-.,/:;<=>?@\[\\\]^_`{|}~]', '', sentence)
        sentence = re.sub(r'[\r\t]', '', sentence)
        sentence = re.sub(r'　', '', sentence)
        return sentence

    @staticmethod
    def preprocess_word(word):
        """
        単語の前処理を行う
        Args:
            word (str): 前処理を行いたい単語

        Returns:
            前処理された単語
        """
        word = re.sub(r'[!"“#$%&()*+\-.,/:;<=>?@\[\\\]^_`{|}~・、。＞＜（）･【】「」．：⇓→]', '', word)
        word = re.sub(r'[\n\r\t]', '', word)
        word = re.sub(r'　', '', word)
        return word
