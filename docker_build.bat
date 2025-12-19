@echo off
REM Docker构建和运行脚本 (Windows)

echo ==========================================
echo 小红书爬虫API - Docker构建脚本
echo ==========================================

REM 构建镜像
echo 正在构建Docker镜像...
docker build -t xiaohongshu-crawler:latest .

if %errorlevel% equ 0 (
    echo ✅ 镜像构建成功！
    echo.
    echo 运行容器：
    echo   docker run -d -p 5000:5000 --name xhs-crawler xiaohongshu-crawler:latest
    echo.
    echo 或使用docker-compose：
    echo   docker-compose up -d
    echo.
    echo 查看日志：
    echo   docker logs -f xhs-crawler
    echo.
    echo 停止容器：
    echo   docker stop xhs-crawler
    echo   docker rm xhs-crawler
) else (
    echo ❌ 镜像构建失败！
    exit /b 1
)

pause

