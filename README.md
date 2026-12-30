# persona-library

合成受众人物库 —— 给内容评分流水线（SSR, Semantic Similarity Rating）用的 **20,000 个合成受众**，
外加两支 6,000 人的专题库（IoT / 智能家居、AI 警察）、差异化池、生成器与硬验收器。

> **English TL;DR** — Synthetic audience persona libraries for SSR content scoring:
> 20,000 general personas (10k foreign + 10k domestic), 6,000 IoT/home-automation personas and
> 6,000 "AI-police" personas that hunt AI-flavoured prose, plus diversity pools, generators and
> hard acceptance gates. All personas are procedurally synthesised — none are real people.
> Apache-2.0 licensed.

配套评分流水线：[`reddit_liver`](https://github.com/Atul-8/reddit_liver) —— 读本仓库的
`references/`，让 20,000 个 persona 各自写一条自由文本反应，再用 bge-m3 嵌入投影成 5 点分布。

---

## 1. 库里有什么

| 文件 (`references/`) | 人数 | 说明 |
|---|---:|---|
| `persona-library.json` | **20,000** | 主库：foreign 10,000 + domestic 10,000；58 个 domain / 74 个平台 / 22 种 role / 90 个 ecosystem |
| `persona-library-iot.json` | **6,000** | IoT / 智能家居：zigbee 1200 · esphome 1200 · sensors 1000 · home_automation 1000 · thread_matter 800 · low_power 800 |
| `persona-library-ai-police.json` | **6,000** | AI 警察：12 种攻击风格、仇恨强度 1–5、逐条 `check_criteria`，专审「AI 味」 |
| `persona-library-foreign.json` | 10,000 | 主库国外拆分 |
| `persona-library-domestic.json` | 10,000 | 主库国内拆分（中文 bio） |
| `persona-library.v1.json` | 20,000 | 主库 v1 备份（旧评分 `out/reactions_*.jsonl` 的 pid 对应 v1） |
| `persona-library-ai-hater.v1.json` | 3,000 | 旧 AI 厌恶库备份 |

主库画像以硬件/嵌入式/IoT/创客为主（esp32、stm32、rtlsdr、betaflight、prusa、ros2…），
因为最初的评分对象是 ESP32 / RTL-SDR 一类的项目帖。

### 差异化池与图谱

| 文件 | 内容 |
|---|---|
| `references/diversity-pools.json` | 英：personality 61 / hobbies 1776 / taste 5 类 / voice 60 / values 40 / life 50 |
| `references/diversity-pools-cn.json` | 中：personality 40 / hobbies 1363（tech 413 / life 444 / culture 499）/ taste 5 类 / voice 60 / values 53 / life 44 |
| `references/channel-atlas.json`、`ecosystem-catalog.json`、`event-pool.json`、`focus-atlas*.json`、`domains/main-config.json` | 平台/生态/焦点/事件的分布图谱，生成器按它们抽样 |

---

## 2. 快速使用（与 reddit_liver 配合）

```bash
git clone https://github.com/Atul-8/reddit_liver.git
git clone https://github.com/Atul-8/persona-library.git   # 与 reddit_liver 同级
cd reddit_liver
```

`.env`：

```dotenv
PERSONA_DIR=../persona-library/references
PERSONA_LIB=persona-library.json      # 或 persona-library-iot.json
NUM_PERSONAS=20000
REGIONS=foreign,domestic
```

```bash
python scripts/score_post.py --post posts/thread-power-c5.json     # 全量双维度评分
python scripts/score_ai_flavor.py --post posts/thread-power-c5.json --num 300   # AI 味门禁
```

> 没有本仓库也能跑 reddit_liver（它自带 200 人样例库，缺全量库时自动回退）；全量库用于正式评分与分析。

---

## 3. 一条 persona 长什么样

`references/persona-library.json` 里的第一条（节选）：

```json
{
  "id": "p00001",
  "name": "Omar",
  "age": 42,
  "region": "foreign",
  "domain": "robotics",
  "focus": "SLAM drift",
  "ecosystem": "ros2",
  "platform": "r/embedded",
  "role": "hardcore enthusiast",
  "channel_tier": "hardcore",
  "ai_attitude": "pragmatic",
  "tech": "skeptic",
  "personality": "compulsively precise — fixes your indentation in a screenshot",
  "culture": "Singapore",
  "engagement": "lurker",
  "education": "a bachelor's in EE",
  "tenure": "new to the community",
  "spending": "budget-conscious",
  "content_habit": "watch teardown videos",
  "hot_take": "most benchmarks measure the wrong thing",
  "hobbies": ["stencil", "truenas", "fancy work"],
  "taste": {"food": "clever", "music": "post-punk", "design": "priming"},
  "voice": "uses 'kindly' sarcastically",
  "values": "anti-hype",
  "life": "lives in a one-room flat with a bench in the corner",
  "bio": "Omar is a 42-year-old hardcore enthusiast in Singapore, …",
  "prompt_line": "hardcore enthusiast in Singapore; uses 'kindly' sarcastically; hobbies: stencil, truenas; pain: SLAM drift"
}
```

完整字段表、取值范围、AI 警察额外字段见 **[docs/DATA-SCHEMA.md](docs/DATA-SCHEMA.md)**。

---

## 4. 生成 / 重建

```bash
# 按现有分布重生成一整库（保留 domain/ecosystem/platform 分布，重抽人味维度）
python scripts/rebuild_v3.py references/persona-library.v1.json --out references/persona-library.json

# 生成 AI 警察库（6000 人）
python scripts/gen_ai_police.py

# 升级已有库（保留分布、替换同质化维度）
python scripts/upgrade_library.py
```

其它工具：`append_pools.py`（扩池去重）、`classify_cn_hobbies.py` / `rewrite_cn_hobbies.py`（中文爱好分组）、
`export_main_config.py`（导出主库分布）、`gen_special_personas.py`、`upgrade_ai_haters.py`。

生成器的完整玩法与踩坑见技能 **[`.agents/skills/persona-lib-gen/SKILL.md`](.agents/skills/persona-lib-gen/SKILL.md)**。

---

## 5. 硬验收（跑不过不交付）

```bash
python scripts/acceptance_check.py     # 三库 13 项，必须 ALL PASS
python scripts/cross_library_check.py  # 跨库孪生，必须 TOTAL twins: 0
```

本仓库当前状态（2026-12-30 实测）：

```
=== persona-library.json ===
=== persona-library-iot.json ===
=== persona-library-ai-police.json ===
ALL PASS

TOTAL twins: 0
```

13 项检查（阈值写死在 `acceptance_check.py` 里）：

| # | 检查 | 阈值 |
|---|---|---|
| 1 | bio 唯一率 | 100% |
| 2 | name 池 | ≥ max(300, n×0.1) |
| 3 | taste 是 dict | 100% |
| 4 | taste 组合 | ≥ n×0.5 |
| 5 | voice 池 | ≥ 40 |
| 6 | values 池 | ≥ 40 |
| 7 | life 池 | ≥ 40 |
| 8 | bio 结构指纹 top | ≤ n/100 |
| 9 | bio 3-gram 相似度中位数 | ≤ 0.05 |
| 10 | 字段完整性 | name/age/hobbies/taste/voice/values/life |
| 11 | 域名-爱好匹配 | 技术域不得出现文物/戏曲类爱好 |
| 12 | name 异常 | 无提取残留 |
| 13 | 标点 | 无重复拼接 |

审计工具：`audit_deep.py`（重复度/结构指纹/3-gram）、`audit_diversity.py`（池大小与分布）、
`inventory_libraries.py`（全库对照表）。

---

## 6. 目录结构

```
references/        三个库 + 拆分/备份 + 差异化池 + 图谱（约 116 MB）
scripts/           生成器 / 验收器 / 审计工具 / 分组分析
  acceptance_check.py      13 项硬验收（ALL PASS）
  cross_library_check.py   跨库孪生（twins=0）
  rebuild_v3.py / gen_ai_police.py / upgrade_library.py / …
  inventory_libraries.py / audit_deep.py / audit_diversity.py
  analyze_segments.py      按 role/ecosystem 分组的评分分析（读评分结果）
.agents/skills/    persona-lib-gen：建库/重建/验收的完整技能说明
docs/              DATA-SCHEMA.md：字段表 + 取值 + 示例
```

---

## 7. 许可与声明

- 代码与数据：**Apache License 2.0**（见 [LICENSE](LICENSE)、[NOTICE](NOTICE)）。
- **全部 persona 为程序合成的虚构人物**，姓名/年龄/爱好/生活均为随机组合生成的示例，不对应任何真实个人；
  数据中可能出现的观点与措辞只用于模拟受众反应。
- 引用与致谢：SSR 方法来自 Maier et al. 2025（arXiv:2510.08338）；配套实现见
  [`reddit_liver`](https://github.com/Atul-8/reddit_liver)。
