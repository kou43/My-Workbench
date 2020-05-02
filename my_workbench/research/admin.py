from django.contrib import admin
from .models import ITSSCategory, SmartSELecture, ITSSCategoryLectureByNLP, ITSSCategoryLectureByML, Dictionary, \
    CorrectMap, \
    UploadFile


class ITSSCategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'category')


admin.site.register(ITSSCategory, ITSSCategoryAdmin)


class SmartSELectureAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'number')


admin.site.register(SmartSELecture, SmartSELectureAdmin)

admin.site.register(ITSSCategoryLectureByNLP)
admin.site.register(ITSSCategoryLectureByML)
admin.site.register(Dictionary)
admin.site.register(CorrectMap)
admin.site.register(UploadFile)

# Register your models here.
