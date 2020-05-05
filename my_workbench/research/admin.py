from django.contrib import admin
from .models import SmartSE, SmartSEWord, ITSS, Mapping, Dictionary, CorrectMap


class SmartSEAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'subtitle', 'number')


class ITSSCategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'classification', 'item')


admin.site.register(SmartSE, SmartSEAdmin)
admin.site.register(SmartSEWord)
admin.site.register(ITSS, ITSSCategoryAdmin)
admin.site.register(Mapping)
admin.site.register(CorrectMap)
admin.site.register(Dictionary)

# Register your models here.
