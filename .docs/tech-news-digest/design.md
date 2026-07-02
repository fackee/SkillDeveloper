# tech-news-digest Skill 设计文档

## 目标

开发一个 Agent Skill，能够聚合并呈现最新的大模型/科技行业资讯，帮助用户快速了解领域动态。

## 信息来源

### 1. AI 公司官方资讯
- **OpenAI**: openai.com/news, research.openai.com
- **Anthropic**: anthropic.com/news, anthropic.com/research
- **Google DeepMind**: deepmind.google/research, blog.google/technology/ai

### 2. GitHub 热门项目
- GitHub Trending（今日/本周/本月）
- 按语言筛选（Python, TypeScript 等 AI 相关）
- 关注 stars 增长速度

### 3. X (Twitter) 权威人士动态
- AI 研究员：Andrej Karpathy, Yann LeCun, Geoffrey Hinton, Ilya Sutskever, Sam Altman, Dario Amodei
- 科技企业家：Elon Musk, Jensen Huang, Greg Brockman
- AI 媒体/研究账号：@OpenAI, @AnthropicAI, @GoogleDeepMind, @huggingface
- 通过 Nitter 实例或直接搜索获取

## 技术方案

### 数据获取方式

1. **网页抓取**：通过 WebFetch/WebSearch 工具获取公开页面内容
2. **GitHub API**：使用 GitHub Trending 页面（无需 token）
3. **RSS/Atom Feed**：各公司博客的 RSS 订阅
4. **搜索引擎**：用搜索工具获取 X 上的热门帖子摘要

### 输出格式

结构化的 Markdown 报告，分为：
1. 🤖 AI 公司最新动态（产品发布、研究论文、播客）
2. ⭐ GitHub 热门开源项目
3. 💬 行业权威人士近期观点

## Skill 结构

```
tech-news-digest/
├── SKILL.md                    # 主指令文件
├── scripts/
│   └── fetch_github_trending.py  # GitHub Trending 抓取脚本
└── references/
    ├── sources.md              # 信息源列表和 URL
    └── output-template.md      # 输出格式模板
```

## 设计决策

1. **使用搜索工具而非 API**：避免需要 API key，降低使用门槛
2. **并行获取**：各来源同时抓取，提高效率
3. **时效性优先**：默认获取最近 24-72 小时内容
4. **简洁摘要**：每条资讯提供标题 + 一句话摘要 + 链接
5. **Python 脚本辅助**：GitHub Trending 使用脚本解析，结构化输出
