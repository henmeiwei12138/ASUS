# 小红书爬虫 - 华硕笔记本舆情分析

这是一个用于爬取小红书网站中关于华硕笔记本相关内容的爬虫程序。

## 功能特点

- 🔍 支持关键词搜索（默认：华硕笔记本）
- 📝 提取笔记标题、内容、作者信息
- 💬 提取点赞数、评论数等互动数据
- 🖼️ 提取笔记中的图片链接
- 💾 支持JSON和CSV两种格式导出
- 🛡️ 内置反爬虫机制处理

## 环境要求

- Python 3.7+
- Chrome浏览器
- ChromeDriver（可通过webdriver-manager自动下载）

## 安装步骤

1. 安装Python依赖：
```bash
pip install -r requirements.txt
```

2. 确保已安装Chrome浏览器

3. 如果需要自动管理ChromeDriver，可以安装webdriver-manager：
```bash
pip install webdriver-manager
```

## 使用方法

### 基本使用

直接运行脚本：
```bash
python xiaohongshu_crawler.py
```

### 自定义搜索

修改 `xiaohongshu_crawler.py` 中的 `main()` 函数：

```python
def main():
    keyword = "你的关键词"  # 修改这里
    crawler = XiaohongshuCrawler(headless=False, wait_time=10)
    crawler.search(keyword, max_pages=3)  # max_pages控制爬取页数
    crawler.save_to_json()
    crawler.save_to_csv()
    crawler.close()
```

### 作为模块使用

```python
from xiaohongshu_crawler import XiaohongshuCrawler

with XiaohongshuCrawler(headless=True) as crawler:
    crawler.search("华硕笔记本", max_pages=5)
    crawler.save_to_json("results.json")
    crawler.save_to_csv("results.csv")
```

## 输出文件

- `xiaohongshu_results.json`: JSON格式的完整数据
- `xiaohongshu_results.csv`: CSV格式，方便Excel打开
- `crawler.log`: 运行日志

## 数据字段说明

每条笔记包含以下字段：
- `index`: 序号
- `title`: 笔记标题
- `author`: 作者名称
- `content`: 笔记内容
- `likes`: 点赞数
- `comments`: 评论数
- `url`: 笔记链接
- `images`: 图片链接列表
- `timestamp`: 爬取时间

## 注意事项

⚠️ **重要提示**：

1. **遵守法律法规**：请确保您的使用符合相关法律法规和网站服务条款
2. **反爬虫机制**：小红书有较强的反爬虫机制，建议：
   - 设置合理的爬取间隔（代码中已包含）
   - 不要过于频繁地爬取
   - 考虑使用代理IP
3. **登录问题**：某些内容可能需要登录才能查看，程序会尝试自动关闭登录弹窗
4. **ChromeDriver版本**：确保ChromeDriver版本与Chrome浏览器版本匹配

## 常见问题

### Q: 提示找不到ChromeDriver？
A: 确保已安装Chrome浏览器，并且版本匹配。可以手动下载ChromeDriver或使用webdriver-manager自动管理。

### Q: 爬取不到数据？
A: 可能的原因：
- 网络连接问题
- 网站结构变化（需要更新选择器）
- 反爬虫机制触发（尝试增加等待时间）

### Q: 如何提高爬取成功率？
A: 
- 增加 `wait_time` 参数
- 减少 `max_pages` 数量
- 在非高峰期运行
- 考虑使用代理

## 免责声明

本工具仅供学习和研究使用。使用者应当遵守相关法律法规和网站服务条款，不得用于商业用途或任何违法用途。作者不对使用本工具造成的任何后果负责。

## 许可证

MIT License

