from django.db import models
from django.contrib.auth.models import User

# --- SEARCHABLE GLOBAL RECIPES ---
class Recipe(models.Model):
    """Public recipes available for all users to search."""
    DIET_CHOICES = [
        ('Veg', 'Vegetarian'),
        ('Non-Veg', 'Non-Vegetarian'),
    ]

    title = models.CharField(max_length=200)
    country = models.CharField(max_length=100)
    image_url = models.URLField()
    ingredients = models.TextField() 
    cooking_time = models.IntegerField(default=30) 
    instructions = models.TextField()
    diet_type = models.CharField(
        max_length=10, 
        choices=DIET_CHOICES, 
        default='Veg'
    )
    
    # Nutritional Macros (Added for AI Meal Planner)
    calories = models.IntegerField(default=0)  # Total kcal per serving
    protein = models.FloatField(default=0.0)   # in grams
    carbs = models.FloatField(default=0.0)     # in grams
    fats = models.FloatField(default=0.0)      # in grams

    def __str__(self):
        return self.title

# --- PRIVATE CULINARY JOURNAL ---
class PrivateRecipe(models.Model):
    """Personal recipes with media uploads."""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    about = models.TextField(blank=True, null=True) 
    cook_time = models.CharField(max_length=50, blank=True, null=True) 
    servings = models.IntegerField(default=1) 
    ingredients = models.TextField() 
    instructions = models.TextField() 
    image = models.ImageField(upload_to='private_recipes/', blank=True, null=True) 
    video = models.FileField(upload_to='private_videos/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} (Private - {self.user.username})"

# --- COOKWORLD SOCIAL POSTS ---
class PublicPost(models.Model):
    """Social media posts shared to CookWorld."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="public_posts")
    title = models.CharField(max_length=200)
    about = models.TextField()
    ingredients = models.TextField()
    instructions = models.TextField()
    image = models.ImageField(upload_to='public_posts/', blank=True, null=True)
    video = models.FileField(upload_to='public_videos/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    # MCA Project Value Add: Real-time Like System
    likes = models.ManyToManyField(User, related_name="post_likes", blank=True)

    @property
    def total_likes(self):
        return self.likes.count()

    def __str__(self):
        return f"{self.title} by {self.user.username}"

# --- NEW: SOCIAL COMMENTS ---
class Comment(models.Model):
    """Comments on public posts."""
    post = models.ForeignKey(PublicPost, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Comment by {self.user.username} on {self.post.title}"

# --- FOLLOW SYSTEM ---
class Follower(models.Model):
    """Social connection between users for personal feed logic."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="following")
    followed_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="followers")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'followed_user')

    def __str__(self):
        return f"{self.user.username} follows {self.followed_user.username}"

# --- INVENTORY MANAGEMENT ---
class IngredientInventory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    price_per_unit = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    stock_quantity = models.FloatField(default=0.0) 
    unit = models.CharField(max_length=20, default='kg')

    def __str__(self):
        return f"{self.name} ({self.stock_quantity} {self.unit} available)"

# --- MEAL PLANNER ---
class MealPlan(models.Model):
    MEAL_TYPES = [
        ('Breakfast', 'Breakfast'),
        ('Lunch', 'Lunch'),
        ('Snacks', 'Snacks'),
        ('Dinner', 'Dinner'),
    ]
    
    DAYS = [
        ('Monday', 'Monday'), ('Tuesday', 'Tuesday'), ('Wednesday', 'Wednesday'),
        ('Thursday', 'Thursday'), ('Friday', 'Friday'), ('Saturday', 'Saturday'), ('Sunday', 'Sunday'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE)
    day = models.CharField(max_length=20, choices=DAYS)
    meal_type = models.CharField(max_length=20, choices=MEAL_TYPES)
    servings = models.IntegerField(default=4) 
    is_guest_dish = models.BooleanField(default=False) 
    date_added = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.day} - {self.meal_type}"

# --- USER PROFILE (For AI Meal Planner Goals) ---
class UserProfile(models.Model):
    GOAL_CHOICES = [
        ('Weight Loss', 'Weight Loss'),
        ('Maintenance', 'Maintenance'),
        ('Muscle Gain', 'Muscle Gain'),
    ]
    DIET_PREF_CHOICES = [
        ('Veg', 'Vegetarian'),
        ('Non-Veg', 'Non-Vegetarian'),
        ('Both', 'Both'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    goal_type = models.CharField(max_length=20, choices=GOAL_CHOICES, default='Maintenance')
    target_calories = models.IntegerField(default=2000)
    diet_preference = models.CharField(max_length=10, choices=DIET_PREF_CHOICES, default='Both')
    pantry_items = models.TextField(blank=True, null=True, default='')

    def __str__(self):
        return f"{self.user.username} Profile - {self.goal_type} ({self.target_calories} kcal)"