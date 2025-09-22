import time
import json
from datetime import datetime
from availability_checker import AmazonAvailabilityChecker

class ProductMonitor:
    def __init__(self, products_file='products_to_monitor.json'):
        self.checker = AmazonAvailabilityChecker()
        self.products_file = products_file
        self.results_file = 'monitoring_history.json'
        
    def load_products(self):
        """Load products to monitor from JSON file"""
        try:
            with open(self.products_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            # Create sample products file
            sample_products = {
                "products": [
                    {
                        "name": "Echo Dot (5th Gen)",
                        "url": "https://www.amazon.com/dp/B09B8V1LZ3",
                        "target_price": 50.0,
                        "notify_when_available": True
                    },
                    {
                        "name": "Kindle Paperwhite",
                        "url": "https://www.amazon.com/dp/B08KTZ8249",
                        "target_price": 100.0,
                        "notify_when_available": True
                    }
                ]
            }
            with open(self.products_file, 'w') as f:
                json.dump(sample_products, f, indent=2)
            print(f"Created sample products file: {self.products_file}")
            return sample_products
    
    def save_monitoring_history(self, results):
        """Save monitoring results to history file"""
        try:
            with open(self.results_file, 'r') as f:
                history = json.load(f)
        except FileNotFoundError:
            history = {"monitoring_sessions": []}
        
        session = {
            "timestamp": datetime.now().isoformat(),
            "results": results
        }
        
        history["monitoring_sessions"].append(session)
        
        # Keep only last 100 sessions
        if len(history["monitoring_sessions"]) > 100:
            history["monitoring_sessions"] = history["monitoring_sessions"][-100:]
        
        with open(self.results_file, 'w') as f:
            json.dump(history, f, indent=2)
    
    def check_price_alert(self, current_price_str, target_price):
        """Check if current price meets target price criteria"""
        try:
            # Extract numeric price from string
            import re
            price_match = re.search(r'[\d.]+', current_price_str.replace(',', ''))
            if price_match:
                current_price = float(price_match.group())
                return current_price <= target_price
        except:
            pass
        return False
    
    def monitor_once(self):
        """Run one monitoring cycle"""
        products_data = self.load_products()
        products = products_data.get('products', [])
        
        if not products:
            print("No products to monitor. Add products to products_to_monitor.json")
            return []
        
        print(f"Monitoring {len(products)} products...")
        
        results = []
        for product in products:
            print(f"Checking: {product['name']}")
            
            result = self.checker.check_availability(product['url'])
            result['product_name'] = product['name']
            result['target_price'] = product.get('target_price')
            result['notify_when_available'] = product.get('notify_when_available', False)
            
            # Check alerts
            alerts = []
            if result['status'] == 'success':
                if result['available'] and product.get('notify_when_available'):
                    alerts.append("AVAILABLE")
                
                if (product.get('target_price') and 
                    self.check_price_alert(result.get('price', ''), product['target_price'])):
                    alerts.append("PRICE_TARGET_MET")
            
            result['alerts'] = alerts
            results.append(result)
            
            # Display result
            if result['status'] == 'success':
                status_icon = "✓" if result['available'] else "✗"
                alert_text = f" 🚨 {', '.join(alerts)}" if alerts else ""
                print(f"  {status_icon} {result['availability_text']} - ${result['price']}{alert_text}")
            else:
                print(f"  ✗ Error: {result['error']}")
            
            time.sleep(2)  # Respectful delay
        
        self.save_monitoring_history(results)
        return results
    
    def continuous_monitor(self, interval_minutes=30):
        """Run continuous monitoring with specified interval"""
        print(f"Starting continuous monitoring (checking every {interval_minutes} minutes)")
        print("Press Ctrl+C to stop")
        
        try:
            while True:
                print(f"\n{'='*50}")
                print(f"Monitoring cycle at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                print(f"{'='*50}")
                
                results = self.monitor_once()
                
                # Check for any alerts
                alerts_found = any(result.get('alerts', []) for result in results)
                if alerts_found:
                    print("\n🚨 ALERTS DETECTED!")
                    for result in results:
                        if result.get('alerts'):
                            print(f"  {result['product_name']}: {', '.join(result['alerts'])}")
                
                print(f"\nNext check in {interval_minutes} minutes...")
                time.sleep(interval_minutes * 60)
                
        except KeyboardInterrupt:
            print("\nMonitoring stopped by user")

def main():
    monitor = ProductMonitor()
    
    print("Amazon Product Monitor")
    print("=" * 30)
    print("1. Run single check")
    print("2. Start continuous monitoring")
    
    choice = input("\nEnter your choice (1 or 2): ").strip()
    
    if choice == "1":
        monitor.monitor_once()
    elif choice == "2":
        interval = input("Enter monitoring interval in minutes (default: 30): ").strip()
        try:
            interval = int(interval) if interval else 30
        except ValueError:
            interval = 30
        monitor.continuous_monitor(interval)
    else:
        print("Invalid choice. Running single check...")
        monitor.monitor_once()

if __name__ == "__main__":
    main()
