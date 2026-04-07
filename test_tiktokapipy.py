"""
TikTok Crawler với Playwright - Production Ready
Có anti-detection và error handling đầy đủ
"""

from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeout
import asyncio
import json
from datetime import datetime
import re

class TikTokCrawler:
    """
    TikTok Crawler sử dụng Playwright với anti-detection
    """
    
    def __init__(self, headless=False):
        self.headless = headless
        self.results = []
        
    async def crawl_hashtag(self, hashtag, max_videos=10, max_scrolls=5):
        """
        Crawl videos từ hashtag page
        
        Args:
            hashtag: Tên hashtag (không cần #)
            max_videos: Số lượng videos tối đa
            max_scrolls: Số lần scroll để load thêm videos
        """
        
        print(f"\n{'='*60}")
        print(f"🎯 Crawling hashtag: #{hashtag}")
        print(f"📊 Target: {max_videos} videos | Max scrolls: {max_scrolls}")
        print(f"{'='*60}\n")
        
        async with async_playwright() as p:
            # Launch browser với anti-detection
            print("🌐 Launching browser...")
            browser = await p.chromium.launch(
                headless=self.headless,
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--disable-dev-shm-usage',
                    '--disable-web-security',
                    '--disable-features=IsolateOrigins,site-per-process',
                ]
            )
            
            # Create context với real user settings
            context = await browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                locale='en-US',
                timezone_id='America/New_York',
                permissions=['geolocation'],
                extra_http_headers={
                    'Accept-Language': 'en-US,en;q=0.9',
                    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                }
            )
            
            # Remove webdriver flag
            await context.add_init_script("""
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined
                });
            """)
            
            page = await context.new_page()
            
            try:
                # Navigate to hashtag page
                url = f"https://www.tiktok.com/tag/{hashtag}"
                print(f"🔗 URL: {url}")
                print(f"⏳ Loading page...")
                
                response = await page.goto(url, wait_until='networkidle', timeout=30000)
                print(f"✅ Status: {response.status}")
                
                # Wait for content to load
                await asyncio.sleep(3)
                
                # Check if we got blocked
                page_content = await page.content()
                if 'captcha' in page_content.lower() or 'blocked' in page_content.lower():
                    print("❌ Detected CAPTCHA or block page!")
                    print("💡 Try: Running with headless=False and solve CAPTCHA manually")
                    await browser.close()
                    return []
                
                # Scroll to load more videos
                print(f"\n📜 Scrolling to load videos...")
                for i in range(max_scrolls):
                    await page.evaluate("window.scrollBy(0, 800)")
                    await asyncio.sleep(2)  # Wait for content to load
                    print(f"   ⏬ Scroll {i+1}/{max_scrolls}")
                
                # Extract video data
                print(f"\n📦 Extracting video data...\n")
                
                videos = await page.evaluate("""
                    () => {
                        const results = [];
                        
                        // Try multiple selectors (TikTok changes them frequently)
                        const selectors = [
                            '[data-e2e="challenge-item"]',
                            '[data-e2e="search-card-item"]',
                            'div[class*="DivItemContainer"]',
                            'div[class*="video-feed-item"]'
                        ];
                        
                        let videoElements = [];
                        for (const selector of selectors) {
                            videoElements = document.querySelectorAll(selector);
                            if (videoElements.length > 0) break;
                        }
                        
                        console.log(`Found ${videoElements.length} video elements`);
                        
                        videoElements.forEach((elem) => {
                            try {
                                // Get video link
                                const linkElem = elem.querySelector('a[href*="/video/"]');
                                if (!linkElem) return;
                                
                                const videoUrl = linkElem.href;
                                const videoId = videoUrl.match(/video\\/(\\d+)/)?.[1] || '';
                                
                                if (!videoId) return;
                                
                                // Get description/caption
                                const descSelectors = [
                                    '[data-e2e="browse-video-desc"]',
                                    '[data-e2e="search-card-desc"]',
                                    'div[class*="video-desc"]',
                                    'h1'
                                ];
                                
                                let description = '';
                                for (const sel of descSelectors) {
                                    const descElem = elem.querySelector(sel);
                                    if (descElem) {
                                        description = descElem.innerText.trim();
                                        break;
                                    }
                                }
                                
                                // Get author
                                const authorSelectors = [
                                    '[data-e2e="browse-username"]',
                                    '[data-e2e="search-card-user-unique-id"]',
                                    'a[href*="/@"]'
                                ];
                                
                                let author = '';
                                for (const sel of authorSelectors) {
                                    const authorElem = elem.querySelector(sel);
                                    if (authorElem) {
                                        author = authorElem.innerText.trim();
                                        break;
                                    }
                                }
                                
                                // Get stats (views, likes, etc.)
                                const statsText = elem.innerText;
                                const viewsMatch = statsText.match(/([\\d.]+[KMB]?)\\s*(views?|lượt xem)/i);
                                const likesMatch = statsText.match(/([\\d.]+[KMB]?)\\s*(likes?|thích)/i);
                                
                                results.push({
                                    video_id: videoId,
                                    video_url: videoUrl,
                                    description: description,
                                    author: author,
                                    views_text: viewsMatch ? viewsMatch[1] : 'N/A',
                                    likes_text: likesMatch ? likesMatch[1] : 'N/A',
                                    scraped_at: new Date().toISOString(),
                                    raw_text: statsText.slice(0, 200)  // For debugging
                                });
                                
                            } catch (e) {
                                console.error('Error parsing video:', e);
                            }
                        });
                        
                        return results;
                    }
                """)
                
                print(f"✅ Found {len(videos)} videos total")
                print(f"📋 Displaying first {min(len(videos), max_videos)} videos:\n")
                
                # Display results
                for i, video in enumerate(videos[:max_videos], 1):
                    print(f"{'─'*60}")
                    print(f"📹 Video #{i}")
                    print(f"   🆔 ID: {video['video_id']}")
                    print(f"   👤 Author: {video['author']}")
                    print(f"   📝 Description: {video['description'][:60]}...")
                    print(f"   👀 Views: {video['views_text']}")
                    print(f"   ❤️  Likes: {video['likes_text']}")
                    print(f"   🔗 URL: https://tiktok.com/@{video['author']}/video/{video['video_id']}")
                
                self.results = videos[:max_videos]
                
                # Save to JSON
                if self.results:
                    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                    output_file = f"data/crawled_{hashtag}_{timestamp}.json"
                    
                    # Create data folder if not exists
                    import os
                    os.makedirs('data', exist_ok=True)
                    
                    with open(output_file   , 'w', encoding='utf-8') as f:
                        json.dump({
                            'hashtag': hashtag,
                            'total_videos': len(self.results),
                            'crawled_at': datetime.now().isoformat(),
                            'videos': self.results
                        }, f, ensure_ascii=False, indent=2)
                    
                    print(f"\n{'='*60}")
                    print(f"💾 Data saved to: {output_file}")
                    print(f"✅ Successfully crawled {len(self.results)} videos!")
                    print(f"{'='*60}\n")
                
            except PlaywrightTimeout:
                print("❌ Timeout error - Page took too long to load")
                print("💡 Try: Increase timeout or check internet connection")
                
            except Exception as e:
                print(f"❌ Error occurred: {e}")
                import traceback
                traceback.print_exc()
                
            finally:
                print("\n🔒 Closing browser...")
                await browser.close()
        
        return self.results


async def main():
    """Test the crawler"""
    
    print("\n" + "="*60)
    print("🚀 TikTok Crawler - Playwright Edition")
    print("="*60)
    
    # Create crawler (headless=False to see what's happening)
    crawler = TikTokCrawler(headless=False)
    
    # Test hashtags
    test_hashtags = [
        "fashion",
        # "thoitrang",
        # "ootd"
    ]
    
    for hashtag in test_hashtags:
        results = await crawler.crawl_hashtag(
            hashtag=hashtag,
            max_videos=10,
            max_scrolls=5
        )
        
        if results:
            print(f"✅ Success: {len(results)} videos from #{hashtag}")
        else:
            print(f"❌ Failed: No videos from #{hashtag}")
        
        # Delay between hashtags
        await asyncio.sleep(5)
    
    print("\n" + "="*60)
    print("✅ Crawling completed!")
    print("="*60 + "\n")


if __name__ == "__main__":
    asyncio.run(main())