"""
TikTok Crawler sử dụng Cookies từ browser thật
Phương pháp này giúp bypass detection tốt nhất!
"""

from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeout
import asyncio
import json
from datetime import datetime
import os

class TikTokCrawlerWithCookies:
    """
    TikTok Crawler sử dụng authenticated cookies
    """
    
    def __init__(self, cookies_file='cookies.json', headless=False):
        self.cookies_file = cookies_file
        self.headless = headless
        self.results = []
    
    def load_cookies(self):
        """Load cookies từ file"""
        try:
            with open(self.cookies_file, 'r', encoding='utf-8') as f:
                cookies = json.load(f)
            
            # Convert cookies format cho Playwright
            playwright_cookies = []
            for cookie in cookies:
                # Playwright cần format khác một chút
                pw_cookie = {
                    'name': cookie['name'],
                    'value': cookie['value'],
                    'domain': cookie['domain'],
                    'path': cookie['path'],
                    'secure': cookie.get('secure', False),
                    'httpOnly': cookie.get('httpOnly', False),
                }
                
                # Add expiration if exists
                if 'expirationDate' in cookie:
                    pw_cookie['expires'] = cookie['expirationDate']
                
                # Add sameSite if exists
                if 'sameSite' in cookie and cookie['sameSite'] != 'unspecified':
                    # Playwright accepts: 'Strict', 'Lax', 'None'
                    same_site_map = {
                        'strict': 'Strict',
                        'lax': 'Lax',
                        'no_restriction': 'None'
                    }
                    if cookie['sameSite'].lower() in same_site_map:
                        pw_cookie['sameSite'] = same_site_map[cookie['sameSite'].lower()]
                
                playwright_cookies.append(pw_cookie)
            
            print(f"✅ Loaded {len(playwright_cookies)} cookies from {self.cookies_file}")
            return playwright_cookies
            
        except FileNotFoundError:
            print(f"❌ Cookie file not found: {self.cookies_file}")
            print("💡 Please create cookies.json file first!")
            return []
        except Exception as e:
            print(f"❌ Error loading cookies: {e}")
            return []
    
    async def crawl_hashtag(self, hashtag, max_videos=10, max_scrolls=5):
        """
        Crawl videos từ hashtag với authenticated cookies
        """
        
        print(f"\n{'='*70}")
        print(f"🎯 TikTok Crawler - Authenticated Session")
        print(f"{'='*70}")
        print(f"📌 Hashtag: #{hashtag}")
        print(f"📊 Target: {max_videos} videos")
        print(f"🔄 Max scrolls: {max_scrolls}")
        print(f"{'='*70}\n")
        
        # Load cookies
        cookies = self.load_cookies()
        if not cookies:
            print("⚠️  No cookies loaded, continuing without authentication...")
            print("   (May get limited results or CAPTCHA)")
        
        async with async_playwright() as p:
            # Launch browser
            print("🌐 Launching browser...")
            browser = await p.chromium.launch(
                headless=self.headless,
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--disable-dev-shm-usage',
                ]
            )
            
            # Create context
            context = await browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                locale='vi-VN',
                timezone_id='Asia/Ho_Chi_Minh',
            )
            
            # Add cookies BEFORE navigating
            if cookies:
                await context.add_cookies(cookies)
                print("🍪 Cookies injected successfully!")
            
            # Hide webdriver
            await context.add_init_script("""
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined
                });
            """)
            
            page = await context.new_page()
            
            try:
                # Navigate to hashtag
                url = f"https://www.tiktok.com/tag/{hashtag}"
                print(f"🔗 Navigating to: {url}")
                
                response = await page.goto(url, wait_until='domcontentloaded', timeout=30000)
                print(f"✅ Response status: {response.status}")
                
                # Wait a bit for dynamic content
                print("⏳ Waiting for content to load...")
                await asyncio.sleep(5)
                
                # Check if logged in
                page_content = await page.content()
                if 'sessionid' in str(cookies):
                    print("✅ Authenticated session detected!")
                
                # Check for blocks
                if 'captcha' in page_content.lower():
                    print("❌ CAPTCHA detected!")
                    print("💡 Please solve CAPTCHA in browser (waiting 60s)...")
                    await asyncio.sleep(60)
                
                # Scroll to load videos
                print(f"\n📜 Scrolling to load more videos...")
                for i in range(max_scrolls):
                    await page.evaluate("window.scrollBy(0, 800)")
                    await asyncio.sleep(2.5)
                    print(f"   ⏬ Scroll {i+1}/{max_scrolls}")
                
                # Extract data
                print(f"\n📦 Extracting video data...\n")
                
                videos = await page.evaluate("""
                    () => {
                        const results = [];
                        
                        // Multiple selector strategies
                        const selectors = [
                            '[data-e2e="challenge-item"]',
                            '[data-e2e="search-card-item"]',
                            'div[class*="DivItemContainer"]',
                            'div[class*="video-feed"]'
                        ];
                        
                        let items = [];
                        for (const sel of selectors) {
                            items = document.querySelectorAll(sel);
                            if (items.length > 0) {
                                console.log(`Using selector: ${sel}, found ${items.length} items`);
                                break;
                            }
                        }
                        
                        items.forEach((item) => {
                            try {
                                // Find video link
                                const link = item.querySelector('a[href*="/video/"]');
                                if (!link) return;
                                
                                const url = link.href;
                                const videoId = url.match(/\\/video\\/(\\d+)/)?.[1];
                                if (!videoId) return;
                                
                                // Description
                                let desc = '';
                                const descSelectors = [
                                    '[data-e2e="browse-video-desc"]',
                                    '[data-e2e="search-card-desc"]',
                                    'div[class*="desc"]',
                                    'h1', 'h3'
                                ];
                                for (const sel of descSelectors) {
                                    const elem = item.querySelector(sel);
                                    if (elem && elem.innerText.trim()) {
                                        desc = elem.innerText.trim();
                                        break;
                                    }
                                }
                                
                                // Author
                                let author = '';
                                const authorSelectors = [
                                    '[data-e2e="browse-username"]',
                                    '[data-e2e="search-card-user-unique-id"]',
                                    'a[href*="/@"]'
                                ];
                                for (const sel of authorSelectors) {
                                    const elem = item.querySelector(sel);
                                    if (elem && elem.innerText.trim()) {
                                        author = elem.innerText.trim().replace('@', '');
                                        break;
                                    }
                                }
                                
                                // Stats from text content
                                const fullText = item.innerText;
                                
                                // Views
                                const viewsMatch = fullText.match(/([\\d.]+[KMB]?)\\s*(view|lượt xem)/i);
                                const views = viewsMatch ? viewsMatch[1] : 'N/A';
                                
                                // Likes
                                const likesMatch = fullText.match(/([\\d.]+[KMB]?)\\s*(like|thích)/i);
                                const likes = likesMatch ? likesMatch[1] : 'N/A';
                                
                                results.push({
                                    video_id: videoId,
                                    video_url: url,
                                    description: desc,
                                    author: author,
                                    views_text: views,
                                    likes_text: likes,
                                    scraped_at: new Date().toISOString()
                                });
                                
                            } catch (e) {
                                console.error('Parse error:', e);
                            }
                        });
                        
                        return results;
                    }
                """)
                
                print(f"✅ Extracted {len(videos)} videos\n")
                
                # Display results
                if videos:
                    print(f"{'─'*70}")
                    for i, video in enumerate(videos[:max_videos], 1):
                        print(f"\n📹 Video #{i}")
                        print(f"   🆔 ID: {video['video_id']}")
                        print(f"   👤 Author: @{video['author']}")
                        print(f"   📝 Desc: {video['description'][:60]}...")
                        print(f"   👀 Views: {video['views_text']}")
                        print(f"   ❤️  Likes: {video['likes_text']}")
                        print(f"   🔗 URL: {video['video_url'][:60]}...")
                    
                    self.results = videos[:max_videos]
                    
                    # Save to JSON
                    self.save_results(hashtag)
                    
                else:
                    print("❌ No videos found!")
                    print("💡 Possible reasons:")
                    print("   - Wrong selectors (TikTok changed HTML)")
                    print("   - Page not fully loaded")
                    print("   - Blocked by TikTok")
                    print("\n📸 Taking screenshot for debugging...")
                    await page.screenshot(path='debug_screenshot.png')
                    print("   Saved: debug_screenshot.png")
                
            except PlaywrightTimeout:
                print("❌ Timeout - Page took too long")
                
            except Exception as e:
                print(f"❌ Error: {e}")
                import traceback
                traceback.print_exc()
                
            finally:
                print("\n🔒 Closing browser...")
                await browser.close()
        
        return self.results
    
    def save_results(self, hashtag):
        """Save results to JSON file"""
        if not self.results:
            return
        
        # Create data folder
        os.makedirs('data', exist_ok=True)
        
        # Generate filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"data/tiktok_{hashtag}_{timestamp}.json"
        
        # Prepare output
        output = {
            'hashtag': hashtag,
            'total_videos': len(self.results),
            'crawled_at': datetime.now().isoformat(),
            'videos': self.results
        }
        
        # Save
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(output, f, ensure_ascii=False, indent=2)
        
        print(f"\n{'='*70}")
        print(f"💾 Results saved to: {filename}")
        print(f"✅ Total videos: {len(self.results)}")
        print(f"{'='*70}\n")


async def main():
    """Main function"""
    
    # Create crawler with cookies
    crawler = TikTokCrawlerWithCookies(
        cookies_file='cookies.json',
        headless=False  # Set True to hide browser
    )
    
    # Test hashtags (thời trang Việt Nam)
    test_hashtags = [
        'fashion',
        # 'thoitrang',
        # 'ootd',
        # 'fashionvietnam'
    ]
    
    for hashtag in test_hashtags:
        results = await crawler.crawl_hashtag(
            hashtag=hashtag,
            max_videos=15,
            max_scrolls=7
        )
        
        print(f"\n{'🎉' if results else '❌'} Hashtag #{hashtag}: {len(results)} videos")
        
        # Delay between hashtags để tránh rate limit
        if len(test_hashtags) > 1:
            print("\n⏸️  Waiting 10s before next hashtag...")
            await asyncio.sleep(10)
    
    print("\n" + "="*70)
    print("✅ Crawling session completed!")
    print("="*70 + "\n")


if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════════════════════════════╗
║          🎯 TikTok Crawler with Authentication 🍪                ║
║                                                                  ║
║  This crawler uses your real browser cookies to avoid           ║
║  detection and access TikTok like a logged-in user.             ║
╚══════════════════════════════════════════════════════════════════╝
    """)
    
    asyncio.run(main())