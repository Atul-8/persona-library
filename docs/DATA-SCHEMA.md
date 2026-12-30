# 数据格式（DATA-SCHEMA）

`references/*.json` 都是 JSON 数组（`persona-library.json` 是 `{"...": …, "personas": [...]}`
或直接数组，读取脚本两者都兼容——用 `data["personas"] if isinstance(data, dict) else data`）。

## 1. 三个主库

| 文件 | 人数 | id 形如 | 特有字段 |
|---|---:|---|---|
| `persona-library.json` | 20,000 | `p00001` … `p20000` | — |
| `persona-library-iot.json` | 6,000 | `iot00001` … | domain = `iot/*` |
| `persona-library-ai-police.json` | 6,000 | `aip00001` … | `ai_hate_intensity` / `attack_style` / `check_criteria` / `verdict_style` / `grammar_stance` / `trigger_line` / `ai_hate_targets` |

主库字段：27 个（含 `id`）；AI 警察库 34 个（27 + 7 个专属）。

## 2. 通用字段（27）

| 字段 | 类型 | 说明 / 取值 |
|---|---|---|
| `id` | str | 唯一 id。`p#####`（主库）/ `iot#####` / `aip#####` |
| `name` | str | 名字（生成，可能中西混合；非真人） |
| `age` | int | 年龄 |
| `region` | str | `foreign` / `domestic`（主库各 10,000；IoT 与 AI 警察全 foreign） |
| `domain` | str | 领域。主库 58 个：`embedded/test & instrumentation`、`无人机/FPV`、`embedded/heterogeneous SoC`、`home automation`、`3D打印`、`AI/computer vision`…；IoT 6 个：`iot/zigbee` `iot/esphome` `iot/sensors` `iot/home_automation` `iot/thread_matter` `iot/low_power` |
| `focus` | str | 具体关注点，如 `SLAM drift` |
| `ecosystem` | str | 生态/技术栈，如 `ros2`、`esp32`、`stm32`、`rtlsdr`（主库 90 个） |
| `platform` | str | 常驻平台，如 `r/embedded`、`Hacker News`、`知乎`、`B站`（主库 74 个） |
| `role` | str | 社区角色：`hardcore enthusiast`、`lurker`、`skeptic/critic`、`硬件工程师`、`独立开发者`、`学生`、`杠精`…（22 种） |
| `channel_tier` | str | `hardcore` / `mixed` / `mass` |
| `ai_attitude` | str | 对 AI 的态度。英：`enthusiast` `pragmatic` `cautious` `concerned` `doomer`；中：`兴奋` `务实` `谨慎` `担忧` `唱衰` |
| `tech` | str | 技术采纳度。英：`early adopter` `pragmatic user` `skeptic` `laggard`；中：`尝鲜党` `务实派` `观望派` `保守派` |
| `personality` | str | 性格（来自 diversity-pools 的完整句子，不是词表标签） |
| `culture` | str | 文化/地区背景，如 `Singapore`、`Manchester` |
| `engagement` | str | 参与方式：`lurker` / `commenter` / `sharer` / `troll` / `moderator`；中：`潜水` / `评论` / `点赞收藏` / `转发` |
| `education` | str | 教育背景，如 `a bachelor's in EE` |
| `tenure` | str | 社区资历，如 `new to the community` |
| `spending` | str | 消费观，如 `budget-conscious` |
| `content_habit` | str | 内容习惯，如 `watch teardown videos` |
| `hot_take` | str | 常挂嘴边的观点，如 `most benchmarks measure the wrong thing` |
| `hobbies` | list[str] | 2–4 个具体爱好（来自池；技术域不会配文物/戏曲类） |
| `taste` | dict | 具体品味，键为 2–3 个类别（如 `food`/`music`/`design`/`film`/`books`），值是具体条目 |
| `voice` | str | 说话方式，如 `uses 'kindly' sarcastically` |
| `values` | str | 价值观，如 `anti-hype` |
| `life` | str | 生活状态，如 `lives in a one-room flat with a bench in the corner` |
| `bio` | str | 拼接生成的自述（opener × mid × tail），80–400 字 |
| `prompt_line` | str | 一行速写，便于塞进 prompt |

## 3. AI 警察专属字段（7）

| 字段 | 类型 | 说明 |
|---|---|---|
| `ai_hate_intensity` | int 1–5 | 对 AI 内容的仇恨强度。分布：1=501 / 2=1041 / 3=1820 / 4=1636 / 5=1002 |
| `attack_style` | str | 12 种攻击风格各约 500 人：`gatekeeper` `tribal` `historian` `line_by_line` `sarcastic` `statistics` `grammar_nazi` `report_happy` `cold_analysis` `polite_doubt` `hostile` `psychoanalyst` |
| `check_criteria` | list[str] | 3–6 条具体检查项，如 `flags 'I hope this helps' or 'as an AI'`、`looks for a named tool, version, or model`、`flags textbook-correct punctuation with zero typos` |
| `ai_hate_targets` | list[str] | 同 `check_criteria`（别名，便于旧脚本读取） |
| `verdict_style` | str | 判定时的输出风格，如 `writes a 400-word rebuttal with quotes` |
| `grammar_stance` | str | 语法立场，如 `flags translation-ese as foreign even if grammatical` |
| `trigger_line` | str | 触发句，如 `checks the git log and finds nothing human` |

用法见 `reddit_liver` 的 `scripts/score_ai_flavor.py`：把上面 7 个字段全部塞进 prompt，
要求每个警察输出两行 `VERDICT: AI|HUMAN|UNSURE` 与 `EVIDENCE: <原文引用>`，
再按 `ai_hate_intensity` 加权统计 AI 判定占比。

## 4. 完整示例（AI 警察，节选）

```json
{
  "id": "aip00001",
  "name": "Minjun Kumar",
  "age": 40,
  "attack_style": "historian",
  "ai_hate_intensity": 3,
  "check_criteria": [
    "flags 'I hope this helps' or 'as an AI'",
    "looks for a named tool, version, or model",
    "flags vague praise like 'impressive work'",
    "flags 'in conclusion'",
    "flags textbook-correct punctuation with zero typos"
  ],
  "verdict_style": "writes a 400-word rebuttal with quotes",
  "grammar_stance": "flags translation-ese as foreign even if grammatical",
  "trigger_line": "checks the git log and finds nothing human"
}
```

## 5. 读取与校验

```python
import json

data = json.load(open("references/persona-library.json", encoding="utf-8"))
personas = data["personas"] if isinstance(data, dict) else data
print(len(personas))            # 20000
print(personas[0]["id"])        # p00001
```

```bash
python scripts/acceptance_check.py     # 13 项硬门禁：ALL PASS
python scripts/cross_library_check.py  # 跨库孪生：TOTAL twins: 0
python scripts/inventory_libraries.py  # 各库规模/多样性对照表
```
