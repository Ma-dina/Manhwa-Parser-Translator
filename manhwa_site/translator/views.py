from django.shortcuts import render
from django.http import HttpResponse, JsonResponse
import requests
from bs4 import BeautifulSoup
import re
from .services import translate_and_redraw_image
from io import BytesIO


def home(request):
    if request.method == 'POST':
        url = request.POST.get('original_url')
        source_lang = request.POST.get('source_lang', 'eng')
        target_lang = request.POST.get('target_lang', 'ru')

        try:
            images = parse_webtoons_images(url)

            if images:
                return render(request, 'home.html', {
                    'images': images,
                    'message': f'Найдено {len(images)} страниц!',
                    'original_url': url,
                    'source_lang': source_lang,
                    'target_lang': target_lang
                })
            else:
                return render(request, 'home.html', {
                    'error': 'Не удалось найти изображения',
                    'original_url': url
                })

        except Exception as e:
            return render(request, 'home.html', {
                'error': f'Ошибка: {str(e)}',
                'original_url': url
            })

    return render(request, 'home.html')


def parse_webtoons_images(url):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Referer': 'https://www.webtoons.com/'
    }

    try:
        response = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')
        images = []

        # Поиск изображений
        for img in soup.find_all('img'):
            src = img.get('data-url') or img.get('src')
            if src and ('webtoon' in src or 'webtoons' in src):
                if not src.startswith('http'):
                    src = 'https:' + src
                images.append(src)

        # Убираем дубликаты
        images = list(set(images))
        return images if images else get_test_images()

    except:
        return get_test_images()


def get_test_images():
    return [
        'https://via.placeholder.com/800x1200/1a1a1a/white?text=Manhwa+Page+1',
        'https://via.placeholder.com/800x1200/2a2a2a/white?text=Manhwa+Page+2',
        'https://via.placeholder.com/800x1200/3a3a3a/white?text=Manhwa+Page+3'
    ]


def proxy_image(request):
    url = request.GET.get('url')
    headers = {
        'User-Agent': 'Mozilla/5.0',
        'Referer': 'https://www.webtoons.com/'
    }
    try:
        response = requests.get(url, headers=headers)
        return HttpResponse(response.content, content_type=response.headers.get('Content-Type', 'image/jpeg'))
    except:
        return HttpResponse("Error", status=500)


def translate_image_api(request):
    image_url = request.GET.get('url')
    source_lang = request.GET.get('source', 'eng')
    target_lang = request.GET.get('target', 'ru')

    try:
        translated_image = translate_and_redraw_image(image_url, source_lang, target_lang)
        if translated_image:
            img_io = BytesIO()
            translated_image.save(img_io, 'JPEG', quality=90)
            img_io.seek(0)
            return HttpResponse(img_io.getvalue(), content_type='image/jpeg')
        return proxy_image(request)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)