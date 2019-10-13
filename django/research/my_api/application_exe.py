# coding: utf-8
from .controller import mapping_controller
from .service import embedding_service
from .service import excel_service
from .service import nlp_service
from .service import power_point_service

pp_service = power_point_service.PowerPointService()
ex_service = excel_service.ExcelService("data/xlsx/ITSS+_skill.xlsx", "data/xlsx/ITSS+_correct_mine.xlsx")
morph_service = nlp_service.NlpService()
embed_service = embedding_service.EmbeddingService('data/bin_model.vec')
map_controller = mapping_controller.MappingService()


def main():
    """
    メインメソッド
    """


if __name__ == '__main__':
    print("[プログラムを開始します]")
    main()
    print("[プログラムは正常に終了しました]")
