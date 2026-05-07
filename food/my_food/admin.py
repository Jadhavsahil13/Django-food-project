from django.contrib import admin
from django.db import models
from django.forms import Textarea
from .models import User, Dish, Category, Restaurant, Menu, Profile


# --- User Admin ---
class UserAdmin(admin.ModelAdmin):
    list_display = ('username', 'first_name', 'last_name', 'email', 'role', 'is_staff', 'is_active')
    search_fields = ('username', 'first_name', 'last_name', 'email')
    list_filter = ('role', 'is_staff', 'is_active')
    ordering = ('username',)

admin.site.register(User, UserAdmin)


# --- Restaurant Admin ---
class RestaurantAdmin(admin.ModelAdmin):
    list_display = ('name', 'owner', 'created_at')
    search_fields = ('name', 'owner__username', 'owner__email')
    list_filter = ('created_at',)
    ordering = ('name',)

admin.site.register(Restaurant, RestaurantAdmin)


# --- Category Admin ---
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)
    ordering = ('name',)

admin.site.register(Category, CategoryAdmin)


# --- Dish Admin ---
class DishAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'category', 'availability')
    search_fields = ('name', 'category__name')
    list_filter = ('category', 'availability')
    ordering = ('name',)

admin.site.register(Dish, DishAdmin)


# --- Menu Admin ---
class MenuAdmin(admin.ModelAdmin):
    list_display = ('title', 'restaurant')
    search_fields = ('title', 'restaurant__name')
    list_filter = ('restaurant',)
    ordering = ('title',)
    filter_horizontal = ('dishes',)  # lets you pick multiple dishes easily in admin

admin.site.register(Menu, MenuAdmin)


# --- Profile Admin ---
@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user_full_name', 'user_email', 'phone')
    search_fields = ('user__first_name', 'user__last_name', 'user__email', 'phone')
    readonly_fields = ('user_full_name', 'user_email')
    formfield_overrides = {
        models.TextField: {
            'widget': Textarea(attrs={'rows': 3}),
        },
    }

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        formfield = super().formfield_for_dbfield(db_field, request, **kwargs)
        if db_field.name in ('address', 'bio') and hasattr(formfield, 'widget'):
            # Make address and bio textareas smaller in admin
            attrs = getattr(formfield.widget, 'attrs', {})
            attrs.update({'rows': 2, 'style': 'max-width: 520px; width: 100%;'})
            formfield.widget = Textarea(attrs=attrs)
        return formfield

    def user_full_name(self, obj):
        return obj.user.get_full_name() or obj.user.username
    user_full_name.short_description = 'Name'

    def user_email(self, obj):
        return obj.user.email
    user_email.short_description = 'Email'

