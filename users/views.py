from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.db.models import Sum, F
from django.views.decorators.http import require_POST
import random
import re
from .models import Recipe, MealPlan, PrivateRecipe, IngredientInventory, PublicPost, Follower, Comment, UserProfile

# --- HOME & SEARCH ---

def home(request):
    """Renders the landing page."""
    return render(request, 'index.html')

def search_view(request):
    """Handles recipe searching and filtering from the global database."""
    query = request.GET.get('q', '')
    country_filter = request.GET.get('country', '')
    time_filter = request.GET.get('time', '')
    diet_filter = request.GET.get('diet', '')

    recipes = Recipe.objects.all()

    if query:
        recipes = recipes.filter(title__icontains=query)
    if country_filter and country_filter != 'All':
        recipes = recipes.filter(country__iexact=country_filter)
    if time_filter:
        if time_filter == "61":
            recipes = recipes.filter(cooking_time__gt=60)
        else:
            recipes = recipes.filter(cooking_time__lte=int(time_filter))
    if diet_filter and diet_filter != 'Both':
        recipes = recipes.filter(diet_type=diet_filter)

    countries = Recipe.objects.values_list('country', flat=True).distinct().order_by('country')

    context = {
        'recipes': recipes,
        'countries': countries,
        'query': query,
        'selected_country': country_filter,
        'selected_time': time_filter,
        'selected_diet': diet_filter,
    }
    return render(request, 'search.html', context)


# --- PRIVATE COOKBOOK ---

@login_required
def cookbook_view(request):
    """Renders the user's private gallery."""
    private_recipes = PrivateRecipe.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'cookbook.html', {'private_recipes': private_recipes})

@login_required
def create_recipe_view(request):
    """Renders the professional full-screen editor."""
    return render(request, 'create_recipe.html', {'is_edit': False})

@login_required
def edit_recipe_view(request, recipe_id):
    """Renders the editor filled with existing recipe data."""
    recipe = get_object_or_404(PrivateRecipe, id=recipe_id, user=request.user)
    ingredients_list = recipe.ingredients.split(', ') if recipe.ingredients else []
    instructions_list = recipe.instructions.split(' | ') if recipe.instructions else []
    
    context = {
        'recipe': recipe,
        'ingredients_list': ingredients_list,
        'instructions_list': instructions_list,
        'is_edit': True 
    }
    return render(request, 'create_recipe.html', context)

@login_required
def add_private_recipe(request):
    """Handles creating/updating private recipes and instant public sharing."""
    if request.method == 'POST':
        recipe_id = request.POST.get('recipe_id') 
        title = request.POST.get('title')
        about = request.POST.get('about')
        cook_time = request.POST.get('cook_time')
        servings = request.POST.get('servings', '1')
        servings = int(servings) if servings.isdigit() else 1

        go_public = request.POST.get('go_public') == "true"
        ingredients_list = request.POST.getlist('ingredients')
        instructions_list = request.POST.getlist('instructions')

        ingredients_str = ", ".join(filter(None, ingredients_list))
        instructions_str = " | ".join(filter(None, instructions_list))
        
        image_file = request.FILES.get('image')
        video_file = request.FILES.get('video')

        if recipe_id:
            recipe = get_object_or_404(PrivateRecipe, id=recipe_id, user=request.user)
            recipe.title, recipe.about, recipe.cook_time = title, about, cook_time
            recipe.servings, recipe.ingredients, recipe.instructions = servings, ingredients_str, instructions_str
            if image_file: recipe.image = image_file
            if video_file: recipe.video = video_file
            recipe.save()
        else:
            recipe = PrivateRecipe.objects.create(
                user=request.user, title=title, about=about, cook_time=cook_time,
                servings=servings, ingredients=ingredients_str, instructions=instructions_str,
                image=image_file, video=video_file
            )

        if go_public:
            if PublicPost.objects.filter(user=request.user, title=title).exists():
                messages.warning(request, f"'{title}' is already live in Cook World!")
                return redirect('cook_world')

            PublicPost.objects.create(
                user=request.user, title=title, about=about,
                ingredients=ingredients_str, instructions=instructions_str,
                image=recipe.image, video=recipe.video
            )
            messages.success(request, f"'{title}' has been published to Cook World!")
            return redirect('cook_world')

        messages.success(request, "Recipe saved to your Cookbook.")
        return redirect('cookbook')
    return redirect('create_recipe')

@login_required
def delete_private_recipe(request, recipe_id):
    recipe = get_object_or_404(PrivateRecipe, id=recipe_id, user=request.user)
    recipe.delete()
    messages.info(request, "Recipe removed from your private collection.")
    return redirect('cookbook')


# --- COOK WORLD (SOCIAL) ---

@login_required
def cookbook_world_view(request):
    """Global social feed showing everyone's public posts."""
    public_posts = PublicPost.objects.all().order_by('-created_at')
    return render(request, 'cook_world.html', {'public_posts': public_posts, 'active_tab': 'explore'})

@login_required
def my_world_view(request):
    """Filtered feed showing only the user's public shares."""
    my_posts = PublicPost.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'cook_world.html', {'public_posts': my_posts, 'active_tab': 'my_world'})

@login_required
def search_authors_view(request):
    """Search for other users by username."""
    query = request.GET.get('username', '')
    authors = User.objects.filter(username__icontains=query) if query else []
    return render(request, 'cook_world.html', {'authors': authors, 'query': query, 'active_tab': 'explore'})

@login_required
def public_profile_view(request, username):
    """View to display a specific user's public recipes and stats."""
    author = get_object_or_404(User, username=username)
    author_posts = PublicPost.objects.filter(user=author).order_by('-created_at')
    is_following = Follower.objects.filter(user=request.user, followed_user=author).exists()
    
    context = {
        'author': author,
        'public_posts': author_posts,
        'is_following': is_following,
        'active_tab': 'search' 
    }
    return render(request, 'public_profile.html', context)

@login_required
def toggle_follow(request, username):
    """Logic to follow or unfollow a specific user."""
    target_user = get_object_or_404(User, username=username)
    if target_user != request.user:
        follow_rel, created = Follower.objects.get_or_create(user=request.user, followed_user=target_user)
        if not created:
            follow_rel.delete()
            messages.info(request, f"Unfollowed {username}")
        else:
            messages.success(request, f"Now following {username}")
    return redirect('public_profile', username=username)

@login_required
def add_comment(request, post_id):
    """Handles adding a comment to a public post."""
    if request.method == 'POST':
        post = get_object_or_404(PublicPost, id=post_id)
        content = request.POST.get('content')
        if content:
            Comment.objects.create(post=post, user=request.user, content=content)
            messages.success(request, "Comment posted successfully!")
    return redirect('cook_world')

@login_required
def share_to_world(request, recipe_id):
    recipe = get_object_or_404(PrivateRecipe, id=recipe_id, user=request.user)
    if PublicPost.objects.filter(user=request.user, title=recipe.title).exists():
        messages.warning(request, f"You have already shared '{recipe.title}' with the world!")
        return redirect('cookbook')

    PublicPost.objects.create(
        user=request.user, title=recipe.title, about=recipe.about,
        ingredients=recipe.ingredients, instructions=recipe.instructions,
        image=recipe.image, video=recipe.video
    )
    messages.success(request, f"'{recipe.title}' is now public!")
    return redirect('cook_world')

@login_required
def delete_public_post(request, post_id):
    post = get_object_or_404(PublicPost, id=post_id, user=request.user)
    post.delete()
    messages.success(request, "Post removed from Cook World.")
    return redirect('my_world_posts')

@login_required
def toggle_like(request, post_id):
    post = get_object_or_404(PublicPost, id=post_id)
    if post.likes.filter(id=request.user.id).exists():
        post.likes.remove(request.user)
        liked = False
    else:
        post.likes.add(request.user)
        liked = True
    return JsonResponse({'liked': liked, 'count': post.total_likes})


# --- MEAL PLANNER & CORE AI LOGIC ---

@login_required
def meal_plan_view(request):
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST' and 'update_profile' in request.POST:
        profile.goal_type = request.POST.get('goal_type', 'Maintenance')
        profile.target_calories = int(request.POST.get('target_calories', 2000))
        profile.diet_preference = request.POST.get('diet_preference', 'Both')
        profile.save()
        messages.success(request, "Nutritional goals updated successfully!")
        return redirect('meal_plan')

    user_plan = MealPlan.objects.filter(user=request.user).order_by('day')
    inventory = IngredientInventory.objects.all()
    
    # Calculate daily summaries
    days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    daily_summaries = []
    
    for day in days:
        day_meals = user_plan.filter(day=day, is_guest_dish=False)
        total_cal = sum(m.recipe.calories * m.servings for m in day_meals if m.recipe.calories)
        total_pro = sum(m.recipe.protein * m.servings for m in day_meals if m.recipe.protein)
        total_car = sum(m.recipe.carbs * m.servings for m in day_meals if m.recipe.carbs)
        total_fat = sum(m.recipe.fats * m.servings for m in day_meals if m.recipe.fats)
        
        daily_summaries.append({
            'day_name': day,
            'calories': total_cal,
            'protein': round(total_pro, 1),
            'carbs': round(total_car, 1),
            'fats': round(total_fat, 1),
            'progress': min(100, int((total_cal / profile.target_calories) * 100)) if profile.target_calories > 0 else 0
        })

    # Weekly Grocery List Aggregation
    grocery_raw = {}
    qty_re = re.compile(r'^([\d\.\/]+)\s*([a-zA-Z]+)?\s*(.*)$')
    
    for meal in user_plan:
        if meal.recipe.ingredients:
            items = [i.strip().lower() for i in meal.recipe.ingredients.split(',')]
            for item in items:
                if not item: continue
                match = qty_re.match(item)
                
                qty = 1.0
                unit = "item"
                name = item.capitalize()
                
                if match:
                    qty_str, parsed_unit, rest_name = match.groups()
                    try:
                        if '/' in qty_str:
                            num, den = qty_str.split('/', 1)
                            qty = float(num)/float(den)
                        else:
                            qty = float(qty_str)
                    except ValueError:
                        qty = 1.0
                        
                    parsed_unit = (parsed_unit or "").lower()
                    rest_name = (rest_name or "").strip().capitalize()
                    
                    if parsed_unit in ['kg', 'kilogram', 'kilograms', 'kgs']:
                        qty *= 1000.0; unit = 'g'
                    elif parsed_unit in ['g', 'gram', 'grams', 'gm', 'gms']:
                        unit = 'g'
                    elif parsed_unit in ['l', 'liter', 'liters', 'litre', 'litres']:
                        qty *= 1000.0; unit = 'ml'
                    elif parsed_unit in ['ml', 'milliliter', 'milliliters', 'mls']:
                        unit = 'ml'
                    elif parsed_unit in ['packet', 'packets', 'pkt', 'pkts', 'pack']:
                        unit = 'packet'
                    elif parsed_unit in ['piece', 'pieces', 'pcs', 'pc']:
                        unit = 'piece'
                    elif parsed_unit in ['bunch', 'bunches']:
                        unit = 'bunch'
                    elif parsed_unit in ['cup', 'cups', 'c']:
                        qty *= 200.0; unit = 'g'
                    elif parsed_unit in ['tbsp', 'tablespoon', 'tablespoons']:
                        qty *= 15.0; unit = 'g'
                    elif parsed_unit in ['tsp', 'teaspoon', 'teaspoons']:
                        qty *= 5.0; unit = 'g'
                    else:
                        unit = 'item'
                        if parsed_unit:
                            name = (parsed_unit.capitalize() + " " + rest_name).strip()
                        else:
                            name = rest_name
                            
                    if unit != 'item' and rest_name:
                        name = rest_name
                
                # Default for "salt to taste" etc.
                if not match and not any(c.isdigit() for c in item):
                    unit = "as needed"
                    
                total_qty = qty * meal.servings
                
                key = f"{name}|{unit}"
                if key in grocery_raw:
                    grocery_raw[key]['qty'] += total_qty
                else:
                    grocery_raw[key] = {'name': name, 'qty': total_qty, 'unit': unit}
    
    # Format for template
    grocery_list = []
    for k, v in grocery_raw.items():
        qty = v['qty']
        unit = v['unit']
        
        if unit == 'g' and qty >= 1000:
            qty = qty / 1000.0
            unit = 'kg'
        elif unit == 'ml' and qty >= 1000:
            qty = qty / 1000.0
            unit = 'Liter'
            
        qty_display = int(qty) if qty.is_integer() else round(qty, 2)
        
        if unit == "as needed":
             display_str = "As needed"
        elif unit == "item":
             display_str = f"{qty_display}"
        else:
             display_str = f"{qty_display} {unit}"
             
        grocery_list.append({
            "name": v['name'], 
            "display": display_str,
            "sort_qty": qty_display
        })
        
    grocery_list = sorted(grocery_list, key=lambda x: str(x["name"]))

    grocery_list = sorted(grocery_list, key=lambda x: str(x["name"]))

    pantry_str = profile.pantry_items or ""
    pantry_list = [i.strip().capitalize() for i in re.split(r'[,\n\r]+', pantry_str) if i.strip()]

    context = {
        'profile': profile,
        'user_plan': user_plan,
        'daily_summaries': daily_summaries,
        'pantry_list': pantry_list,
        'default_pantry': pantry_str,
        'grocery_list': grocery_list,
        'days': days,
        'meal_types': ['Breakfast', 'Lunch', 'Snacks', 'Dinner']
    }
    return render(request, 'meal_plan.html', context)

@login_required
@require_POST
def generate_weekly_plan(request):
    """AI Generation Logic for 7-Day Meal Matrix"""
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    
    gen_type = request.POST.get('gen_type', 'surprise')
    pantry_items = request.POST.get('pantry_items', '')
    
    # Clear current week
    MealPlan.objects.filter(user=request.user).delete()
    
    # 1. Filter by Diet Preference
    available_recipes = Recipe.objects.all()
    if profile.diet_preference != 'Both':
        available_recipes = available_recipes.filter(diet_type=profile.diet_preference)
        
    available_recipes = list(available_recipes)
    if not available_recipes:
        messages.error(request, "Not enough recipes match your diet preference to generate a plan.")
        return redirect('meal_plan')

    # Apply constraint based on gen_type
    if gen_type == 'pantry' and pantry_items:
        # Save exact input to profile for persistence
        profile.pantry_items = pantry_items
        profile.save()
        
        user_items = [i.strip().lower() for i in re.split(r'[,\n\r]+', pantry_items) if i.strip()]
        scored_recipes = []
        for r in available_recipes:
            r_ing = r.ingredients.lower()
            score = sum(1 for item in user_items if item in r_ing)
            if score > 0:
                scored_recipes.append((score, r))
        
        if scored_recipes:
            scored_recipes.sort(key=lambda x: x[0], reverse=True)
            pool_source = [r for score, r in scored_recipes]
            # Take top 50% or at least top 10 matches
            pool_source = pool_source[:max(10, len(pool_source)//2)]
            msg = "AI generated a new tracking plan perfectly matching your provided pantry list!"
        else:
            messages.warning(request, "We couldn't find recipes matching those specific ingredients, so we generated a surprise plan instead.")
            pool_source = available_recipes
            msg = f"AI generated a new Surprise 7-Day Matrix optimized for {profile.goal_type}."
    else:
        pool_source = available_recipes
        msg = f"AI generated a new Surprise 7-Day Matrix optimized for {profile.goal_type}."
        
    days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    meal_types = ['Breakfast', 'Lunch', 'Snacks', 'Dinner']
    
    last_used = None
    
    for day in days:
        daily_cals = 0
        for m_type in meal_types:
            # Ensure no immediate repetition
            valid_pool = [r for r in pool_source if r != last_used]
            if not valid_pool: valid_pool = available_recipes # strict fallback
            
            selected_recipe = random.choice(valid_pool)
            last_used = selected_recipe
            
            # Simple Dynamic Servings to try to reach goals (rough estimation)
            servings = 1
            if selected_recipe.calories and daily_cals + selected_recipe.calories < profile.target_calories:
                 if m_type in ['Lunch', 'Dinner']:
                     servings = 2 # Boost servings for main meals if under goal
            
            MealPlan.objects.create(
                user=request.user,
                recipe=selected_recipe,
                day=day,
                meal_type=m_type,
                servings=servings
            )
            if selected_recipe.calories:
                daily_cals += (selected_recipe.calories * servings)

    messages.success(request, msg)
    return redirect('meal_plan')

@login_required
@require_POST
def update_meal_plan(request):
    """AJAX endpoint to update servings or guest status dynamically"""
    meal_id = request.POST.get('meal_id')
    servings = int(request.POST.get('servings', 1))
    is_guest = request.POST.get('is_guest') == 'true'
    
    meal = get_object_or_404(MealPlan, id=meal_id, user=request.user)
    meal.servings = max(1, servings)
    meal.is_guest_dish = is_guest
    meal.save()
    
    return JsonResponse({'status': 'success'})

def login_view(request):
    if request.method == 'POST':
        u, p = request.POST.get('username'), request.POST.get('password')
        user = authenticate(username=u, password=p)
        if user:
            login(request, user)
            return redirect('recipe_search')
        messages.error(request, "Invalid username or password.")
    return render(request, 'login.html')

def register_view(request):
    if request.method == 'POST':
        f, e, u = request.POST.get('fullname'), request.POST.get('email'), request.POST.get('username')
        p, cp = request.POST.get('password'), request.POST.get('confirm_password')
        if p == cp:
            if User.objects.filter(username=u).exists():
                messages.error(request, "Username is already taken.")
            else:
                User.objects.create_user(username=u, email=e, password=p, first_name=f)
                messages.success(request, "Account created! Please sign in.")
                return redirect('login')
        else:
            messages.error(request, "Passwords do not match.")
    return render(request, 'register.html')

def logout_view(request):
    logout(request)
    return redirect('home')

@login_required
def ai_recipe_generator_view(request):
    generated_recipe = None
    error = None
    ingredients = ""
    language = "English"
    
    if request.method == 'POST':
        ingredients = request.POST.get('ingredients', '').strip()
        language = request.POST.get('language', 'English')
        
        if ingredients:
            try:
                import os
                
                api_key = os.environ.get('GEMINI_API_KEY', '')

                if not api_key:
                    first_ing = ingredients.split(',')[0].title().strip()
                    if not first_ing:
                        first_ing = "Surprise"
                        
                    ing_list_html = "".join([f"<li>{i.strip().capitalize()}</li>" for i in ingredients.split(',') if i.strip()])
                    
                    if language == "Malayalam":
                        generated_recipe = f"<h3>✨ മാജിക് {first_ing} സ്പെഷ്യൽ ✨</h3><br><strong>ആവശ്യമായ സാധനങ്ങൾ:</strong><ul>{ing_list_html}<li>2 ടേബിൾ സ്പൂൺ ഒലിവ് എണ്ണ</li><li>ആവശ്യത്തിന് ഉപ്പും കുരുമുളകും</li><li>അലങ്കരിക്കാൻ കുറച്ച് മല്ലിയില (നിർബന്ധമില്ല)</li></ul><br><strong>തയ്യാറാക്കുന്ന വിധം:</strong><ol><li class='mb-2'><strong>തയ്യാറെടുപ്പുകൾ:</strong> ആദ്യം എല്ലാ സാധനങ്ങളും കഴുകി വൃത്തിയാക്കി മുറിച്ചുവെക്കുക.</li><li class='mb-2'><strong>ചൂടാക്കുക:</strong> ഒരു പാൻ അടുപ്പത്ത് വെച്ച് ചൂടാകുമ്പോൾ 2 ടേബിൾ സ്പൂൺ ഒലിവ് എണ്ണ ഒഴിക്കുക.</li><li class='mb-2'><strong>വഴറ്റുക:</strong> വേവാൻ കൂടുതൽ സമയമെടുക്കുന്ന സാധനങ്ങൾ ആദ്യം ഇട്ട് 3-5 മിനിറ്റ് നന്നായി വഴറ്റുക.</li><li class='mb-2'><strong>വേവിക്കുക:</strong> ബാക്കിയുള്ള എല്ലാ ചേരുവകളും ചേർത്ത് നന്നായി ഇളക്കി വേവിച്ചെടുക്കുക.</li><li class='mb-2'><strong>രുചി നോക്കുക:</strong> ആവശ്യത്തിന് ഉപ്പും കുരുമുളക് പൊടിയും ചേർത്ത് ചൂടോടെ വിളമ്പുക. നിങ്ങളുടെ മാജിക് വിഭവം റെഡി!</li></ol>"
                    elif language == "Tamil":
                        generated_recipe = f"<h3>✨ மேஜிக் {first_ing} சிறப்பு ✨</h3><br><strong>தேவையான பொருட்கள்:</strong><ul>{ing_list_html}<li>2 தேக்கரண்டி ஆலிவ் எண்ணெய்</li><li>சுவைக்கு ஏற்ப உப்பு மற்றும் மிளகு</li><li>விரும்பினால்: அலங்கரிக்க புதிய மூலிகைகள்</li></ul><br><strong>செய்முறை:</strong><ol><li class='mb-2'><strong>தயாரிப்பு:</strong> முதலில் அனைத்து காய்கறிகள் மற்றும் பொருட்களை கழுவி வெட்டி தயார் நிலையில் வைக்கவும்.</li><li class='mb-2'><strong>பாத்திரத்தை சூடாக்கவும்:</strong> ஒரு பெரிய பாத்திரத்தை மிதமான சூட்டில் வைக்கவும். 2 தேக்கரண்டி ஆலிவ் எண்ணெய் சேர்த்து சூடாக்கவும்.</li><li class='mb-2'><strong>வதக்கவும்:</strong> முதலில் கடினமான பொருட்களை சேர்த்து 3-5 நிமிடங்கள் வதக்கவும்.</li><li class='mb-2'><strong>முக்கிய பொருட்கள்:</strong> மீதமுள்ள பொருட்களை சேர்த்து எல்லாமே சீராக வேகும் வரை நன்றாக வதக்கவும்.</li><li class='mb-2'><strong>சுவை சேர்க்கவும்:</strong> உங்களுக்கு தேவையான அளவு உப்பு, மிளகு சேர்த்து சூடாக பரிமாறவும். உங்கள் சுவையான உணவு தயார்!</li></ol>"
                    elif language == "Hindi":
                        generated_recipe = f"<h3>✨ जादुई {first_ing} डिलाइट ✨</h3><br><strong>आवश्यक सामग्री:</strong><ul>{ing_list_html}<li>2 बड़े चम्मच जैतून का तेल</li><li>स्वादानुसार नमक और काली मिर्च</li><li>सजावट के लिए ताज़ा जड़ी-बूटियाँ (वैकल्पिक)</li></ul><br><strong>बनाने की विधि:</strong><ol><li class='mb-2'><strong>तैयारी:</strong> सबसे पहले अपनी सभी सामग्री को धोकर और काटकर तैयार कर लें।</li><li class='mb-2'><strong>पैन गरम करें:</strong> मध्यम आँच पर एक बड़ा पैन या कड़ाही रखें। 2 बड़े चम्मच जैतून का तेल डालकर गरम करें।</li><li class='mb-2'><strong>भूनें:</strong> सबसे पहले सख्त चीजों को डालें और 3-5 मिनट तक नरम होने तक भूनें।</li><li class='mb-2'><strong>मुख्य सामग्री पकाएं:</strong> अब बाकी सारी सामग्री डालकर अच्छी तरह मिलाएँ और पकने तक बीच-बीच में चलाते रहें।</li><li class='mb-2'><strong>स्वाद और परोसें:</strong> स्वादानुसार नमक और काली मिर्च डालें। गरमागरम परोसें और अपने शानदार भोजन का आनंद लें!</li></ol>"
                    else:
                        generated_recipe = f"<h3>✨ Magic {first_ing} Delight ✨</h3><br><strong>Ingredients You'll Need:</strong><ul>{ing_list_html}<li>2 tbsp Olive Oil</li><li>Salt and freshly ground Pepper to taste</li><li>Optional: Fresh herbs for garnish</li></ul><br><strong>Step-by-Step Preparation:</strong><ol><li class='mb-2'><strong>Prep Your Ingredients:</strong> Begin by washing, chopping, and organizing all your raw ingredients. Taking the time to prep makes cooking a breeze!</li><li class='mb-2'><strong>Heat the Pan:</strong> Place a large skillet or wok over medium-high heat. Add your 2 tablespoons of olive oil and let it warm up until it shimmers.</li><li class='mb-2'><strong>Sauté the Base:</strong> Add the heartiest of your ingredients first. Toss them gently in the pan for 3-5 minutes until they start to soften and release their aroma.</li><li class='mb-2'><strong>Cook the Main Ingredients:</strong> Incorporate the rest of your items. Stir frequently to ensure everything cooks evenly. Adjust the heat as necessary so nothing burns!</li><li class='mb-2'><strong>Season and Plate:</strong> Taste your creation and season perfectly with salt, pepper, and any available spices. Serve hot on a beautifully arranged plate. Enjoy your magical homemade meal!</li></ol>"
                else:
                    import google.generativeai as genai
                    genai.configure(api_key=api_key)
                    model = genai.GenerativeModel('gemini-2.5-flash')
                    prompt = f"Act as RecipeVerse, an expert AI culinary generator. Create a delicious recipe using these raw ingredients: {ingredients}. Write your entire response strictly in {language}. Format it beautifully in HTML tags (like <h3>, <strong>, <br>, <ul>, <li>, <ol>) so it can be directly rendered in a web page. Do not include markdown code block syntax like ```html."
                    response = model.generate_content(prompt)
                    generated_recipe = response.text.replace('```html', '').replace('```', '')
            except Exception as e:
                error = f"AI Generation Failed. Error: {str(e)}. If you haven't installed the package, run 'pip install google-generativeai'."
                
    return render(request, 'ai_generator.html', {
        'generated_recipe': generated_recipe,
        'ingredients': ingredients,
        'language': language,
        'error': error
    })