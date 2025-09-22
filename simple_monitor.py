import time
from datetime import datetime
from amazon_checker import check_amazon_product, display_results, save_results_to_file

def monitor_products(urls, check_interval_minutes=30, max_checks=None):
    """
    Monitor Amazon products continuously
    
    Args:
        urls: List of Amazon product URLs to monitor
        check_interval_minutes: Minutes between checks (default: 30)
        max_checks: Maximum number of checks (None for infinite)
    """
    
    print(f"🔄 Starting continuous monitoring...")
    print(f"📊 Products to monitor: {len(urls)}")
    print(f"⏰ Check interval: {check_interval_minutes} minutes")
    print(f"🛑 Press Ctrl+C to stop monitoring")
    print("=" * 60)
    
    check_count = 0
    
    try:
        while True:
            check_count += 1
            
            print(f"\n🔍 CHECK #{check_count}")
            print(f"🕐 Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            print("-" * 40)
            
            # Check all products
            results = []
            for i, url in enumerate(urls, 1):
                print(f"[{i}/{len(urls)}] Checking product...")
                result = check_amazon_product(url)
                results.append(result)
                
                # Show quick status
                if result['status'] == 'success':
                    status = "✅ Available" if result['available'] else "❌ Out of stock"
                    print(f"    {result['title'][:40]}... - {status}")
                else:
                    print(f"    Error checking product")
                
                # Small delay between products
                if i < len(urls):
                    time.sleep(2)
            
            # Check for newly available products
            newly_available = []
            for result in results:
                if result['status'] == 'success' and result['available']:
                    newly_available.append(result)
            
            if newly_available:
                print(f"\n🚨 ALERT: {len(newly_available)} product(s) are available!")
                for product in newly_available:
                    print(f"  ✅ {product['title'][:50]}...")
                    print(f"     Price: {product['price']}")
                    print(f"     URL: {product['url']}")
            
            # Save results with timestamp
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'monitor_results_check_{check_count}_{timestamp}.json'
            save_results_to_file(results, filename)
            
            # Check if we've reached max checks
            if max_checks and check_count >= max_checks:
                print(f"\n✅ Completed {max_checks} checks. Monitoring stopped.")
                break
            
            # Wait for next check
            print(f"\n⏳ Next check in {check_interval_minutes} minutes...")
            print(f"💤 Sleeping until {(datetime.now().timestamp() + check_interval_minutes * 60)}")
            
            time.sleep(check_interval_minutes * 60)
    
    except KeyboardInterrupt:
        print(f"\n\n🛑 Monitoring stopped by user after {check_count} checks")
        print("✅ All results have been saved to files")

def main():
    """Main function for the monitoring script"""
    
    print("🔄 Amazon Product Monitor")
    print("=" * 40)
    
    # Get URLs from user
    urls = []
    print("Enter Amazon product URLs to monitor:")
    print("(Press Enter with empty line when finished)")
    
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
        print("❌ No URLs provided. Exiting...")
        return
    
    # Get monitoring settings
    try:
        interval = input(f"\nCheck interval in minutes (default: 30): ").strip()
        interval = int(interval) if interval else 30
        
        max_checks_input = input("Maximum number of checks (press Enter for unlimited): ").strip()
        max_checks = int(max_checks_input) if max_checks_input else None
        
    except ValueError:
        print("Invalid input. Using default settings...")
        interval = 30
        max_checks = None
    
    # Start monitoring
    monitor_products(urls, interval, max_checks)

if __name__ == "__main__":
    main()
