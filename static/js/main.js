/**
 * RecipeVerse - Main JavaScript
 * High-performance UI logic with detailed culinary data.
 */

// 1. SMOOTH SCROLL FOR "GET STARTED" BUTTON
function scrollToFeatures() {
    const featuresSection = document.getElementById("features");
    if (featuresSection) {
        featuresSection.scrollIntoView({ 
            behavior: "smooth",
            block: "start" 
        });
    }
}

// 2. RECIPE DATABASE - Accurate Images & Professional Instructions
const recipes = {
    pizza: {
        title: "Margherita Pizza",
        country: "IT",
        img: "https://images.unsplash.com/photo-1513104890138-7c749659a591",
        prep: "30 min",
        cook: "10 min",
        serves: "4",
        desc: "The quintessential Neapolitan pizza featuring the colors of the Italian flag: red tomatoes, white mozzarella, and green basil on a thin, charred crust.",
        ingredients: ["500g Type 00 flour", "325ml warm water", "7g active dry yeast", "400g San Marzano tomatoes", "250g fresh mozzarella", "Fresh basil leaves", "Extra virgin olive oil", "Sea salt"],
        steps: "1. DOUGH: Dissolve yeast in warm water, mix with flour and salt. Knead for 10 mins until elastic. Let rise for 2 hours.\n2. SAUCE: Hand-crush the tomatoes in a bowl and season with a pinch of salt and a drizzle of oil.\n3. ASSEMBLY: Stretch dough into a thin circle. Spread a thin layer of sauce, leaving a 1-inch border for the crust.\n4. BAKE: Tear mozzarella and place on top. Bake at your oven's highest setting (250°C+) until the crust is charred and cheese is bubbly."
    },
    biryani: {
        title: "Hyderabadi Biryani",
        country: "IN",
        img: "https://images.unsplash.com/photo-1633945274405-b6c8069047b0", // Reliable high-quality Hyderabadi Biryani
        prep: "45 min",
        cook: "1 hour",
        serves: "6",
        desc: "A royal Mughal dish cooked in the 'Kacchi' style, where raw marinated meat is steamed together with partially cooked long-grain rice.",
        ingredients: ["1kg Aged Basmati rice", "1kg Chicken pieces", "200g Thick yogurt", "2 tbsp Ginger-Garlic paste", "3 large Fried onions (Birista)", "Saffron soaked in milk", "Fresh Mint & Cilantro", "Whole spices (Cardamom, Cloves, Shahi Jeera)"],
        steps: "1. MARINATION: Mix meat with yogurt, ginger-garlic paste, chili powder, and spices. Refrigerate for at least 3 hours.\n2. RICE: Wash rice and soak for 30 mins. Boil in water with whole spices until only 70% cooked (it should still have a bite). Drain immediately.\n3. LAYERING: In a heavy-bottomed pot, layer the marinated meat, then sprinkle fried onions and herbs. Spread the rice over it evenly.\n4. DUM: Pour saffron milk and ghee over the rice. Seal the lid with dough and cook on low heat (Dum) for 45 mins to trap all flavors."
    },
    sushi: {
        title: "Salmon Nigiri",
        country: "JP",
        img: "https://images.unsplash.com/photo-1579871494447-9811cf80d66c",
        prep: "40 min",
        cook: "20 min",
        serves: "2",
        desc: "Masterful balance of seasoned vinegared rice topped with premium slices of raw Atlantic salmon.",
        ingredients: ["2 cups Sushi rice", "Sushi vinegar (rice vinegar + sugar + salt)", "Fresh Sashimi-grade Salmon", "Wasabi paste", "Pickled ginger", "Soy sauce"],
        steps: "1. RICE: Wash rice until water runs clear. Cook and while warm, gently fold in sushi vinegar using a wooden spatula.\n2. SLICING: Slice the salmon against the grain into uniform 2-inch rectangles.\n3. FORMING: Wet your hands with water. Take a small amount of rice and shape into a firm oval.\n4. ASSEMBLY: Dab a tiny amount of wasabi on the salmon and press firmly onto the rice oval. Serve with ginger and soy sauce."
    },
    tacos: {
        title: "Carnitas Tacos",
        country: "MX",
        img: "https://images.unsplash.com/photo-1565299585323-38d6b0865b47",
        prep: "20 min",
        cook: "3 hours",
        serves: "4",
        desc: "Slow-braised pork shoulder shredded and seared until crispy, served in warm corn tortillas with vibrant salsa.",
        ingredients: ["1.5kg Pork shoulder", "Corn tortillas", "Diced white onion", "Fresh Cilantro", "Limes", "Dried Oregano", "Orange juice", "Garlic cloves"],
        steps: "1. BRAISING: Cube pork and simmer with garlic and orange juice for 3 hours until tender.\n2. CRISPING: Shred the meat and fry in its own fat in a hot pan until the edges are golden and crispy.\n3. TORTILLAS: Warm corn tortillas on a dry griddle until pliable.\n4. ASSEMBLY: Fill tortillas with pork and top with plenty of onions, cilantro, and fresh lime juice."
    },
    dimsum: {
        title: "Shrimp Dumplings",
        country: "CN",
        img: "https://images.unsplash.com/photo-1496116218417-1a781b1c416c",
        prep: "50 min",
        cook: "10 min",
        serves: "3",
        desc: "Classic Cantonese Har Gow: delicate, translucent steamed dumplings filled with juicy, seasoned shrimp.",
        ingredients: ["Wheat starch & Corn starch", "Fresh chopped Shrimp", "Minced bamboo shoots", "Sesame oil", "White pepper", "Soy sauce", "Pinch of Sugar"],
        steps: "1. FILLING: Mix shrimp with bamboo, sesame oil, and pepper. Let sit for 20 mins.\n2. WRAPPER: Mix wheat and corn starch with boiling water to form a dough. Roll into paper-thin circles.\n3. PLEATING: Place filling in the center. Carefully pleat the wrapper (aim for 7-10 pleats) to seal.\n4. STEAM: Steam in a bamboo basket for 8 minutes until the skin becomes translucent."
    },
    croissant: {
        title: "Butter Croissant",
        country: "FR",
        img: "https://images.unsplash.com/photo-1555507036-ab1f4038808a",
        prep: "12 hours",
        cook: "20 min",
        serves: "8",
        desc: "Iconic French pastry defined by its flaky, buttery layers and golden, crisp exterior.",
        ingredients: ["500g Bread flour", "High-quality European butter", "Dry Yeast", "Whole milk", "Granulated Sugar", "Fine Salt", "Egg wash"],
        steps: "1. DOUGH: Create a yeast dough and chill overnight.\n2. LAMINATION: Pound butter into a flat square. Fold the dough over the butter and roll it out. Fold it like a letter. Repeat 3 times, chilling between each fold.\n3. SHAPING: Roll out to a large rectangle, cut into long triangles, and roll up from the base.\n4. BAKE: Proof for 2 hours. Brush with egg wash and bake at 200°C until deep golden brown."
    },
    padthai: {
        title: "Pad Thai",
        country: "TH",
        img: "https://tastythriftytimely.com/wp-content/uploads/2021/08/Homemade-Pad-Thai-You-Need-To-Try-3.jpg",
        prep: "20 min",
        cook: "15 min",
        serves: "2",
        desc: "Thailand's famous stir-fry: rice noodles tossed in a tangy tamarind sauce with shrimp and crushed peanuts.",
        ingredients: ["Flat rice noodles", "Shrimp", "Tamarind paste", "Fish sauce", "Palm sugar", "Roasted Peanuts", "Fresh Bean sprouts", "Tofu cubes", "Fresh Lime"],
        steps: "1. NOODLES: Soak noodles in warm water until pliable. Drain.\n2. SAUCE: Whisk tamarind paste, fish sauce, and palm sugar together in a bowl.\n3. WOK: Heat oil in a wok. Fry tofu and shrimp. Push to the side and scramble two eggs.\n4. FINISH: Add noodles and sauce. Stir-fry vigorously on high heat until the sauce is absorbed. Garnish with peanuts and sprouts."
    },
    paella: {
        title: "Seafood Paella",
        country: "ES",
        img: "https://images.unsplash.com/photo-1534080564607-317f53c84242",
        prep: "20 min",
        cook: "35 min",
        serves: "4",
        desc: "Vibrant Spanish saffron-infused rice cooked in a wide pan with a variety of fresh Mediterranean seafood.",
        ingredients: ["Short-grain Bomba rice", "Saffron threads", "Large Shrimp", "Mussels", "Calamari rings", "Red bell peppers", "Rich Seafood stock", "Garlic"],
        steps: "1. SOFRITO: Sauté peppers and garlic in a paella pan with olive oil.\n2. RICE: Add rice and stir to coat in oil. Pour in seafood stock infused with saffron.\n3. SIMMER: Do NOT stir the rice. Let it simmer on medium-low heat for 15 mins.\n4. SOCARRAT: Arrange seafood on top. Cook until liquid is absorbed and you hear a slight crackling sound (the caramelized rice crust at the bottom)."
    }
};

// 3. MODAL FUNCTIONS
function openRecipe(key) {
    const data = recipes[key];
    if (!data) return;

    // Set Header & Image
    document.getElementById("recipeTitle").innerText = data.title;
    document.getElementById("modalBadge").innerText = data.country;
    document.getElementById("modalImg").style.backgroundImage = `url('${data.img}')`;

    // Set Meta Info
    document.getElementById("prepTime").innerText = data.prep;
    document.getElementById("cookTime").innerText = data.cook;
    document.getElementById("serves").innerText = data.serves;

    // Set Description & Steps
    document.getElementById("recipeDesc").innerText = data.desc;
    document.getElementById("recipeText").innerText = data.steps;

    // Populate Ingredients List
    const list = document.getElementById("ingredientsList");
    list.innerHTML = ""; 
    data.ingredients.forEach(item => {
        const li = document.createElement("li");
        li.innerText = item;
        list.appendChild(li);
    });

    // Display Modal
    const modal = document.getElementById("recipeModal");
    modal.style.display = "flex";
    document.body.style.overflow = "hidden"; // Prevent background scroll
}

function closeRecipe() {
    const modal = document.getElementById("recipeModal");
    modal.style.display = "none";
    document.body.style.overflow = "auto"; // Restore background scroll
}

// 4. GLOBAL CLICK HANDLER
window.onclick = function(event) {
    const modal = document.getElementById("recipeModal");
    if (event.target === modal) {
        closeRecipe();
    }
}

// 5. PERFORMANCE OPTIMIZED SCROLL REVEAL
const revealObserver = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
        if (entry.isIntersecting) {
            entry.target.style.opacity = "1";
            entry.target.style.transform = "translateY(0)";
            revealObserver.unobserve(entry.target);
        }
    });
}, { 
    threshold: 0.1,
    rootMargin: "0px 0px -50px 0px" 
});

document.addEventListener("DOMContentLoaded", () => {
    const itemsToReveal = document.querySelectorAll('.feature-card, .food-card');
    itemsToReveal.forEach(item => {
        item.style.opacity = "0";
        item.style.transform = "translateY(30px)";
        item.style.transition = "all 0.6s cubic-bezier(0.165, 0.84, 0.44, 1)";
        revealObserver.observe(item);
    });
});
// Function for Get Started Button
function goToLogin() {
    window.location.href = "/login/";
}

// Ensure your index.html button uses this:
// <button class="get-started-btn" onclick="goToLogin()">Get Started</button>