# coding: utf-8
from .service import power_point_service
from .service import excel_service
from .service import morphology_service
from .service import embedding_service
from .controller import mapping_controller


class Application:

    def __init__(self):
        self.pp_service = power_point_service.PowerPointService("research/my_api/data/pptx")
        self.ex_service = excel_service.ExcelService("research/my_api/data/xlsx/ITSS+_skill.xlsx",
                                                     "research/my_api/data/xlsx/ITSS+_correct_mine.xlsx")
        self.morph_service = morphology_service.MorphologyService(
            "-Ochasen -d /usr/local/lib/mecab/dic/mecab-ipadic-neologd/")
        self.embed_service = embedding_service.EmbeddingService('research/my_api/data/model.vec')
        self.map_controller = mapping_controller.MappingService(self.pp_service, self.ex_service, self.morph_service,
                                                                self.embed_service)

    def main(self):
        """
        メインメソッド
        """
        # エクセルとスライドを実体化(今はK4-2スライドのみ)
        skill_wb = self.ex_service.get_skill_wb()
        one_prs = self.pp_service.get_one_prs(1)

    def mapping1(self):
        # エクセルとスライドを実体化(今はK4-2スライドのみ)
        skill_wb = self.ex_service.get_skill_wb()
        one_prs = self.pp_service.get_one_prs(1)
        self.map_controller.make_number_map_of_similar_sentence(skill_wb, one_prs)

    def mapping2(self):
        # エクセルとスライドを実体化(今はK4-2スライドのみ)
        skill_wb = self.ex_service.get_skill_wb()
        one_prs = self.pp_service.get_one_prs(1)
        self.map_controller.make_number_map_of_similar_sentence_2(skill_wb, one_prs)

    def mapping3(self):
        # エクセルとスライドを実体化(今はK4-2スライドのみ)
        skill_wb = self.ex_service.get_skill_wb()
        one_prs = self.pp_service.get_one_prs(1)
        self.map_controller.make_number_map_of_similar_sentence_3(skill_wb, one_prs, 0.8)

    def mapping4(self):
        # エクセルとスライドを実体化(今はK4-2スライドのみ)
        skill_wb = self.ex_service.get_skill_wb()
        one_prs = self.pp_service.get_one_prs(1)
        self.map_controller.make_number_map_of_similar_sentence_4(skill_wb, one_prs)

    def mapping5(self):
        # エクセルとスライドを実体化(今はK4-2スライドのみ)
        skill_wb = self.ex_service.get_skill_wb()
        one_prs = self.pp_service.get_one_prs(1)
        self.map_controller.make_number_map_of_similar_sentence_5(skill_wb, one_prs)

    def mapping6(self):
        # エクセルとスライドを実体化(今はK4-2スライドのみ)
        skill_wb = self.ex_service.get_skill_wb()
        one_prs = self.pp_service.get_one_prs(1)
        self.map_controller.make_number_map_of_similar_sentence_6(skill_wb, one_prs)

    #
    # if __name__ == '__main__':
    #     print("[プログラムを開始します]")
    #     main()
    #     print("[プログラムは正常に終了しました]")
