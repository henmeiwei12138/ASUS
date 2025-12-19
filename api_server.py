"""
Flask API服务 - 用于Coze平台集成
将小红书爬虫封装为RESTful API
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import logging
from xiaohongshu_crawler import XiaohongshuCrawler
import traceback

app = Flask(__name__)
CORS(app)  # 允许跨域请求

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@app.route('/health', methods=['GET'])
def health_check():
    """健康检查接口"""
    return jsonify({
        'status': 'ok',
        'message': '小红书爬虫API服务运行正常'
    })


@app.route('/api/crawl', methods=['POST'])
def crawl_xiaohongshu():
    """
    爬取小红书内容
    
    请求体JSON格式:
    {
        "keyword": "华硕笔记本",  # 搜索关键词
        "max_pages": 3,           # 最大页数
        "headless": true          # 是否无头模式
    }
    """
    try:
        # 获取请求参数
        data = request.get_json() or {}
        keyword = data.get('keyword', '华硕笔记本')
        max_pages = data.get('max_pages', 3)
        headless = data.get('headless', True)
        
        logger.info(f"收到爬取请求: keyword={keyword}, max_pages={max_pages}")
        
        # 执行爬取
        crawler = XiaohongshuCrawler(headless=headless, wait_time=10)
        
        try:
            crawler.search(keyword, max_pages=max_pages)
            
            # 返回结果
            result = {
                'success': True,
                'keyword': keyword,
                'total_count': len(crawler.results),
                'data': crawler.results,
                'message': f'成功爬取 {len(crawler.results)} 条笔记'
            }
            
            logger.info(f"爬取完成: {len(crawler.results)} 条笔记")
            return jsonify(result), 200
            
        finally:
            crawler.close()
            
    except Exception as e:
        error_msg = str(e)
        error_trace = traceback.format_exc()
        logger.error(f"爬取失败: {error_msg}\n{error_trace}")
        
        return jsonify({
            'success': False,
            'error': error_msg,
            'message': '爬取过程中发生错误'
        }), 500


@app.route('/api/crawl', methods=['GET'])
def crawl_get():
    """
    GET方式爬取（方便测试）
    
    查询参数:
    - keyword: 搜索关键词
    - max_pages: 最大页数（默认3）
    - headless: 是否无头模式（默认true）
    """
    try:
        keyword = request.args.get('keyword', '华硕笔记本')
        max_pages = int(request.args.get('max_pages', 3))
        headless = request.args.get('headless', 'true').lower() == 'true'
        
        logger.info(f"收到GET爬取请求: keyword={keyword}, max_pages={max_pages}")
        
        crawler = XiaohongshuCrawler(headless=headless, wait_time=10)
        
        try:
            crawler.search(keyword, max_pages=max_pages)
            
            result = {
                'success': True,
                'keyword': keyword,
                'total_count': len(crawler.results),
                'data': crawler.results,
                'message': f'成功爬取 {len(crawler.results)} 条笔记'
            }
            
            return jsonify(result), 200
            
        finally:
            crawler.close()
            
    except Exception as e:
        error_msg = str(e)
        logger.error(f"爬取失败: {error_msg}")
        
        return jsonify({
            'success': False,
            'error': error_msg,
            'message': '爬取过程中发生错误'
        }), 500


@app.route('/api/summary', methods=['POST'])
def get_summary():
    """
    获取舆情摘要（简化版，返回统计信息）
    
    请求体JSON格式:
    {
        "keyword": "华硕笔记本",
        "max_pages": 3
    }
    """
    try:
        data = request.get_json() or {}
        keyword = data.get('keyword', '华硕笔记本')
        max_pages = data.get('max_pages', 3)
        
        crawler = XiaohongshuCrawler(headless=True, wait_time=10)
        
        try:
            crawler.search(keyword, max_pages=max_pages)
            
            # 计算统计信息
            total_likes = sum(item.get('likes', 0) for item in crawler.results)
            total_comments = sum(item.get('comments', 0) for item in crawler.results)
            avg_likes = total_likes / len(crawler.results) if crawler.results else 0
            avg_comments = total_comments / len(crawler.results) if crawler.results else 0
            
            # 提取热门笔记（按点赞数排序）
            top_notes = sorted(
                crawler.results,
                key=lambda x: x.get('likes', 0),
                reverse=True
            )[:5]
            
            summary = {
                'success': True,
                'keyword': keyword,
                'statistics': {
                    'total_notes': len(crawler.results),
                    'total_likes': total_likes,
                    'total_comments': total_comments,
                    'avg_likes': round(avg_likes, 2),
                    'avg_comments': round(avg_comments, 2)
                },
                'top_notes': top_notes,
                'message': '舆情摘要生成成功'
            }
            
            return jsonify(summary), 200
            
        finally:
            crawler.close()
            
    except Exception as e:
        error_msg = str(e)
        logger.error(f"生成摘要失败: {error_msg}")
        
        return jsonify({
            'success': False,
            'error': error_msg,
            'message': '生成摘要时发生错误'
        }), 500


if __name__ == '__main__':
    # 运行服务
    app.run(host='0.0.0.0', port=5000, debug=False)

