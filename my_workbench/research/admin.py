from django.contrib import admin
from .models import Material, MaterialWord, ITSS, Mapping, Dictionary, CorrectMap


class MaterialAdmin(admin.ModelAdmin):
    list_display = ('id', 'department', 'type', 'title', 'subtitle', 'number')


class MaterialWordAdmin(admin.ModelAdmin):
    list_display = ('id', 'material_id', 'word', 'word_style')


class ITSSCategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'classification', 'item')


admin.site.register(Material, MaterialAdmin)
admin.site.register(MaterialWord, MaterialWordAdmin)
admin.site.register(ITSS, ITSSCategoryAdmin)
admin.site.register(Mapping)
admin.site.register(CorrectMap)
admin.site.register(Dictionary)

# Register your models here.
