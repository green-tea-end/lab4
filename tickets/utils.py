from django.core.cache import cache
from django.core.exceptions import PermissionDenied
from django.shortcuts import render
from datetime import datetime
import time


def rate_limit(key, limit=5, period=60):
    """Декоратор для ограничения частоты запросов"""

    def decorator(func):
        def wrapper(request, *args, **kwargs):
            user_ip = request.META.get('REMOTE_ADDR')
            cache_key = f"rate_limit_{key}_{user_ip}"
            requests = cache.get(cache_key, [])
            now = time.time()
            requests = [t for t in requests if now - t < period]

            if len(requests) >= limit:
                raise PermissionDenied("Слишком много запросов. Подождите немного.")

            requests.append(now)
            cache.set(cache_key, requests, period)
            return func(request, *args, **kwargs)

        return wrapper

    return decorator


def business_hours_only(func):
    """Декоратор для проверки рабочего времени (09:00 - 18:00)"""

    def wrapper(request, *args, **kwargs):
        if request.user.is_staff or request.user.is_superuser:
            return func(request, *args, **kwargs)

        now = datetime.now().time()
        if now.hour < 9 or now.hour >= 18:
            return render(request, 'working_hours.html')

        return func(request, *args, **kwargs)

    return wrapper