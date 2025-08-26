from recipe_scraper import scrape_recipe_from_url
import json

# Test URLs - try different sites
test_urls = [
    "https://dinnerthendessert.com/korean-beef-sloppy-joes/?fbclid=IwY2xjawMYkcZleHRuA2FlbQIxMABicmlkETFWWGluZXhqMzNnYzhqQW9qAR7eKfU5aF7aVE6y7P_5SpsH7v4OZWWdmw9gHnOT-PCYFiN8nCGNRT1Z9fLwJw_aem_66on5Z8xetxKEbGDQIXLYA",
    "https://www.tasteofhome.com/recipes/homemade-pizza/",
    "https://www.foodnetwork.com/recipes/alton-brown/chocolate-chip-cookies-recipe-1947746",
    "https://www.simplyrecipes.com/recipes/chocolate_chip_cookies/"
]

for i, test_url in enumerate(test_urls, 1):
    print(f"\nTest {i}: {test_url}")
    print("-" * 80)
    
    result = scrape_recipe_from_url(test_url)
    
    if result.get('error'):
        print(f"❌ Error: {result['error']}")
        continue
    else:
        print("✅ Success! Recipe data extracted:")
        print(f"Name: {result.get('Name', 'N/A')}")
        print(f"Category: {result.get('Category', 'N/A')}")
        print(f"Image: {result.get('Image', 'N/A')}")
        
        ingredients = result.get('Ingredients', '')
        if ingredients:
            print(f"Ingredients (first 200 chars): {ingredients[:200]}...")
        else:
            print("Ingredients: None found")
            
        directions = result.get('Directions', '')
        if directions:
            print(f"Directions (first 200 chars): {directions[:200]}...")
        else:
            print("Directions: None found")
        
        # If we found a working recipe, break out of the loop
        if result.get('Name'):
            print(f"\n🎉 Successfully tested scraper with {test_url}")
            break
        
print("\nTesting complete!")
