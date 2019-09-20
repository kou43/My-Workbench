import numpy as np
from django.shortcuts import render
from django.views import View
from scipy import spatial

from pptx import Presentation

from research.my_api.service import power_point_service
from research.my_api.service import excel_service
from research.my_api.service import morphology_service


class NlpView(View):
    pp_service = power_point_service.PowerPointService("research/my_api/data/pptx")
    ex_service = excel_service.ExcelService("research/my_api/data/xlsx/ITSS+_skill.xlsx",
                                            "research/my_api/data/xlsx/ITSS+_correct_mine.xlsx")
    morph_service = morphology_service.MorphologyService(
        "-Ochasen -d /usr/local/lib/mecab/dic/mecab-ipadic-neologd/")

    def get(self, request):
        return render(request, 'research/nlp.html')

    def post(self, request):
        try:
            req_file = request.FILES['file']
            destination = open('tmp.pptx', 'wb')
            for chunk in req_file.chunks():
                destination.write(chunk)
            prs = Presentation('tmp.pptx')

            sentence_list = self.pp_service.one_prs_2_sentences(prs)
            d = {
                'title': req_file.name,
                # 'text': prs.slides[1].shapes[1].text,
                'sentence_list': sentence_list
            }

            return render(request, 'research/nlp.html', d)

        except KeyError:
            print('key error')
            return render(request, 'research/upload.html')
