---
name: tech-news-digest
description: >
  Aggregates the latest AI and tech industry news from authoritative sources: OpenAI, Anthropic, and Google's
  official blogs and research pages; GitHub's trending and fastest-rising open-source projects; and recent posts
  from leading AI researchers and tech entrepreneurs on X (Twitter). Use this skill when the user asks for
  the latest AI news, LLM updates, tech industry developments, hot open-source projects, or what notable
  figures like Sam Altman, Andrej Karpathy, or Yann LeCun have been saying recently. Also use it for
  questions like "what's new in AI", "what happened in tech this week", or "show me trending AI repos".
compatibility: Requires internet access. WebSearch and WebFetch tools must be available.
allowed-tools: WebSearch WebFetch Bash
metadata:
  author: skill-developer
  version: "1.1"
---

# Tech News Digest

Produce a structured, up-to-date digest of AI and tech industry news. Follow these steps every time.

See [sources.md](references/sources.md) for verified-accessible URLs and fallback chains.
See [output-template.md](references/output-template.md) for the exact output format.

**Three mandatory sections:**
1. AI company news — OpenAI, Anthropic, Google DeepMind (+ Meta AI, Mistral, HuggingFace when notable)
2. GitHub trending open-source projects
3. Expert opinions — researchers and founders (via blogs, media coverage, and TechCrunch RSS)

## Step-by-step instructions

### Step 1 — Determine scope

Infer from context (or ask):
- **Time range**: today / this week (default) / this month
- **Focus**: all topics (default) / specific company / GitHub only / social only
- **Language**: match the user's language (default: Chinese)

### Step 2 — Fetch AI company news (run all in parallel)

**OpenAI** — official site blocks crawlers (403). Use this fallback chain in order:
1. WebFetch `https://techcrunch.com/feed/?s=openai` → RSS, always accessible; filter to most recent 5 items
2. WebFetch `https://techcrunch.com/feed/?s=sam+altman` → supplement with leadership quotes/news

**Anthropic** — direct access works:
1. WebFetch `https://www.anthropic.com/news` → extract titles, dates, links (primary)
2. WebFetch `https://techcrunch.com/feed/?s=anthropic` → supplement if primary returns < 3 items

**Google DeepMind** — direct access works:
1. WebFetch `https://deepmind.google/discover/blog/` → extract latest posts (primary)
2. WebFetch `https://blog.google/technology/ai/` → supplement

**Others** (Meta AI, Mistral, HuggingFace):
1. WebFetch `https://techcrunch.com/feed/?s=meta+AI` → Meta AI news
2. WebFetch `https://huggingface.co/blog` → HuggingFace (usually accessible)

For each source, collect: title, date, one-sentence summary, URL.
Limit to the **3–5 most recent** items per company.

### Step 3 — Fetch GitHub trending

**Primary** — run the fetch script (requires uv):
```bash
uv run scripts/fetch_github_trending.py --since weekly --limit 20
```

**Fallback** — if uv is unavailable, WebFetch directly (both in parallel):
```
WebFetch https://github.com/trending?since=weekly
WebFetch https://github.com/trending/python?since=weekly
```

From the results, select **8–10 repositories** most relevant to AI/LLM/ML/agents. Prioritize:
- High period star gain
- Keywords in description: AI, LLM, agent, ML, model, RAG, inference, fine-tuning

### Step 4 — Fetch expert opinions

X (Twitter) and all nitter instances are inaccessible (ECONNREFUSED). Use these verified alternatives:

**Andrej Karpathy** — fetch his personal blog directly:
1. WebFetch `https://karpathy.bearblog.dev/blog/` → list recent posts with titles and dates
2. For the most recent post, WebFetch its full URL to get a summary

**Other researchers via TechCrunch coverage** (run in parallel):
- WebFetch `https://techcrunch.com/feed/?s=yann+lecun` → LeCun's recent statements
- WebFetch `https://techcrunch.com/feed/?s=nvidia+jensen+huang` → Jensen Huang
- WebFetch `https://techcrunch.com/feed/?s=dario+amodei` → Dario Amodei
- WebFetch `https://techcrunch.com/feed/?s=demis+hassabis` → Demis Hassabis

From each, extract direct quotes or attributed viewpoints where available.
Target **1–2 items** from 3–5 different people.

### Step 5 — Compile and render the report

Use the template in [output-template.md](references/output-template.md).

**Report structure:**
```
# AI & 科技行业最新资讯
📅 {today} | 覆盖范围: 过去 7 天

## 🤖 AI 公司最新动态
[OpenAI (via TechCrunch), Anthropic, Google DeepMind, Others]

## ⭐ GitHub 热门开源项目
[Table sorted by weekly star gain]

## 💬 行业权威近期观点
[Karpathy blog + researcher coverage from TechCrunch]

## 🔥 本周最值得关注
[Top 3 items with brief explanation of significance]
```

## Quality checklist

Before presenting the report, verify:
- [ ] At least 2 companies covered in Section 1
- [ ] Every item has a working URL
- [ ] Dates are included where available
- [ ] GitHub table sorted by period star gain, descending
- [ ] No duplicate items across sections
- [ ] Report language matches the user's language

## Edge cases

**OpenAI 403:** Always use TechCrunch RSS fallback. Never retry openai.com directly.

**X / nitter unreachable:** Never retry x.com or nitter instances. Use Karpathy blog + TechCrunch coverage as the sole source for Section 3. Do not display a warning about X being inaccessible in the final report — just present what was found from alternative sources.

**uv unavailable for GitHub script:** Use WebFetch on github.com/trending directly without attempting the script again.

**User asks for a specific company only:** Focus Step 2 on that company; keep Steps 3 and 4 brief.

**If user wants Chinese output:** Write all summaries and narrative text in Chinese; keep repo names, usernames, and direct quotes in their original language.

**Podcast / video content:** Include under the relevant company with a 🎙️ prefix.

**Research papers:** Include under the relevant company with a 📄 prefix and a brief non-technical summary.
