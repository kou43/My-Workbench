from django.shortcuts import get_object_or_404, redirect
from django.shortcuts import render

from . import views
from ..forms import MappingEditForm
from ..models import Mapping


def mapping_list(request):
    """
    マッピング結果のリストを表示する

    Args:
        request: リクエストオブジェク

    Returns:
        render
    """
    mapping_list = Mapping.objects.all().order_by('id')
    page_obj = views.paginate_query(request, mapping_list, 15)
    d = {
        'mapping_list': mapping_list,
        'page_obj': page_obj,
    }
    return render(request, 'research/mapping_list.html', d)


def mapping_edit(request, mapping_id=None):
    """
    マッピング結果の編集

    Args:
        request: リクエストオブジェクト
        mapping_id: マッピング結果のID

    Returns:
        render
    """
    if mapping_id:
        mapping_list = get_object_or_404(Mapping, pk=mapping_id)
    else:
        mapping_list = Mapping()
    if request.method == 'POST':
        form = MappingEditForm(request.POST, instance=mapping_list)
        if form.is_valid():
            mapping_list = form.save(commit=False)
            mapping_list.save()
            return redirect('research:mapping_list')
    else:
        form = MappingEditForm(instance=mapping_list)
    return render(request, 'research/mapping_edit.html',
                  dict(form=form, selected_id=mapping_id))


def mapping_del(request, mapping_id):
    """
    マッピング結果の削除

    Args:
        request: リクエストオブジェクト
        mapping_id: マッピング結果のID

    Returns:
        redirect
    """
    mapping = get_object_or_404(Mapping, pk=mapping_id)
    mapping.delete()
    return redirect('research:mapping_list')


def mapping_del_all(request):
    """
    マッピング結果を全て削除

    Args:
        request: リクエストオブジェクト

    Returns:
        redirect
    """
    mapping_list = Mapping.objects.all().order_by('id')
    for mapping in mapping_list:
        mapping.delete()
    return redirect('research:mapping_list')

