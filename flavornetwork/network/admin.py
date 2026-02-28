from django.contrib import admin
from .models import (
    Profile, Recipe, Comment, Rating,
    Challenge, RecipeChallenge, Favorite,
    Cookbook, Message,
)


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'culinary_preferences')
    search_fields = ('user__username',)


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'status', 'publication_date')
    list_filter = ('status',)
    search_fields = ('title', 'user__username')


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('user', 'recipe', 'publication_date')
    list_filter = ('publication_date',)


@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    list_display = ('user', 'recipe', 'score')


@admin.register(Challenge)
class ChallengeAdmin(admin.ModelAdmin):
    list_display = ('title', 'start_date', 'end_date')
    list_filter = ('start_date', 'end_date')


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ('user', 'recipe')


@admin.register(Cookbook)
class CookbookAdmin(admin.ModelAdmin):
    list_display = ('user', 'title')


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('sender', 'receiver', 'timestamp')


admin.site.register(RecipeChallenge)
