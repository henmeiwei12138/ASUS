"""
使用示例
展示如何使用小红书爬虫
"""

from xiaohongshu_crawler import XiaohongshuCrawler

def example_basic():
    """基本使用示例"""
    print("=" * 50)
    print("基本使用示例")
    print("=" * 50)
    
    # 创建爬虫实例
    crawler = XiaohongshuCrawler(headless=False, wait_time=10)
    
    try:
        # 搜索关键词
        crawler.search("华硕笔记本", max_pages=2)
        
        # 保存结果
        crawler.save_to_json("example_results.json")
        crawler.save_to_csv("example_results.csv")
        
        print(f"\n成功爬取 {len(crawler.results)} 条笔记")
        
    except Exception as e:
        print(f"错误: {e}")
    finally:
        crawler.close()


def example_context_manager():
    """使用上下文管理器示例（推荐）"""
    print("=" * 50)
    print("使用上下文管理器示例")
    print("=" * 50)
    
    with XiaohongshuCrawler(headless=True) as crawler:
        crawler.search("ASUS", max_pages=1)
        crawler.save_to_json("asus_results.json")
        print(f"成功爬取 {len(crawler.results)} 条笔记")


def example_custom_keywords():
    """自定义关键词示例"""
    print("=" * 50)
    print("自定义关键词示例")
    print("=" * 50)
    
    keywords = ["华硕笔记本", "ASUS笔记本", "华硕电脑"]
    
    with XiaohongshuCrawler(headless=False) as crawler:
        all_results = []
        
        for keyword in keywords:
            print(f"\n正在搜索: {keyword}")
            crawler.search(keyword, max_pages=1)
            all_results.extend(crawler.results)
            crawler.results = []  # 清空结果，准备下一次搜索
        
        # 保存所有结果
        crawler.results = all_results
        crawler.save_to_json("multi_keyword_results.json")
        crawler.save_to_csv("multi_keyword_results.csv")
        
        print(f"\n总共爬取 {len(all_results)} 条笔记")


if __name__ == "__main__":
    # 运行示例（取消注释你想要运行的示例）
    
    # example_basic()
    # example_context_manager()
    example_custom_keywords()

