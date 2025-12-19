"""
FastAPI服务 - 用于Coze平台集成（推荐使用FastAPI，性能更好）
将小红书爬虫封装为RESTful API
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import logging
from xiaohongshu_crawler import XiaohongshuCrawler
import traceback

app = FastAPI(title="小红书爬虫API", description="用于Coze平台集成的小红书舆情爬虫服务")

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# 请求模型
class CrawlRequest(BaseModel):
    keyword: str = "华硕笔记本"
    max_pages: int = 3
    headless: bool = True


@app.get("/")
def root():
    """根路径"""
    return {
        "service": "小红书爬虫API",
        "status": "running",
        "endpoints": {
            "/health": "健康检查",
            "/api/crawl": "爬取接口（POST）",
            "/api/summary": "舆情摘要（POST）",
            "/docs": "API文档"
        }
    }


@app.get("/health")
def health_check():
    """健康检查"""
    return {"status": "ok", "message": "服务运行正常"}


@app.post("/api/crawl")
async def crawl_xiaohongshu(request_data: CrawlRequest):
    """
    爬取小红书内容
    
    - **keyword**: 搜索关键词
    - **max_pages**: 最大爬取页数
    - **headless**: 是否使用无头模式
    """
    try:
        logger.info(f"收到爬取请求: keyword={request_data.keyword}, max_pages={request_data.max_pages}")
        
        crawler = XiaohongshuCrawler(headless=request_data.headless, wait_time=10)
        
        try:
            crawler.search(request_data.keyword, max_pages=request_data.max_pages)
            
            result = {
                "success": True,
                "keyword": request_data.keyword,
                "total_count": len(crawler.results),
                "data": crawler.results,
                "message": f"成功爬取 {len(crawler.results)} 条笔记"
            }
            
            logger.info(f"爬取完成: {len(crawler.results)} 条笔记")
            return result
            
        finally:
            crawler.close()
            
    except Exception as e:
        error_msg = str(e)
        error_trace = traceback.format_exc()
        logger.error(f"爬取失败: {error_msg}\n{error_trace}")
        
        raise HTTPException(status_code=500, detail={
            "success": False,
            "error": error_msg,
            "message": "爬取过程中发生错误"
        })


@app.post("/api/summary")
async def get_summary(request_data: CrawlRequest):
    """
    获取舆情摘要
    
    返回统计信息和热门笔记
    """
    try:
        logger.info(f"生成摘要: keyword={request_data.keyword}")
        
        crawler = XiaohongshuCrawler(headless=True, wait_time=10)
        
        try:
            crawler.search(request_data.keyword, max_pages=request_data.max_pages)
            
            if not crawler.results:
                return {
                    "success": True,
                    "keyword": request_data.keyword,
                    "statistics": {
                        "total_notes": 0,
                        "total_likes": 0,
                        "total_comments": 0,
                        "avg_likes": 0,
                        "avg_comments": 0
                    },
                    "top_notes": [],
                    "message": "未找到相关笔记"
                }
            
            # 计算统计信息
            total_likes = sum(item.get("likes", 0) for item in crawler.results)
            total_comments = sum(item.get("comments", 0) for item in crawler.results)
            avg_likes = total_likes / len(crawler.results)
            avg_comments = total_comments / len(crawler.results)
            
            # 提取热门笔记
            top_notes = sorted(
                crawler.results,
                key=lambda x: x.get("likes", 0),
                reverse=True
            )[:5]
            
            summary = {
                "success": True,
                "keyword": request_data.keyword,
                "statistics": {
                    "total_notes": len(crawler.results),
                    "total_likes": total_likes,
                    "total_comments": total_comments,
                    "avg_likes": round(avg_likes, 2),
                    "avg_comments": round(avg_comments, 2)
                },
                "top_notes": top_notes,
                "message": "舆情摘要生成成功"
            }
            
            return summary
            
        finally:
            crawler.close()
            
    except Exception as e:
        error_msg = str(e)
        logger.error(f"生成摘要失败: {error_msg}")
        
        raise HTTPException(status_code=500, detail={
            "success": False,
            "error": error_msg,
            "message": "生成摘要时发生错误"
        })


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5000)

