import matplotlib.pyplot as plt
import numpy as np
from django.shortcuts import render
from django.views import View
import requests
from bs4 import BeautifulSoup


class MlView(View):

    def get(self, request):

        np.random.seed(1)
        x = np.arange(10)
        y = np.random.rand(10)

        plt.plot(x, y)
        # plt.show()
        plt.savefig('study/static/study/plt/sample.jpg')
        # with open('tmp/plt/sample.jpg') as f:
        #     sample = f
        plt.close()

        xn = 9
        x0 = np.linspace(-2, 2, xn)
        x1 = np.linspace(-2, 2, xn)
        y = np.zeros((len(x0), len(x1)))
        for i0 in range(xn):
            for i1 in range(xn):
                y[i1, i0] = self.f3(x0[i0], x1[i1])

        print(np.round(y, 1))

        plt.figure(figsize=(3.5, 3))
        plt.gray()
        plt.pcolor(y)
        plt.colorbar()
        # plt.show()
        plt.savefig('study/static/study//plt/sample2.jpg')
        # with open('tmp/plt/sample2.jpg') as f:
        #     sample2 = f

        plt.close()

        d = {
            # 'sample': sample,
            # 'sample2': sample2,
        }

        return render(request, 'study/ml.html', d)

    def post(self, request):
        pass

    @staticmethod
    def f3(x0, x1):
        r = 2 * x0 ** 2 + x1 ** 2
        ans = r * np.exp(-r)
        return ans


class JsView(View):
    def get(self, request):
        return render(request, 'study/js.html')

    def post(self, request):
        pass


class ScrapingView(View):
    def get(self, request):
        r = requests.get('https://news.yahoo.co.jp')
        html = "<h1>sayhello</h1>,<h1>saysay</h1>,<h2>say</h2>"
        soup = BeautifulSoup(html, "html.parser")
        select = soup.select("h1")
        yahoo_soup = BeautifulSoup(r.content, "html.parser")
        news_list = yahoo_soup.find("ul", "newsFeed_list")
        d = {
            'r': r,
            'html': html,
            'soup': soup,
            'select': select,
            'news_list': news_list,
            # 'news_list_text': news_list.text,
        }
        return render(request, 'study/scraping.html', d)

    def post(self):
        pass
