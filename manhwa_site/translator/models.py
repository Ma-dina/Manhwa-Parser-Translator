from django.db import models


class TranslationTask(models.Model):
    # 1. Link to the comic/manhwa
    url = models.URLField(max_length=500, verbose_name="Original URL")

    # 2. NEW FEATURE: Choose language to translate INTO
    LANGUAGE_CHOICES = [
        ('ru', 'Russian'),
        ('en', 'English'),
    ]
    target_language = models.CharField(
        max_length=2,
        choices=LANGUAGE_CHOICES,
        default='ru',
        verbose_name="Target Language"
    )

    # 3. Status of the task
    STATUS_CHOICES = [
        ('pending', 'Pending'),  # Ожидает
        ('processing', 'Processing'),  # В процессе
        ('done', 'Done'),  # Готово
        ('error', 'Error'),  # Ошибка
    ]
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name="Status"
    )

    # 4. Timestamps
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Created At")

    # 5. Result (text)
    translated_text = models.TextField(blank=True, null=True, verbose_name="Translated Text")

    def __str__(self):
        return f"Task: {self.url} -> {self.target_language}"

    class Meta:
        verbose_name = "Translation Task"
        verbose_name_plural = "Translation Tasks"