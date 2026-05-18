from django.contrib import admin

from .models import (
    Category,
    Product,
    Comment,
    Profile
)

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = (
        'user',
        'is_moderator',
        'is_banned'
    )

    list_editable = (
        'is_moderator',
        'is_banned'
    )

admin.site.register(Category)
admin.site.register(Product)
admin.site.register(Comment)
