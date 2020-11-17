from django.contrib import admin
from .models import Material, MaterialWord, ITSS, Mapping, Dictionary, CorrectMap, Evaluation, Method, MaterialPage, \
    MaterialSentence


class MaterialAdmin(admin.ModelAdmin):
    list_display = ('id', 'department', 'type', 'title', 'subtitle', 'number', 'reference', 'note')


class MaterialWordAdmin(admin.ModelAdmin):
    list_display = ('id', 'material_id', 'word', 'word_style')


class ITSSAdmin(admin.ModelAdmin):
    list_display = ('id', 'classification', 'item')


admin.site.register(Material, MaterialAdmin)
admin.site.register(MaterialPage)
admin.site.register(MaterialSentence)
admin.site.register(MaterialWord, MaterialWordAdmin)
admin.site.register(ITSS, ITSSAdmin)
admin.site.register(Mapping)
admin.site.register(Method)
admin.site.register(CorrectMap)
admin.site.register(Evaluation)
admin.site.register(Dictionary)

# Register your models here.
