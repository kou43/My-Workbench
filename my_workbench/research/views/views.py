# @login_required
from django.shortcuts import render


def home(request):
    """
    ホーム画面を表示する

    Args:
        request: リクエストオブジェクト

    Returns:
        render
    """
    return render(request, 'home.html')
