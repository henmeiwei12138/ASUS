"""
快速启动API服务
"""

import sys

def start_flask():
    """启动Flask服务"""
    from api_server import app
    print("=" * 50)
    print("启动Flask API服务")
    print("访问地址: http://localhost:5000")
    print("API文档: http://localhost:5000/health")
    print("=" * 50)
    app.run(host='0.0.0.0', port=5000, debug=False)


def start_fastapi():
    """启动FastAPI服务（推荐）"""
    import uvicorn
    from api_server_fastapi import app
    print("=" * 50)
    print("启动FastAPI服务")
    print("访问地址: http://localhost:5000")
    print("API文档: http://localhost:5000/docs")
    print("=" * 50)
    uvicorn.run(app, host="0.0.0.0", port=5000)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "flask":
        start_flask()
    else:
        # 默认使用FastAPI
        start_fastapi()

