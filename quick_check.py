from amazon_checker import check_amazon_product

def quick_check():
    """Quick single product check"""
    
    print("🚀 Quick Amazon Product Check")
    print("=" * 35)
    
    url = input("Enter Amazon product URL: ").strip()
    
    if not url:
        print("❌ No URL provided!")
        return
    
    if "amazon.com" not in url:
        print("❌ Please enter a valid Amazon URL!")
        return
    
    print(f"\n🔍 Checking product...")
    result = check_amazon_product(url)
    
    print("\n" + "=" * 60)
    print("📊 RESULT")
    print("=" * 60)
    
    print(f"Product: {result['title']}")
    print(f"URL: {result['url']}")
    
    if result['status'] == 'success':
        status_icon = "✅" if result['available'] else "❌"
        print(f"Available: {status_icon} {result['available']}")
        print(f"Status: {result['availability_text']}")
        print(f"Price: {result['price']}")
    else:
        print(f"Status: ❌ {result['availability_text']}")
    
    print(f"Checked: {result['timestamp']}")

if __name__ == "__main__":
    quick_check()
