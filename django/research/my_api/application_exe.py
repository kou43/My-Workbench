# coding: utf-8
from .service import power_point_service
from .service import excel_service
from .service import morphology_service
from .service import embedding_service
from .controller import mapping_controller

pp_service = power_point_service.PowerPointService("data/pptx")
ex_service = excel_service.ExcelService("data/xlsx/ITSS+_skill.xlsx", "data/xlsx/ITSS+_correct_mine.xlsx")
morph_service = morphology_service.MorphologyService("-Ochasen -d /usr/local/lib/mecab/dic/mecab-ipadic-neologd/")
embed_service = embedding_service.EmbeddingService('data/model.vec')
map_controller = mapping_controller.MappingService(pp_service, ex_service, morph_service, embed_service)


def main():
    """
    メインメソッド
    """
    # エクセルとスライドを実体化(今はK4-2スライドのみ)
    skill_wb = ex_service.get_skill_wb()
    one_prs = pp_service.get_one_prs(1)

    mapped_wb = map_controller.make_number_map_of_similar_sentence_new()


if __name__ == '__main__':
    print("[プログラムを開始します]")
    main()
    print("[プログラムは正常に終了しました]")
