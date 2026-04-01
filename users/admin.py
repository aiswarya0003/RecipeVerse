from django.contrib import admin
from django.utils.html import format_html
from .models import Recipe, PrivateRecipe, PublicPost, Follower, IngredientInventory, MealPlan, Comment

@admin.register(PublicPost)
class PublicPostAdmin(admin.ModelAdmin):
    """Admin interface for CookWorld social feed management."""
    list_display = ('thumbnail', 'title', 'user', 'created_at', 'get_likes')
    list_filter = ('created_at', 'user')
    search_fields = ('title', 'user__username', 'about')
    readonly_fields = ('created_at',)
    filter_horizontal = ('likes',)  # Added this to manage likes easily
    
    def get_likes(self, obj):
        return obj.total_likes
    get_likes.short_description = 'Likes Count'

    def thumbnail(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="width: 45px; height: 45px; border-radius: 8px; object-fit: cover;" />', obj.image.url)
        return format_html('<span style="color: #999;">No Media</span>')
    thumbnail.short_description = 'Preview'

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    """Admin interface for social comments."""
    list_display = ('user', 'post', 'content', 'created_at')
    list_filter = ('created_at', 'user')
    search_fields = ('content', 'user__username', 'post__title')

@admin.register(PrivateRecipe)
class PrivateRecipeAdmin(admin.ModelAdmin):
    """Admin interface for User Private Journals."""
    list_display = ('title', 'user', 'cook_time', 'servings', 'created_at')
    list_filter = ('user', 'created_at')
    search_fields = ('title', 'user__username')

@admin.register(Follower)
class FollowerAdmin(admin.ModelAdmin):
    """Admin interface to monitor social connections."""
    list_display = ('user', 'followed_user', 'created_at')
    search_fields = ('user__username', 'followed_user__username')

# Standard registration for other management models
admin.site.register(Recipe)
admin.site.register(IngredientInventory)
admin.site.register(MealPlan)
