from django.contrib import admin
from .models import TranslationTask

# Регистрируем
@admin.register(TranslationTask)
class TranslationTaskAdmin(admin.ModelAdmin):
    # Какие колонки показывать в списке
    list_display = ('url', 'status', 'created_at')
    # По каким колонкам можно фильтровать (справа)
    list_filter = ('status',)