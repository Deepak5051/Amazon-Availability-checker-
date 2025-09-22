import requests
from bs4 import BeautifulSoup
import time
import json
from urllib.parse import urlparse
import re

class AmazonAvailabilityChecker:
    def __init__(self):
        self.session = requests.Session()
        # Set headers to mimic a real browser
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
    
    def extract_asin_from_url(self, url):
        """Extract ASIN (Amazon Standard Identification Number) from Amazon URL"""
        # Pattern to match ASIN in various Amazon URL formats
        asin_pattern = r'/([A-Z0-9]{10})(?:[/?]|$)'
        match = re.search(asin_pattern, url)
        if match:
            return match.group(1)
        return None
    
    def check_availability(self, product_url):
        """Check if a product is available on Amazon"""
        try:
            # Add delay to be respectful to the server
            time.sleep(1)
            
            response = self.session.get(product_url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract product title
            title_element = soup.find('span', {'id': 'productTitle'})
            title = title_element.get_text().strip() if title_element else "Unknown Product"
            
            # Extract ASIN
            asin = self.extract_asin_from_url(product_url)
            
            # Check various availability indicators
            availability_info = self._check_availability_indicators(soup)
            
            # Extract price information
            price_info = self._extract_price_info(soup)
            
            result = {
                'title': title,
                'asin': asin,
                'url': product_url,
                'available': availability_info['available'],
                'availability_text': availability_info['text'],
                'price': price_info,
                'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
                'status': 'success'
            }
            
            return result
            
        except requests.RequestException as e:
            return {
                'url': product_url,
                'status': 'error',
                'error': f"Request failed: {str(e)}",
                'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
            }
        except Exception as e:
            return {
                'url': product_url,
                'status': 'error',
                'error': f"Parsing failed: {str(e)}",
                'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
            }
    
    def _check_availability_indicators(self, soup):
        """Check various elements that indicate product availability"""
        # Common availability indicators
        availability_selectors = [
            '#availability span',
            '#availability .a-color-success',
            '#availability .a-color-price',
            '#availability .a-color-state',
            '.a-color-success',
            '.a-color-price'
        ]
        
        availability_text = ""
        available = False
        
        for selector in availability_selectors:
            element = soup.select_one(selector)
            if element:
                availability_text = element.get_text().strip()
                break
        
        # Check for common availability phrases
        if availability_text:
            availability_lower = availability_text.lower()
            if any(phrase in availability_lower for phrase in ['in stock', 'available', 'ships from']):
                available = True
            elif any(phrase in availability_lower for phrase in ['out of stock', 'unavailable', 'currently unavailable']):
                available = False
        
        # Check for "Add to Cart" button as another indicator
        add_to_cart = soup.find('input', {'id': 'add-to-cart-button'})
        if add_to_cart and not add_to_cart.get('disabled'):
            available = True
        
        return {
            'available': available,
            'text': availability_text or "Status unknown"
        }
    
    def _extract_price_info(self, soup):
        """Extract price information from the product page"""
        price_selectors = [
            '.a-price-whole',
            '.a-price .a-offscreen',
            '#price_inside_buybox',
            '.a-color-price'
        ]
        
        for selector in price_selectors:
            price_element = soup.select_one(selector)
            if price_element:
                price_text = price_element.get_text().strip()
                # Clean up price text
                price_text = re.sub(r'[^\d.,]', '', price_text)
                if price_text:
                    return price_text
        
        return "Price not found"
    
    def check_multiple_products(self, urls):
        """Check availability for multiple products"""
        results = []
        
        print(f"Checking availability for {len(urls)} products...")
        
        for i, url in enumerate(urls, 1):
            print(f"Checking product {i}/{len(urls)}...")
            result = self.check_availability(url)
            results.append(result)
            
            # Add delay between requests to be respectful
            if i < len(urls):
                time.sleep(2)
        
        return results
    
    def save_results(self, results, filename='availability_results.json'):
        """Save results to a JSON file"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        print(f"Results saved to {filename}")

def main():
    # Example usage
    checker = AmazonAvailabilityChecker()
    
    # Example Amazon product URLs (replace with actual product URLs)
    sample_urls = [
        "https://www.amazon.com/dp/B08N5WRWNW",  # Example Echo Dot
        "https://www.amazon.com/dp/B0BSHF7WHW",  # Example Kindle
    ]
    
    print("Amazon Product Availability Checker")
    print("=" * 40)
    
    # Check single product
    print("\n1. Checking single product:")
    if sample_urls:
        result = checker.check_availability(sample_urls[0])
        print(f"Product: {result.get('title', 'Unknown')}")
        print(f"Available: {result.get('available', 'Unknown')}")
        print(f"Status: {result.get('availability_text', 'Unknown')}")
        print(f"Price: {result.get('price', 'Unknown')}")
    
    # Check multiple products
    print("\n2. Checking multiple products:")
    results = checker.check_multiple_products(sample_urls)
    
    # Display results
    print("\nResults Summary:")
    print("-" * 50)
    for result in results:
        if result['status'] == 'success':
            print(f"✓ {result['title'][:50]}...")
            print(f"  Available: {result['available']}")
            print(f"  Status: {result['availability_text']}")
            print(f"  Price: {result['price']}")
        else:
            print(f"✗ Error checking {result['url']}")
            print(f"  Error: {result['error']}")
        print()
    
    # Save results
    checker.save_results(results)
    
    print("Availability check completed!")

if __name__ == "__main__":
    main()
