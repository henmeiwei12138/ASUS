"""
小红书爬虫 - 华硕笔记本舆情分析
支持搜索、提取笔记内容和评论
"""

import time
import json
import csv
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
import logging

# 尝试导入配置文件
try:
    import config
    SEARCH_KEYWORD = config.SEARCH_KEYWORD
    MAX_PAGES = config.MAX_PAGES
    HEADLESS = config.HEADLESS
    WAIT_TIME = config.WAIT_TIME
    SCROLL_TIMES = config.SCROLL_TIMES
    OUTPUT_JSON = config.OUTPUT_JSON
    OUTPUT_CSV = config.OUTPUT_CSV
    LOG_FILE = config.LOG_FILE
    MAX_NOTES_PER_PAGE = config.MAX_NOTES_PER_PAGE
    SCROLL_DELAY = config.SCROLL_DELAY
    PAGE_DELAY = config.PAGE_DELAY
except ImportError:
    # 如果配置文件不存在，使用默认值
    SEARCH_KEYWORD = "华硕笔记本"
    MAX_PAGES = 3
    HEADLESS = False
    WAIT_TIME = 10
    SCROLL_TIMES = 3
    OUTPUT_JSON = "xiaohongshu_results.json"
    OUTPUT_CSV = "xiaohongshu_results.csv"
    LOG_FILE = "crawler.log"
    MAX_NOTES_PER_PAGE = 20
    SCROLL_DELAY = 2
    PAGE_DELAY = 2

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE, encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class XiaohongshuCrawler:
    """小红书爬虫类"""
    
    def __init__(self, headless=False, wait_time=10):
        """
        初始化爬虫
        
        Args:
            headless: 是否使用无头模式
            wait_time: 等待时间（秒）
        """
        self.wait_time = wait_time
        self.driver = None
        self.results = []
        self.setup_driver(headless)
    
    def setup_driver(self, headless=False):
        """设置Chrome浏览器驱动"""
        chrome_options = Options()
        
        # 检测是否在Docker环境中
        import os
        is_docker = os.path.exists('/.dockerenv') or os.environ.get('DOCKER_CONTAINER') == 'true'
        
        # Docker环境或headless模式时使用headless
        if headless or is_docker:
            chrome_options.add_argument('--headless=new')  # 使用新的headless模式
        
        # 反爬虫设置
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        
        # Docker环境特殊设置
        if is_docker:
            chrome_options.add_argument('--disable-software-rasterizer')
            chrome_options.add_argument('--disable-extensions')
            chrome_options.add_argument('--disable-background-networking')
            chrome_options.add_argument('--disable-background-timer-throttling')
            chrome_options.add_argument('--disable-renderer-backgrounding')
            chrome_options.add_argument('--disable-backgrounding-occluded-windows')
            chrome_options.add_argument('--disable-ipc-flooding-protection')
        
        try:
            # 尝试使用webdriver-manager自动管理驱动
            try:
                from webdriver_manager.chrome import ChromeDriverManager
                from selenium.webdriver.chrome.service import Service
                service = Service(ChromeDriverManager().install())
                self.driver = webdriver.Chrome(service=service, options=chrome_options)
                logger.info("使用webdriver-manager初始化浏览器驱动成功")
            except ImportError:
                # 如果没有安装webdriver-manager，使用系统PATH中的驱动
                self.driver = webdriver.Chrome(options=chrome_options)
                logger.info("使用系统ChromeDriver初始化浏览器驱动成功")
            
            # 执行反检测脚本
            self.driver.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {
                'source': '''
                    Object.defineProperty(navigator, 'webdriver', {
                        get: () => undefined
                    })
                '''
            })
            logger.info("浏览器驱动初始化成功")
        except Exception as e:
            logger.error(f"浏览器驱动初始化失败: {e}")
            logger.error("请确保已安装Chrome浏览器，或安装webdriver-manager: pip install webdriver-manager")
            raise
    
    def search(self, keyword, max_pages=5):
        """
        搜索关键词
        
        Args:
            keyword: 搜索关键词
            max_pages: 最大爬取页数
        """
        try:
            # 访问小红书搜索页面
            search_url = f"https://www.xiaohongshu.com/search_result?keyword={keyword}"
            logger.info(f"正在访问搜索页面: {search_url}")
            self.driver.get(search_url)
            
            # 等待页面加载
            time.sleep(3)
            
            # 处理可能的登录弹窗
            self.handle_login_popup()
            
            # 滚动页面加载更多内容
            for page in range(max_pages):
                logger.info(f"正在爬取第 {page + 1} 页...")
                
                # 滚动页面
                self.scroll_page()
                
                # 提取当前页面的笔记
                notes = self.extract_notes()
                self.results.extend(notes)
                
                logger.info(f"第 {page + 1} 页提取了 {len(notes)} 条笔记")
                
                # 等待一段时间避免被封
                time.sleep(PAGE_DELAY)
            
            logger.info(f"搜索完成，共提取 {len(self.results)} 条笔记")
            
        except Exception as e:
            logger.error(f"搜索过程出错: {e}")
            raise
    
    def handle_login_popup(self):
        """处理登录弹窗"""
        try:
            # 尝试关闭登录弹窗（如果存在）
            close_buttons = self.driver.find_elements(By.CSS_SELECTOR, 
                ".close-btn, .login-close, [class*='close'], [class*='Close']")
            for btn in close_buttons:
                try:
                    if btn.is_displayed():
                        btn.click()
                        time.sleep(1)
                        break
                except:
                    continue
        except:
            pass
    
    def scroll_page(self, scroll_times=None):
        """滚动页面加载更多内容"""
        if scroll_times is None:
            scroll_times = SCROLL_TIMES
        
        for i in range(scroll_times):
            # 滚动到底部
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(SCROLL_DELAY)
            
            # 滚动回中间位置
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight/2);")
            time.sleep(1)
    
    def extract_notes(self):
        """提取笔记信息"""
        notes = []
        
        try:
            # 等待笔记元素加载
            wait = WebDriverWait(self.driver, self.wait_time)
            
            # 尝试多种选择器来定位笔记卡片
            note_selectors = [
                ".note-item",
                ".feeds-page .note-item",
                "[class*='note']",
                "[class*='feed']",
                ".note-wrapper"
            ]
            
            note_elements = []
            for selector in note_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if elements:
                        note_elements = elements
                        logger.info(f"使用选择器 '{selector}' 找到 {len(elements)} 个笔记元素")
                        break
                except:
                    continue
            
            if not note_elements:
                # 如果找不到，尝试通过链接查找
                links = self.driver.find_elements(By.CSS_SELECTOR, "a[href*='/explore/']")
                note_elements = links[:20]  # 限制数量
            
            for idx, element in enumerate(note_elements[:MAX_NOTES_PER_PAGE]):
                try:
                    note_data = self.extract_note_data(element, idx)
                    if note_data:
                        notes.append(note_data)
                except Exception as e:
                    logger.warning(f"提取第 {idx + 1} 条笔记时出错: {e}")
                    continue
            
        except Exception as e:
            logger.error(f"提取笔记时出错: {e}")
        
        return notes
    
    def extract_note_data(self, element, index):
        """提取单条笔记的详细信息"""
        try:
            note_data = {
                'index': index + 1,
                'title': '',
                'author': '',
                'content': '',
                'likes': 0,
                'comments': 0,
                'url': '',
                'images': [],
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            
            # 提取标题
            try:
                title_elem = element.find_element(By.CSS_SELECTOR, 
                    ".title, [class*='title'], .note-title, h3, h4")
                note_data['title'] = title_elem.text.strip()
            except:
                pass
            
            # 提取作者
            try:
                author_elem = element.find_element(By.CSS_SELECTOR,
                    ".author, [class*='author'], .user-name, .nickname")
                note_data['author'] = author_elem.text.strip()
            except:
                pass
            
            # 提取内容
            try:
                content_elem = element.find_element(By.CSS_SELECTOR,
                    ".desc, [class*='desc'], .content, .note-content, p")
                note_data['content'] = content_elem.text.strip()
            except:
                # 如果没有找到，使用整个元素的文本
                note_data['content'] = element.text.strip()[:500]  # 限制长度
            
            # 提取链接
            try:
                if element.tag_name == 'a':
                    note_data['url'] = element.get_attribute('href')
                else:
                    link_elem = element.find_element(By.CSS_SELECTOR, "a")
                    note_data['url'] = link_elem.get_attribute('href')
                
                # 补全URL
                if note_data['url'] and not note_data['url'].startswith('http'):
                    note_data['url'] = 'https://www.xiaohongshu.com' + note_data['url']
            except:
                pass
            
            # 提取点赞数
            try:
                likes_elem = element.find_element(By.CSS_SELECTOR,
                    "[class*='like'], [class*='Like'], .interaction-like")
                likes_text = likes_elem.text.strip()
                note_data['likes'] = self.parse_number(likes_text)
            except:
                pass
            
            # 提取评论数
            try:
                comments_elem = element.find_element(By.CSS_SELECTOR,
                    "[class*='comment'], [class*='Comment'], .interaction-comment")
                comments_text = comments_elem.text.strip()
                note_data['comments'] = self.parse_number(comments_text)
            except:
                pass
            
            # 提取图片
            try:
                img_elements = element.find_elements(By.CSS_SELECTOR, "img")
                note_data['images'] = [img.get_attribute('src') for img in img_elements if img.get_attribute('src')]
            except:
                pass
            
            # 只返回有内容的笔记
            if note_data['title'] or note_data['content']:
                return note_data
            else:
                return None
                
        except Exception as e:
            logger.warning(f"提取笔记数据时出错: {e}")
            return None
    
    def parse_number(self, text):
        """解析数字（处理万、k等单位）"""
        if not text:
            return 0
        
        text = text.strip().lower()
        
        try:
            if '万' in text or 'w' in text:
                num = float(text.replace('万', '').replace('w', '').replace('+', ''))
                return int(num * 10000)
            elif 'k' in text:
                num = float(text.replace('k', '').replace('+', ''))
                return int(num * 1000)
            else:
                return int(text.replace('+', '').replace(',', ''))
        except:
            return 0
    
    def save_to_json(self, filename='xiaohongshu_results.json'):
        """保存结果到JSON文件"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self.results, f, ensure_ascii=False, indent=2)
            logger.info(f"结果已保存到 {filename}")
        except Exception as e:
            logger.error(f"保存JSON文件失败: {e}")
    
    def save_to_csv(self, filename='xiaohongshu_results.csv'):
        """保存结果到CSV文件"""
        try:
            if not self.results:
                logger.warning("没有数据可保存")
                return
            
            with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
                fieldnames = ['index', 'title', 'author', 'content', 'likes', 
                             'comments', 'url', 'images', 'timestamp']
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                
                for result in self.results:
                    # 将images列表转换为字符串
                    row = result.copy()
                    row['images'] = '; '.join(row.get('images', []))
                    writer.writerow(row)
            
            logger.info(f"结果已保存到 {filename}")
        except Exception as e:
            logger.error(f"保存CSV文件失败: {e}")
    
    def close(self):
        """关闭浏览器"""
        if self.driver:
            self.driver.quit()
            logger.info("浏览器已关闭")
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


def main():
    """主函数"""
    # 使用配置文件中的设置
    keyword = SEARCH_KEYWORD
    
    # 创建爬虫实例
    crawler = XiaohongshuCrawler(headless=HEADLESS, wait_time=WAIT_TIME)
    
    try:
        # 执行搜索
        crawler.search(keyword, max_pages=MAX_PAGES)
        
        # 保存结果
        crawler.save_to_json(OUTPUT_JSON)
        crawler.save_to_csv(OUTPUT_CSV)
        
        print(f"\n爬取完成！共获取 {len(crawler.results)} 条笔记")
        print(f"结果已保存到 {OUTPUT_JSON} 和 {OUTPUT_CSV}")
        
    except Exception as e:
        logger.error(f"程序执行出错: {e}")
    finally:
        crawler.close()


if __name__ == "__main__":
    main()

