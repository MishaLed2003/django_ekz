from rest_framework.views import APIView
from rest_framework.response import Response
from django.core.cache import cache
from .models import Article
import requests
from django.utils.dateparse import parse_datetime
from rest_framework.permissions import IsAuthenticated

NEWS_API_URL = 'https://newsapi.org/v2/top-headlines?country=us&apiKey=ВАШ_API_KEY'

class ArticleUpdateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        if cache.get('news_update'):
            return Response({"detail": "Статьи недавно обновлялись. Попробуйте позже."})

        response = requests.get(NEWS_API_URL)
        data = response.json().get("articles", [])
        new_articles = 0

        for item in data:
            if not Article.objects.filter(url=item['url']).exists():
                Article.objects.create(
                    source_id=item['source']['id'] if item['source'] else None,
                    source_name=item['source']['name'] if item['source'] else '',
                    author=item.get('author', ''),
                    title=item.get('title', ''),
                    description=item.get('description', ''),
                    url=item['url'],
                    url_to_image=item.get('urlToImage', ''),
                    published_at=parse_datetime(item['publishedAt']),
                    content=item.get('content', '')
                )
                new_articles += 1

        cache.set('news_update', True, timeout=60 * 30)  # 30 минут
        return Response({"new_articles": new_articles})

