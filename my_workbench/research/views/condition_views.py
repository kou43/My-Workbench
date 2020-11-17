from django.shortcuts import get_object_or_404, redirect
from django.shortcuts import render

from . import views
from ..models import Method


def method_list(request):
    """
    マッピング手法のリストを表示する

    Args:
        request: リクエストオブジェクト

    Returns:
        render
    """
    method_list = Method.objects.all().order_by('id').reverse()
    page_obj = views.paginate_query(request, method_list, 15)
    d = {
        'method_list': method_list,
        'page_obj': page_obj
    }
    return render(request, 'research/condition_list.html', d)


def method_del(request, method_id):
    """
    実験条件の一つを削除する
    Args:
        request: リクエストオブジェクト
        method_id: 実験条件のID

    Returns:
        render

    """
    method = get_object_or_404(Method, pk=method_id)
    method.delete()
    return redirect('research:method_list')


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
    return redirect('research:mapping')
