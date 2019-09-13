# coding: utf-8
from ..service import power_point_service
from ..service import excel_service
from ..service import morphology_service
from ..service import embedding_service
from ..controller import mapping_controller


class EvaluateController:

    def __init__(self):
        self.pp_service = power_point_service.PowerPointService("research/my_api/data/pptx")
        self.ex_service = excel_service.ExcelService("research/my_api/data/xlsx/ITSS+_skill.xlsx",
                                                     "research/my_api/data/xlsx/ITSS+_correct_mine.xlsx")
        self.morph_service = morphology_service.MorphologyService(
            "-Ochasen -d /usr/local/lib/mecab/dic/mecab-ipadic-neologd/")
        self.embed_service = embedding_service.EmbeddingService('research/my_api/data/model.vec')
        self.map_controller = mapping_controller.MappingService(self.pp_service, self.ex_service, self.morph_service,
                                                                self.embed_service)

    def show_evaluation(self):
        # エクセルとスライドを実体化(今はK4-2スライドのみ)
        skill_wb = self.ex_service.get_skill_wb()
        one_prs = self.pp_service.get_one_prs(1)
