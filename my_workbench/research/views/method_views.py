from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.shortcuts import redirect
from django.shortcuts import render

from ..models import Method


# マッピング手法のセットを保存
def method_list(request):
    """
    マッピング手法のリストを表示する

    Args:
        request: リクエストオブジェクト

    Returns:
        render
    """
    method_list = Method.objects.all().order_by('id').reverse()
    d = {
        'method_list': method_list
    }
    return render(request, 'research/method_list.html', d)


def method_del_all(request):
    """
    マッピング手法のリストを削除する

    Args:
        request: リクエストオブジェクト

    Returns:
        redirect
    """
    method_list = Method.objects.all().order_by('id')
    for method in method_list:
        method.delete()
    return redirect('research:method_list')


# ページネーションのメソッド
def paginate_query(request, queryset, count):
    """
    ページネーションを行うための処理

    Args:
        request: リクエストオブジェクト
        queryset: 対象のリスト
        count: ページネーションのサイズ

    Returns:
        ページネーションされたオブジェクト
    """
    paginator = Paginator(queryset, count)
    page = request.GET.get('page')
    try:
        page_obj = paginator.page(page)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)
    return page_obj
