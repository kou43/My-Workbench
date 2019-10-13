from django.http import HttpResponseRedirect


class SimpleMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # リクエストごとに呼び出し、view関数適用前に実行
        print(request.path)
        if not request.user.is_authenticated and request.path != '/accounts/login/' \
                and request.path != '/accounts/signup/':
            return HttpResponseRedirect('/accounts/login/')

        response = self.get_response(request)

        return response
