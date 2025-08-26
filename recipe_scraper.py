import requests
from bs4 import BeautifulSoup
import json
import re
from typing import Dict, List, Optional

class RecipeScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
    
    def scrape_recipe(self, url: str) -> Dict:
        """
        Scrape recipe data from a URL
        Returns a dictionary with Name, Category, Ingredients, Directions, Image
        """
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html5lib')
            
            # First, try to find JSON-LD structured data
            recipe_data = self._extract_json_ld(soup)
            
            if not recipe_data:
                # Fallback to HTML parsing
                recipe_data = self._extract_from_html(soup)
            
            # Ensure we have all required fields
            return self._format_recipe_data(recipe_data, url)
            
        except requests.RequestException as e:
            return {"error": f"Failed to fetch URL: {str(e)}"}
        except Exception as e:
            return {"error": f"Error processing recipe: {str(e)}"}
    
    def _extract_json_ld(self, soup: BeautifulSoup) -> Optional[Dict]:
        """Extract recipe data from JSON-LD structured data"""
        scripts = soup.find_all('script', type='application/ld+json')
        
        for script in scripts:
            try:
                data = json.loads(script.string)
                
                # Handle different JSON-LD structures
                if isinstance(data, list):
                    for item in data:
                        recipe = self._find_recipe_in_json(item)
                        if recipe:
                            return recipe
                else:
                    recipe = self._find_recipe_in_json(data)
                    if recipe:
                        return recipe
                        
            except (json.JSONDecodeError, TypeError):
                continue
        
        return None
    
    def _find_recipe_in_json(self, data: Dict) -> Optional[Dict]:
        """Recursively search for Recipe schema in JSON-LD data"""
        if not isinstance(data, dict):
            return None
            
        # Check if this is a Recipe schema
        schema_type = data.get('@type', '')
        if 'Recipe' in schema_type:
            return self._parse_json_ld_recipe(data)
        
        # Check nested structures
        for key, value in data.items():
            if isinstance(value, dict):
                recipe = self._find_recipe_in_json(value)
                if recipe:
                    return recipe
            elif isinstance(value, list):
                for item in value:
                    if isinstance(item, dict):
                        recipe = self._find_recipe_in_json(item)
                        if recipe:
                            return recipe
        
        return None
    
    def _parse_json_ld_recipe(self, recipe_json: Dict) -> Dict:
        """Parse JSON-LD recipe data"""
        # Extract name
        name = recipe_json.get('name', '')
        
        # Extract ingredients
        ingredients = []
        ingredients_raw = recipe_json.get('recipeIngredient', [])
        if isinstance(ingredients_raw, list):
            ingredients = [str(ingredient) for ingredient in ingredients_raw]
        
        # Extract instructions
        directions = []
        instructions_raw = recipe_json.get('recipeInstructions', [])
        for instruction in instructions_raw:
            if isinstance(instruction, dict):
                text = instruction.get('text', '') or instruction.get('name', '')
                if text:
                    directions.append(text)
            elif isinstance(instruction, str):
                directions.append(instruction)
        
        # Extract image
        image_url = ''
        image_data = recipe_json.get('image')
        if image_data:
            if isinstance(image_data, str):
                image_url = image_data
            elif isinstance(image_data, list) and image_data:
                first_image = image_data[0]
                if isinstance(first_image, str):
                    image_url = first_image
                elif isinstance(first_image, dict):
                    image_url = first_image.get('url', '')
            elif isinstance(image_data, dict):
                image_url = image_data.get('url', '')
        
        return {
            'name': name,
            'ingredients': ingredients,
            'directions': directions,
            'image': image_url
        }
    
    def _extract_from_html(self, soup: BeautifulSoup) -> Dict:
        """Fallback HTML parsing method"""
        # Try to extract recipe name from common patterns
        name = ''
        for selector in ['h1.recipe-title', 'h1[class*="title"]', '.recipe-header h1', 'h1']:
            element = soup.select_one(selector)
            if element:
                name = element.get_text().strip()
                break
        
        # Try to extract ingredients
        ingredients = []
        for selector in ['.recipe-ingredients li', '.ingredients li', '[class*="ingredient"]']:
            elements = soup.select(selector)
            if elements:
                ingredients = [el.get_text().strip() for el in elements]
                break
        
        # Try to extract directions
        directions = []
        for selector in ['.recipe-instructions li', '.instructions li', '[class*="instruction"]', '.directions li']:
            elements = soup.select(selector)
            if elements:
                directions = [el.get_text().strip() for el in elements]
                break
        
        # Try to extract image
        image_url = ''
        img_element = soup.select_one('.recipe-image img, .hero-image img, img[class*="recipe"]')
        if img_element:
            image_url = img_element.get('src', '') or img_element.get('data-src', '')
        
        return {
            'name': name,
            'ingredients': ingredients,
            'directions': directions,
            'image': image_url
        }
    
    def _format_recipe_data(self, recipe_data: Dict, original_url: str) -> Dict:
        """Format and validate recipe data for Google Sheets"""
        # Clean and format ingredients
        ingredients_text = ''
        if recipe_data.get('ingredients'):
            # Join ingredients with line breaks for better Google Sheets formatting
            ingredients_text = '\n'.join(recipe_data['ingredients'])
        
        # Clean and format directions
        directions_text = ''
        if recipe_data.get('directions'):
            # Number the steps and join with line breaks
            numbered_steps = [f"{i+1}. {step}" for i, step in enumerate(recipe_data['directions'])]
            directions_text = '\n'.join(numbered_steps)
        
        # Determine category (we'll default to empty and let user choose)
        category = ''
        
        # Clean image URL
        image_url = recipe_data.get('image', '')
        if image_url and not image_url.startswith('http'):
            # Handle relative URLs
            from urllib.parse import urljoin
            image_url = urljoin(original_url, image_url)
        
        return {
            'Name': recipe_data.get('name', '').strip(),
            'Category': category,
            'Ingredients': ingredients_text,
            'Directions': directions_text,
            'Image': image_url,
            'success': True
        }

def scrape_recipe_from_url(url: str) -> Dict:
    """Convenience function to scrape a recipe from a URL"""
    scraper = RecipeScraper()
    return scraper.scrape_recipe(url)
