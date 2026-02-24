from typing import Dict, Any

class SelectorRegistry:
    @staticmethod
    def get_selectors(url: str) -> Dict[str, str]:
        """
        Detects the domain and returns the appropriate selectors.
        """
        if "zeptonow.com" in url or "zepto" in url:
            return {
                "title": '[data-slot-id="ProductName"]',
                "price": '[data-slot-id="EdlpPrice"] span:first-child',
                "image": 'img[alt="Product Image"], [data-slot-id="ProductImage"] img',
                "availability": '[data-is-out-of-stock="true"]',
                "platform": "Zepto"
            }
        elif "blinkit.com" in url or "blinkit" in url:
            return {
                "title": 'div > div > div.tw-text-700', 
                "price": 'div.tw-text-900', # Common price class in cards
                "image": 'img[src*="/products/"]',
                "platform": "Blinkit"
            }
        elif "amazon" in url:
            return {
                "title": "#productTitle",
                "price": "span.a-offscreen",
                "platform": "amazon"
            }
        elif "flipkart" in url:
            return {
                "title": "span.B_NuCI",
                "price": "div._30jeq3._16Jk6d",
                "platform": "flipkart"
            }
        
        # Default selectors
        return {
            "title": "h1",
            "price": ".price, .a-price, [data-price]",
            "platform": "generic"
        }
