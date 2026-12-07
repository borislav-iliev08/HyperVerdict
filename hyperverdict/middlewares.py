from django.conf import settings
from django.core.cache import cache
from django.shortcuts import render
from django.utils.deprecation import MiddlewareMixin


class RateLimitMiddleware(MiddlewareMixin):
    REQUEST_LIMIT = 15
    TIME_WINDOW = 1

    def process_request(self, request):

        for prefix in (settings.STATIC_URL, settings.MEDIA_URL):
            if prefix:
                path = '/' + prefix.strip('/')
                if request.path == path or request.path.startswith(path + '/'):
                    return None

        if not request.session.session_key:
            request.session.create()
            request.session.modified = True

        session_key = request.session.session_key
        cache_key = f'rate_limit:{session_key}'

        if cache.add(cache_key, 1, timeout=self.TIME_WINDOW):
            requests_count = 1
        else:
            try:
                requests_count = cache.incr(cache_key)
            except ValueError:
                if cache.add(cache_key, 1, timeout=self.TIME_WINDOW):
                    requests_count = 1
                else:
                    requests_count = cache.incr(cache_key)

        if requests_count > self.REQUEST_LIMIT:
            response = render(request, '429.html', status=429)
            response['Retry-After'] = str(self.TIME_WINDOW)
            return response

        return None