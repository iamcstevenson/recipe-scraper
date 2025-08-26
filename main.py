from flask import Flask, request, jsonify
from recipe_scraper import scrape_recipe_from_url
import logging
import os

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

@app.route('/')
def home():
    """Simple home page to confirm the API is running"""
    return jsonify({
        "message": "Recipe Scraper API is running on Render!",
        "usage": "POST to /scrape with {'url': 'https://recipe-url.com'}"
    })

@app.route('/scrape', methods=['POST'])
def scrape_recipe():
    """
    Scrape recipe data from a URL
    Expects JSON: {"url": "https://recipe-url.com"}
    Returns JSON with recipe data
    """
    try:
        # Get JSON data from request
        data = request.get_json()
        
        if not data:
            return jsonify({
                "error": "No JSON data provided"
            }), 400
        
        url = data.get('url')
        if not url:
            return jsonify({
                "error": "No URL provided. Send JSON with 'url' field."
            }), 400
        
        logger.info(f"Scraping recipe from: {url}")
        
        # Scrape the recipe
        result = scrape_recipe_from_url(url)
        
        if result.get('error'):
            logger.error(f"Scraping error: {result['error']}")
            return jsonify(result), 400
        
        logger.info(f"Successfully scraped recipe: {result.get('Name', 'Unknown')}")
        return jsonify(result), 200
        
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        return jsonify({
            "error": f"Server error: {str(e)}"
        }), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Simple health check endpoint"""
    return jsonify({"status": "healthy"}), 200

if __name__ == '__main__':
    # Render sets PORT environment variable
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
