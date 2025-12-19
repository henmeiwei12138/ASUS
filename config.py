"""
配置文件
"""

# 搜索配置
SEARCH_KEYWORD = "华硕笔记本"  # 搜索关键词
MAX_PAGES = 3  # 最大爬取页数

# 浏览器配置
HEADLESS = False  # 是否使用无头模式（True=后台运行，False=显示浏览器）
WAIT_TIME = 10  # 页面等待时间（秒）
SCROLL_TIMES = 3  # 每页滚动次数

# 输出配置
OUTPUT_JSON = "xiaohongshu_results.json"  # JSON输出文件名
OUTPUT_CSV = "xiaohongshu_results.csv"  # CSV输出文件名
LOG_FILE = "crawler.log"  # 日志文件名

# 爬取配置
MAX_NOTES_PER_PAGE = 20  # 每页最多提取的笔记数
SCROLL_DELAY = 2  # 滚动间隔（秒）
PAGE_DELAY = 2  # 翻页间隔（秒）

