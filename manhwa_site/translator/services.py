import requests
import pytesseract
from pytesseract import Output
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from io import BytesIO
from deep_translator import GoogleTranslator
import time
import os

# Путь к Tesseract
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# Шрифт для замены текста
FONT_PATH = r"C:\Users\TechLine\PacticeGR\ManhwaParser\manhwa_site\KOMIKAX_.ttf"


def get_comic_font(size):
    try:
        return ImageFont.truetype(FONT_PATH, size)
    except:
        try:
            local_path = os.path.join(os.path.dirname(__file__), 'KOMIKAX_.ttf')
            return ImageFont.truetype(local_path, size)
        except:
            return ImageFont.load_default()


def translate_and_redraw_image(image_url, source_lang='eng', target_lang='ru'):
    print(f"🎨 Перевод: {source_lang}->{target_lang}")

    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Referer': 'https://www.webtoons.com/'
    }

    try:
        # Скачиваем изображение
        response = requests.get(image_url, headers=headers, timeout=15)
        if response.status_code != 200:
            print("❌ Ошибка загрузки изображения")
            return None

        # Открываем и обрабатываем изображение
        img_original = Image.open(BytesIO(response.content)).convert("RGB")

        # Улучшаем качество для лучшего распознавания
        img_processed = img_original.copy()

        # Увеличиваем контраст и резкость
        img_processed = img_processed.filter(ImageFilter.SHARPEN)
        img_processed = img_processed.filter(ImageFilter.DETAIL)

        # Настройки OCR для лучшего распознавания
        custom_config = r'--oem 3 --psm 6 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.,!?;:()[]{}''" '

        # Распознаем текст с улучшенными настройками
        data = pytesseract.image_to_data(
            img_processed,
            lang=source_lang,
            output_type=Output.DICT,
            config=custom_config
        )

        img_draw = img_original.copy()
        draw = ImageDraw.Draw(img_draw)
        translator = GoogleTranslator(source='auto', target=target_lang)

        # Группируем текст по блокам
        blocks = {}
        for i in range(len(data['text'])):
            # Более строгие фильтры для качества
            confidence = int(data['conf'][i])
            text = data['text'][i].strip()

            # Фильтруем только качественно распознанный текст
            if (confidence > 50 and
                    len(text) > 1 and
                    not text.isdigit() and  # Исключаем чистые цифры
                    any(c.isalpha() for c in text)):  # Должны быть буквы

                block_num = data['block_num'][i]
                if block_num not in blocks:
                    blocks[block_num] = {
                        'text': [],
                        'x': [], 'y': [],
                        'w': [], 'h': [],
                        'confidences': []
                    }

                blocks[block_num]['text'].append(text)
                blocks[block_num]['x'].append(data['left'][i])
                blocks[block_num]['y'].append(data['top'][i])
                blocks[block_num]['w'].append(data['width'][i])
                blocks[block_num]['h'].append(data['height'][i])
                blocks[block_num]['confidences'].append(confidence)

        print(f"🔍 Найдено блоков: {len(blocks)}")

        # Обрабатываем каждый блок
        for b_num, block in blocks.items():
            original_text = " ".join(block['text'])
            if len(original_text) < 2:
                continue

            # Координаты блока
            x1 = min(block['x'])
            y1 = min(block['y'])
            x2 = max([x + w for x, w in zip(block['x'], block['w'])])
            y2 = max([y + h for y, h in zip(block['y'], block['h'])])

            # Добавляем отступы
            padding = 10
            x1 = max(0, x1 - padding)
            y1 = max(0, y1 - padding)
            x2 = min(img_draw.width, x2 + padding)
            y2 = min(img_draw.height, y2 + padding)

            box_width = x2 - x1
            box_height = y2 - y1

            # Пропускаем слишком маленькие блоки
            if box_width < 20 or box_height < 10:
                continue

            try:
                # Переводим текст
                print(f"📝 Перевод: '{original_text}'")
                translated = translator.translate(original_text)
                time.sleep(0.3)  # Пауза для API

                # Если перевод не удался, пропускаем
                if not translated or translated == original_text:
                    continue

                print(f"✅ Переведено: '{translated}'")

                # Стираем оригинальный текст (белый прямоугольник)
                draw.rectangle([x1, y1, x2, y2], fill="white")

                # Подбираем размер шрифта
                font_size = max(14, int(box_height * 0.6))
                font = get_comic_font(font_size)

                # Рисуем переведенный текст
                draw.text((x1, y1), translated, font=font, fill="black")

            except Exception as e:
                print(f"❌ Ошибка перевода: {e}")
                continue

        print("🎉 Изображение успешно переведено!")
        return img_draw

    except Exception as e:
        print(f"💥 Критическая ошибка: {e}")
        return None