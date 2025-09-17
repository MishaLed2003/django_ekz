from requests import Response
from rest_framework.generics import ListAPIView
from django.utils import timezone
from datetime import timedelta
from .models import Article
from .serializers import ArticleSerializer
from django.core.cache import cache
from rest_framework.filters import BaseFilterBackend

class ArticleListView(ListAPIView):
    serializer_class = ArticleSerializer

    def get_queryset(self):
        queryset = Article.objects.all()
        fresh = self.request.query_params.get("fresh")
        title_contains = self.request.query_params.get("title_contains")

        if fresh == "true":
            queryset = queryset.filter(published_at__gte=timezone.now() - timedelta(days=1))
        if title_contains:
            queryset = queryset.filter(title__icontains=title_contains)

        return queryset

    def list(self, request, *args, **kwargs):
        cache_key = f"articles_{request.get_full_path()}"
        cached_response = cache.get(cache_key)
        if cached_response:
            return Response(cached_response)

        response = super().list(request, *args, **kwargs)
        cache.set(cache_key, response.data, timeout=600)
        return response
