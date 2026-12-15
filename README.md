# 中医药信息管理系统

# [毕业设计详细说明](docs/毕业设计说明.md)

⚡技术
=================
Python、Flask、Flask-SQLAlchemy、MySQL、Redis、Flask-Mail、BeautifulSoup

👋简介
=================
本系统以中药材、经典验方与常见疾病为核心数据对象，提供信息浏览、查询、管理、智能推荐等功能。系统采用 Flask 框架构建后端，结合 SQLAlchemy 实现与 MySQL 数据库的交互，并集成 Flask-Login、Flask-Mail 等模块以完成用户认证和邮件验证功能。前端使用 HTML、CSS 与 JavaScript 共构建响应式页面，通过 AJAX 实现与后端的数据交互。在数据处理方面，系统基于 Jieba 中文分词技术，对中医药文本进行预处理，并结合规则匹配、TF-IDF 与权重计算，实现了初步的智能推荐功能。

💻功能
=================
基于 Flask 应用工厂和 Blueprint 组织项目结构，使用 Flask-SQLAlchemy 设计用户、中药、疾病、方剂等数据模型，实现用户端信息查询及后台数据管理功能。

使用 MySQL 存储业务数据，实现数据增删改查、条件筛选和分页查询；结合 Flask-Login 实现用户登录管理，使用 Flask-Mail 实现邮箱验证码发送与验证。

引入 Redis 实现中药详情缓存和邮箱验证码临时存储，通过设置过期时间管理缓存和验证码有效期。

使用 Requests 和 BeautifulSoup 采集中药百科网页数据，提取中药名称、功效、经脉、主治等信息及图片，并将结构化数据写入 MySQL。

基于 Jieba 分词、关键词匹配、同义词扩展、加权评分和 TF-IDF 余弦相似度，实现中药信息匹配与推荐功能。
