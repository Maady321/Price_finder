import asyncio
import random
import time
from typing import Dict, Optional, TypedDict
from playwright.async_api import async_playwright, Browser, BrowserContext, Page
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from app.core.logger import logger

class ScrapeResult(TypedDict):
    success: bool
    name: Optional[str]
    price: Optional[float]
    currency: str
    in_stock: bool
    image_url: Optional[str]
    category: Optional[str]
    brand: Optional[str]
    error: Optional[str]
    response_time_ms: int

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/119.0"
]

class ScraperEngine:
    def __init__(self):
        self.timeout = 30000 # 30 seconds

    def _get_random_ua(self) -> str:
        return random.choice(USER_AGENTS)

    async def _clean_price(self, price_str: Optional[str]) -> Optional[float]:
        if not price_str:
            return None
        try:
            # Handle formats like "₹1,299", "Rs. 450", "49.00"
            clean_str = "".join(c for c in price_str if c.isdigit() or c == '.')
            # If multiple dots exist (e.g. from bad extraction), take the first valid part
            if clean_str.count('.') > 1:
                parts = clean_str.split('.')
                clean_str = f"{parts[0]}.{parts[1]}"
            return float(clean_str)
        except (ValueError, TypeError):
            return None

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10),
        retry=retry_if_exception_type(Exception),
        reraise=True
    )
    async def scrape_product(self, url: str, selectors: Dict[str, str]) -> ScrapeResult:
        start_time = time.time()
        result: ScrapeResult = {
            "success": False,
            "name": None,
            "price": None,
            "currency": selectors.get("currency", "INR"),
            "in_stock": True,
            "image_url": None,
            "category": selectors.get("platform", "Generic"),
            "brand": None,
            "error": None,
            "response_time_ms": 0
        }

        browser: Optional[Browser] = None
        context: Optional[BrowserContext] = None
        
        try:
            # Random delay before scraping to avoid bot detection
            await asyncio.sleep(random.uniform(1.5, 3.5))
            
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                context = await browser.new_context(
                    user_agent=self._get_random_ua(),
                    viewport={'width': 1920, 'height': 1080}
                )
                page = await context.new_page()
                
                logger.info(f"Scraping attempt for URL: {url}")
                
                # Navigate with timeout
                response = await page.goto(url, wait_until="domcontentloaded", timeout=self.timeout)
                
                if response and response.status >= 400:
                    raise Exception(f"HTTP Error: {response.status}")

                # Extraction logic
                name_element = await page.query_selector(selectors.get("title", "h1"))
                price_element = await page.query_selector(selectors.get("price", ".price"))
                image_element = await page.query_selector(selectors.get("image", "img[data-main-image], img.product-image"))

                result["name"] = await name_element.text_content() if name_element else None
                raw_price = await price_element.text_content() if price_element else None
                result["price"] = await self._clean_price(raw_price)

                # Extract image URL
                if image_element:
                    result["image_url"] = await image_element.get_attribute("src")
                
                # Availability check using selector if provided
                avail_selector = selectors.get("availability")
                if avail_selector:
                    avail_element = await page.query_selector(avail_selector)
                    if avail_element:
                        result["in_stock"] = False
                else:
                    # Fallback to simple heuristic
                    page_text = await page.content()
                    if any(x in page_text.lower() for x in ["out of stock", "currently unavailable", "notify me"]):
                        result["in_stock"] = False

                result["success"] = True
                logger.info(f"Successfully scraped: {result['name']} - Price: {result['price']}")

        except Exception as e:
            error_msg = str(e)
            logger.error(f"Scraper error for {url}: {error_msg}")
            result["error"] = error_msg
        finally:
            if context: await context.close()
            if browser: await browser.close()
            
            result["response_time_ms"] = int((time.time() - start_time) * 1000)
            
        return result

scraper_engine = ScraperEngine()
