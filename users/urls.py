from django.urls import path
from . import views

urlpatterns = [
    # Auth & Home
    path('', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),

    # Recipes & Private Cookbook
    path('search/', views.search_view, name='recipe_search'),
    path('cookbook/', views.cookbook_view, name='cookbook'),
    path('cookbook/create/', views.create_recipe_view, name='create_recipe'), 
    path('cookbook/edit/<int:recipe_id>/', views.edit_recipe_view, name='edit_recipe'),
    
    # --- COOK WORLD (SOCIAL) FEATURES ---
    path('cook-world/', views.cookbook_world_view, name='cook_world'),
    path('cook-world/my-world/', views.my_world_view, name='my_world_posts'),
    path('cook-world/search-authors/', views.search_authors_view, name='search_users'),
    
    # Public Profile Path
    path('profile/<str:username>/', views.public_profile_view, name='public_profile'),

    # --- SOCIAL ACTIONS ---
    path('follow/<str:username>/', views.toggle_follow, name='toggle_follow'),
    
    # NEW: Add Comment Action
    path('comment/<int:post_id>/', views.add_comment, name='add_comment'),
    
    # Trigger to copy a private recipe to the public feed
    path('share/<int:recipe_id>/', views.share_to_world, name='share_recipe'),
    
    # AJAX handler for the Like button
    path('like/<int:post_id>/', views.toggle_like, name='toggle_like'),
    
    # Handler to remove a post from the public feed
    path('cook-world/delete/<int:post_id>/', views.delete_public_post, name='delete_public_post'),

    # Action Handlers (Private)
    path('add-private-recipe/', views.add_private_recipe, name='add_private_recipe'),
    path('delete-recipe/<int:recipe_id>/', views.delete_private_recipe, name='delete_recipe'),
    
    # Meal Planner & AI Generator
    path('meal-planner/', views.meal_plan_view, name='meal_plan'), 
    path('meal-planner/generate/', views.generate_weekly_plan, name='generate_weekly_plan'),
    path('meal-planner/update/', views.update_meal_plan, name='update_meal_plan'),

    # AI Recipe Generator
    path('ai-generator/', views.ai_recipe_generator_view, name='ai_generator'),
]