import requests
from bs4 import BeautifulSoup
import time
import json
from datetime import datetime

def check_amazon_product(url):
    """
    Check if an Amazon product is available
    Returns: dict with product info and availability status
    """
    
    # Headers to mimic a real browser request
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Accept-Language': 'en-US,en;q=0.9',
        'Accept-Encoding': 'gzip, deflate, br',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
    }
    
    try:
        print(f"Checking product: {url}")
        
        # Make request to Amazon
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        # Parse HTML content
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Extract product information
        product_info = extract_product_info(soup, url)
        
        print(f"✓ Successfully checked: {product_info['title'][:50]}...")
        return product_info
        
    except requests.RequestException as e:
        error_info = {
            'url': url,
            'title': 'Error - Could not fetch product',
            'available': False,
            'availability_text': f'Request failed: {str(e)}',
            'price': 'N/A',
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'status': 'error'
        }
        print(f"✗ Error checking product: {str(e)}")
        return error_info
    
    except Exception as e:
        error_info = {
            'url': url,
            'title': 'Error - Could not parse product',
            'available': False,
            'availability_text': f'Parsing failed: {str(e)}',
            'price': 'N/A',
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'status': 'error'
        }
        print(f"✗ Error parsing product: {str(e)}")
        return error_info

def extract_product_info(soup, url):
    """Extract product information from BeautifulSoup object"""
    
    # Get product title
    title_selectors = [
        '#productTitle',
        '.product-title',
        'h1.a-size-large'
    ]
    
    title = "Unknown Product"
    for selector in title_selectors:
        title_element = soup.select_one(selector)
        if title_element:
            title = title_element.get_text().strip()
            break
    
    # Check availability
    availability_info = check_availability_status(soup)
    
    # Get price
    price = extract_price(soup)
    
    # Create result dictionary
    result = {
        'url': url,
        'title': title,
        'available': availability_info['available'],
        'availability_text': availability_info['text'],
        'price': price,
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'status': 'success'
    }
    
    return result

def check_availability_status(soup):
    """Check if product is available based on page elements"""
    
    # Look for availability information
    availability_selectors = [
        '#availability span',
        '#availability .a-color-success',
        '#availability .a-color-price',
        '.a-color-success',
        '.a-color-price',
        '#availability'
    ]
    
    availability_text = ""
    
    # Try to find availability text
    for selector in availability_selectors:
        elements = soup.select(selector)
        for element in elements:
            text = element.get_text().strip()
            if text and len(text) > 0:
                availability_text = text
                break
        if availability_text:
            break
    
    # Determine if available based on text
    available = False
    if availability_text:
        text_lower = availability_text.lower()
        
        # Positive availability indicators
        positive_indicators = [
            'in stock',
            'available',
            'ships from',
            'add to cart',
            'buy now'
        ]
        
        # Negative availability indicators
        negative_indicators = [
            'out of stock',
            'unavailable',
            'currently unavailable',
            'temporarily out of stock',
            'not available'
        ]
        
        # Check for positive indicators
        if any(indicator in text_lower for indicator in positive_indicators):
            available = True
        elif any(indicator in text_lower for indicator in negative_indicators):
            available = False
    
    # Also check for "Add to Cart" button
    add_to_cart_button = soup.find('input', {'id': 'add-to-cart-button'})
    if add_to_cart_button and not add_to_cart_button.get('disabled'):
        available = True
    
    return {
        'available': available,
        'text': availability_text if availability_text else "Status unknown"
    }

def extract_price(soup):
    """Extract price from product page"""
    
    price_selectors = [
        '.a-price .a-offscreen',
        '.a-price-whole',
        '#price_inside_buybox',
        '.a-color-price',
        '.a-price'
    ]
    
    for selector in price_selectors:
        price_element = soup.select_one(selector)
        if price_element:
            price_text = price_element.get_text().strip()
            if price_text and '$' in price_text:
                return price_text
    
    return "Price not available"

def check_multiple_products(urls):
    """Check multiple products and return results"""
    
    results = []
    total_products = len(urls)
    
    print(f"\n🔍 Checking {total_products} products...")
    print("=" * 50)
    
    for i, url in enumerate(urls, 1):
        print(f"\n[{i}/{total_products}] ", end="")
        
        result = check_amazon_product(url)
        results.append(result)
        
        # Add delay between requests to be respectful
        if i < total_products:
            print("⏳ Waiting 3 seconds before next check...")
            time.sleep(3)
    
    return results

def display_results(results):
    """Display results in a formatted way"""
    
    print("\n" + "=" * 80)
    print("📊 AVAILABILITY CHECK RESULTS")
    print("=" * 80)
    
    available_count = 0
    
    for i, result in enumerate(results, 1):
        print(f"\n[{i}] {result['title'][:60]}...")
        print(f"    URL: {result['url']}")
        
        if result['status'] == 'success':
            status_icon = "✅" if result['available'] else "❌"
            print(f"    Status: {status_icon} {result['availability_text']}")
            print(f"    Price: {result['price']}")
            
            if result['available']:
                available_count += 1
        else:
            print(f"    Status: ❌ {result['availability_text']}")
        
        print(f"    Checked: {result['timestamp']}")
    
    # Summary
    print("\n" + "=" * 80)
    print("📈 SUMMARY")
    print("=" * 80)
    print(f"Total products checked: {len(results)}")
    print(f"Available products: {available_count}")
    print(f"Unavailable products: {len(results) - available_count}")
    print(f"Availability rate: {(available_count/len(results)*100):.1f}%")

def save_results_to_file(results, filename=None):
    """Save results to JSON file"""
    
    if filename is None:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'amazon_check_results_{timestamp}.json'
    
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Results saved to: {filename}")
        return filename
    
    except Exception as e:
        print(f"\n❌ Error saving results: {str(e)}")
        return None

def main():
    """Main function to run the Amazon product checker"""
    
    print("🛒 Amazon Product Availability Checker")
    print("=" * 50)
    
    # Example Amazon product URLs (replace with actual products you want to check)
    sample_urls = [
        "https://www.amazon.com/dp/B08N5WRWNW",  # Echo Dot example
        "https://www.amazon.com/dp/B0BSHF7WHW",  # Kindle example
        "https://www.amazon.com/dp/B09B8V1LZ3",  # Another Echo Dot
    ]
    
    print("\n📝 Sample URLs loaded:")
    for i, url in enumerate(sample_urls, 1):
        print(f"  {i}. {url}")
    
    # Ask user if they want to use sample URLs or input their own
    print("\nOptions:")
    print("1. Check sample products")
    print("2. Enter your own product URLs")
    
    choice = input("\nEnter your choice (1 or 2): ").strip()
    
    if choice == "2":
        urls = []
        print("\nEnter Amazon product URLs (press Enter with empty line to finish):")
        
        while True:
            url = input("URL: ").strip()
            if not url:
                break
            if "amazon.com" in url:
                urls.append(url)
                print(f"✓ Added: {url}")
            else:
                print("❌ Please enter a valid Amazon URL")
        
        if not urls:
            print("No valid URLs entered. Using sample URLs...")
            urls = sample_urls
    else:
        urls = sample_urls
    
    if not urls:
        print("❌ No URLs to check!")
        return
    
    # Check products
    results = check_multiple_products(urls)
    
    # Display results
    display_results(results)
    
    # Save results
    save_results_to_file(results)
    
    print("\n✅ Check completed!")

if __name__ == "__main__":
    main()
