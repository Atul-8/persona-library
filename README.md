# persona-library

合成受众人物库 + 差异化池 + 生成器 + 硬验收器。用于内容评分（SSR）时以不同受众视角产出反应。

## 被谁使用（关联仓库）

评分流水线仓库：https://github.com/Atul-8/reddit_liver

```powershell
git clone https://github.com/Atul-8/reddit_liver.git
git clone https://github.com/Atul-8/persona-library.git   # 与之同级
# 在 reddit_liver 的 .env 里写:
# PERSONA_DIR=../persona-library/references
# PERSONA_LIB=persona-library.json
```

评分脚本按 `PERSONA_DIR` 读取本仓库 `references/`。

## 库

| 文件 | 人数 | 说明 |
|---|---|---|
| `references/persona-library.json` | 20,000 | 主库（中外各 10,000），18 字段 + name/age/hobbies/taste/voice/values/life + bio |
| `references/persona-library-foreign.json` | 10,000 | 主库国外拆分 |
| `references/persona-library-domestic.json` | 10,000 | 主库国内拆分（中文 bio） |
| `references/persona-library-iot.json` | 6,000 | IoT/智能家居：Zigbee 1200 / ESPHome 1200 / 传感器 1000 / 智能家居 1000 / Thread 800 / 低功耗 800 |
| `references/persona-library-ai-police.json` | 6,000 | AI 警察：12 种攻击风格 + 三维度咬文嚼字检查项（AI 指纹/个人观点/口语语法） |
| `references/persona-library.v1.json` | 20,000 | 主库 v1 备份（历史评分数据追溯用） |
| `references/persona-library-ai-hater.v1.json` | 3,000 | 旧 AI 厌恶库备份 |

## 字段

```
name, age, region, domain, focus, ecosystem, platform, role, channel_tier,
ai_attitude, tech, personality, culture, engagement, education, tenure,
spending, content_habit, hot_take, hobbies[], taste{}, voice, values, life,
bio, prompt_line, id
```

AI 警察额外字段：`ai_hate_intensity(1-5)`, `attack_style(12种)`, `check_criteria[]`,
`verdict_style`, `grammar_stance`, `trigger_line`。

## 差异化池

- `references/diversity-pools.json`（英）：personality 61 / hobbies 1776 / taste 5 类 / voice 60 / values 40 / life 50
- `references/diversity-pools-cn.json`（中）：personality 40 / hobbies 1363（tech 413 / life 444 / culture 499）/ taste 5 类 / voice 60 / values 53 / life 44

## 生成

```powershell
# 从骨架库重建（保留 domain/ecosystem/platform 分布，替换人味维度）
python scripts/rebuild_v3.py <骨架.json> --out references/persona-library-<领域>.json

# AI 警察库
python scripts/gen_ai_police.py
```

## 验收（硬门禁）

```powershell
python scripts/acceptance_check.py
# 必须 ALL PASS（13 项）
```

| 检查 | 阈值 |
|---|---|
| bio 唯一率 | 100% |
| name 池 | ≥ max(300, n×0.1) |
| taste 是 dict 且组合 | ≥ n×0.5 |
| voice/values/life 池 | 各 ≥ 40 |
| bio 结构指纹 top | ≤ n/100 |
| bio 3-gram 相似度中位数 | ≤ 0.05 |
| 字段完整性 | name/age/hobbies/taste/voice/values/life |
| 域名-爱好匹配 | 技术域无文物/戏曲爱好 |
| name 异常 | 无提取残留 |
| 标点 | 无重复拼接 |

## 审计工具

```powershell
python scripts/audit_deep.py            # 重复度/结构指纹/3-gram 相似度
python scripts/audit_diversity.py       # 池大小与分布
python scripts/inventory_libraries.py   # 全库对照表
python scripts/analyze_segments.py      # 按 role/ecosystem 分组（需评分结果）
```

## 版本说明

- 主库 v2（当前）：组件拼接 bio（250 结构）、taste 具体值、姓名组合池、中英分池。
- 主库 v1（备份）：早期版本，10 性格池、无 voice/hobbies/taste 字段；历史 `out/reactions_*.jsonl` 的 pid 对应 v1。
