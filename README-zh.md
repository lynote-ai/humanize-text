<div align="center">

# Lynote Humanize Text

**将 AI 生成文本改写为自然人类文风的开源管线**

[![Product Hunt](https://img.shields.io/badge/Product%20Hunt-Launching%20Sept%2016-DA552F?logo=producthunt&logoColor=white)](https://www.producthunt.com/products/lynote-ai?launch=lynote-3)

[![Stars](https://img.shields.io/github/stars/lynote-ai/humanize-text?style=flat&color=yellow)](https://github.com/lynote-ai/humanize-text/stargazers)
[![License](https://img.shields.io/github/license/lynote-ai/humanize-text)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![Last commit](https://img.shields.io/github/last-commit/lynote-ai/humanize-text)](https://github.com/lynote-ai/humanize-text/commits)
[![Open in HF Spaces](https://huggingface.co/datasets/huggingface/badges/resolve/main/open-in-hf-spaces-sm.svg)](https://huggingface.co/spaces/Lynote/free-ai-detector)

[官网](https://lynote.ai) · [**Humanizer API**](https://lynote.ai/ai-humanizer-api) · [Product Hunt](https://www.producthunt.com/products/lynote-ai?launch=lynote-3) · [体验检测器](https://github.com/lynote-ai/ai-text-detector) · [Discord](https://discord.gg/NzcH5DYzBj) · [X](https://x.com/lynote_ai)
<br/>

  ![AtomGit](https://atomgit.com/babydx/humanize-text/star/new_badge.svg)

<p align="center">
  <img src="presentation/banner.png" alt="Humanize-Text" width="600"/>
</p>


<p align="center">
  <a href="README.md">English</a> | 中文
</p>

</div>

> 🚀 **新上线:Lynote Humanizer API。** 想在自己的应用、工作流或 SaaS 里接入拟人化能力?一个 REST 请求即可调用 Lynote 线上同款拟人化引擎,无需自己部署管线。**[获取 API Key → lynote.ai/ai-humanizer-api](https://lynote.ai/ai-humanizer-api)**

---

大多数"拟人化"工具都是黑盒,外面贴满营销话术。这个项目是开源的,你可以直接读它到底做了什么。

现在的方法是一条**结构优先(structure-first)的数据管线**,训练模型去改写*结构*、而不只是洗表层风格——完整实现见 [`training-data-pipeline/`](training-data-pipeline/)。原来的翻译链方案保留在下方,作为可运行的参考。

## 工作原理

现在的方法是一条**结构优先的数据管线**:为我们自研的 AI→人类改写模型构建 SFT + 偏好(KTO)训练数据,教模型去改写*结构*、而非只洗表层风格。完整实现、策略、测试,以及每阶段 50 条 demo 记录都在 [`training-data-pipeline/`](training-data-pipeline/)。

```mermaid
flowchart LR
    sources["公开 Crawl + 内部 private 对"] --> gates["质量 + 结构门"]
    gates --> split["确定性分层切分"]
    split --> sft["SFT 训练池"]
    sft --> reserve["预留不相交的 KTO 池"]
    reserve --> gen["6 条候选链 · 温度 0.3-1.0"]
    gen --> select["负样本选择 + 结构优先 60/20/20 配比"]
    select --> review["人审门"] --> kto["均衡的 KTO 训练 / 验证数据"]
```

- **SFT → KTO。** 监督阶段先学会改写任务;KTO(偏好)阶段再教它偏好真正的结构改写、而非表层编辑。
- **结构优先的负样本。** 按欠改写、结构破坏、语义漂移、过度改写、重复、拒答等信号挑选负样本——精确 60% 欠改写 / 20% 源文照搬 / 20% 严重失败 的配比。
- **受控的 Prompt 多样性。** 预先生成一池等价指令措辞,用固定种子采样,让模型泛化到不同措辞、而非绑定单一命令风格。
- **确定性、可审计。** 每对数据带 SHA-256 身份、种子化切分、版本化 YAML 策略、双层校验、人审门。不含权重、endpoint 或性能声明。

完整方法:[`DATA_CONSTRUCTION.zh-CN.md`](training-data-pipeline/docs/DATA_CONSTRUCTION.zh-CN.md) · [`ARCHITECTURE.zh-CN.md`](training-data-pipeline/docs/ARCHITECTURE.zh-CN.md) · [`PROMPTS.zh-CN.md`](training-data-pipeline/docs/PROMPTS.zh-CN.md)

---

## 旧方案参考:v1.x 翻译链

*下面的翻译链是我们早期的公开探索,仍可运行、作为可读参考保留——当前方法是上面的结构优先管线。*

### 逐步管线

| 步骤 | 引擎 | 转换方向 | 目的 |
|------|------|---------|------|
| 1 | LLM (温度 1.3) | 输入 → 中文（中文改写） | LLM 拟人化改写 + 语言转换 |
| 2 | LLM (温度 1.3) | 中文 → 日语（日语改写） | 二次 LLM 拟人化,携带步骤 1 历史 |
| 3 | 谷歌翻译 | 日语 → 芬兰语（一轮翻译） | 第一次翻译,远距离语种结构扰动 |
| 4 | 小牛翻译 | 芬兰语 → 英语（二轮翻译） | 第二次翻译,跨引擎重构 |

### 为什么这条链路有效

1. **步骤 1–2（LLM 改写）:** 可配置的 LLM 提供商（默认 DeepSeek,可选 OpenRouter）在温度 1.3 下边翻译边改写,通过创造性变化打破 AI 统计指纹。步骤 2 携带步骤 1 作为对话历史,保证连贯的拟人化效果。
2. **步骤 3–4（多引擎翻译）:** 两个不同 NMT 引擎（谷歌 → 小牛）引入叠加的结构变化,任何单引擎指纹都无法存活。
3. **远距离语种:** 中文 → 日语 → 芬兰语,每一跳都最大化语言距离,确保在重构回英语前完成彻底的结构重组。

## 快速开始

```bash
git clone https://github.com/lynote-ai/humanize-text.git
cd humanize-text
pip install -r requirements.txt
cp config/config.example.toml config/config.toml   # 填入你的 API Key
python -m src.standard.pipeline --input draft.txt
```

## 层级 Tiers

| 层级 | 作用 | 适合 |
|---|---|---|
| `standard` | 2 次 LLM 改写 + 2 次翻译跳转 | 默认平衡 |
| `advanced` | 额外多轮 LLM 重写 | 更深度重构 |
| `focus` | 额外检测引导反馈循环 | 最大程度重构 |


**使用须知。** 本工具用于提升 AI 辅助草稿的可读性与自然语感。如果你在学术场景写作,请遵守所在机构关于 AI 使用与披露的规定。

> **重要:** 检测器分数是概率性的。本项目不保证改写后的文本会被判定为人类撰写,也不应被用于伪造作者身份或规避机构政策。

> **本仓库的定位。** 这里的管线是我们团队 2026 年初的公开探索 —— 是我们**当时**找到的最有效方案,开源出来供任何人阅读、运行和二次开发。此后我们已远远超越了它: Lynote.ai 现在运行的是**我们自研的检测 + 拟人化模型**,用一条结构优先的 SFT + KTO 数据管线(方法见 [`training-data-pipeline/`](training-data-pipeline/))在精选高质量数据集上训练。
>
> **相较本仓库的开源链路,当前 Lynote.ai 拟人化引擎的检测器绕过率提升约 30%、输出质量相对提升约 50% —— 两者都是相对本链路的提升。** 检测侧吸收了"人类写作与 AI 写作到底差在哪"的最新研究 —— 差别不在表层风格,而在篇章级的*叙事*结构（如 **[StoryScope](docs/research-notes.md)** 研究,UMD 与 Google DeepMind,COLM 2026）。只做风格层改写已经不够 —— 这正是这条开源链路存在天花板的原因。
>
> **本仓库仍是一个忠实、可运行的参考实现。想要当前最佳效果,请试用 [Lynote.ai](https://lynote.ai)。**

---

## Lynote.ai — 超越 Standard

<p align="center">
  <a href="https://lynote.ai/ai-humanizer">
    <img src="https://github.com/lynote-ai/humanize-text/raw/main/presentation/humanizer.png" alt="Humanize-Text" width="100%">
  </a>
</p>

上面的 Standard 管线只是**三个层级之一**,各有取舍:

| 层级 | 风格保留度 | 速度 | 方案 |
|------|-----------|------|------|
| **Standard**（本仓库） | 最好 | 快 | 翻译链 |
| **Advanced** | 良好 | 中等 | 翻译链 + LLM 多轮重写 |
| **Focus** | 一般 | 较慢 | 翻译链 + 检测引导反馈循环 |

**[Lynote.ai](https://lynote.ai)** 融合全部三个层级,自动为每段文本选择最优方案:

- **智能层级选择** — 分析文本,逐段选择 Standard、Advanced 或 Focus
- **自适应组合** — 可在同一文档内混合使用多个层级
- **支持 80+ 种语言** — 英语、中文、日语、韩语、西班牙语、法语、德语等
- **粘贴即用** — 无需部署,无需 API Key,无需配置

<p align="center">
  <a href="https://lynote.ai"><img src="https://img.shields.io/badge/免费试用_Lynote.ai-brightgreen?style=for-the-badge" alt="免费试用 Lynote.ai"></a>
</p>

---

## Lynote Humanizer API — 面向开发者

自己跑本仓库的管线,需要配置 LLM Key、翻译引擎和服务器。如果你只是想**在自己的产品里**用上拟人化能力,[Lynote Humanizer API](https://lynote.ai/ai-humanizer-api) 通过一个接口提供与 Lynote.ai 同款的引擎:

- **一次同步 REST 调用** — 发送文本,直接以 JSON 返回改写结果,无需轮询、任务队列或 Webhook。
- **按请求精细控制** — 10+ 种 Purpose 选项,以及 Readability(可读性)和 Detection Bypass 设置。
- **保留格式** — 输入中的 Markdown 和换行会原样保留到输出。
- **支持 80+ 种语言** — 英语、中文、西班牙语、葡萄牙语、法语效果尤佳。
- **计费简单** — 按输入词数计费,每词 1 credit;中文按字数计,1 个字计 1 个词;输出不计费。

```bash
curl https://api.lynote.ai/v1/humanize \
  -H "Authorization: Bearer $LYNOTE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"text": "Your AI-generated draft here", "readability": "University", "purpose": "Academic"}'
```

<p align="center">
  <a href="https://lynote.ai/ai-humanizer-api"><img src="https://img.shields.io/badge/获取_API_Key-Lynote_Humanizer_API-blue?style=for-the-badge" alt="获取 Lynote Humanizer API Key"></a>
</p>

套餐、速率限制和完整文档:**[lynote.ai/ai-humanizer-api](https://lynote.ai/ai-humanizer-api)**

---

## 运行方式

| 方式 | 适合人群 | 操作 |
|------|---------|------|
| Lynote.ai | 所有人 — 全层级,零部署 | 访问 [lynote.ai](https://lynote.ai) |
| **Lynote Humanizer API** | 需要在自己应用中集成拟人化的开发者 | 在 [lynote.ai/ai-humanizer-api](https://lynote.ai/ai-humanizer-api) 获取 Key |
| n8n 工作流 | 无代码自动化用户 | 导入 [`n8n/humanize_standard.json`](n8n/humanize_standard.json) |
| Python 脚本 | 开发者 | 见下方 |

### Python

```bash
git clone https://github.com/lynote-ai/humanize-text.git
cd humanize-text
pip install -r requirements.txt
cp config/config.example.toml config/config.toml
# 在 config.toml 中填入 API 密钥（见下方示例）
python -m src.standard.pipeline --input "你的 AI 生成文本"
```

**DeepSeek（默认）：**

```toml
[api_keys]
deepseek_api_key = "sk-..."
niutrans_api_key = "your-key"

[llm]
provider = "deepseek"
```

**OpenRouter：**

```toml
[api_keys]
openrouter_api_key = "sk-or-..."
niutrans_api_key = "your-key"

[llm]
provider = "openrouter"
model = "deepseek/deepseek-chat"
```

**Atlas Cloud：**

```toml
[api_keys]
atlascloud_api_key = "ak-..."
niutrans_api_key = "your-key"

[llm]
provider = "atlascloud"
model = "qwen/qwen3.5-flash"
```

**OrcaRouter：**

```toml
[api_keys]
orcarouter_api_key = "sk-orca-..."
niutrans_api_key = "your-key"

[llm]
provider = "orcarouter"
model = "deepseek/deepseek-chat"
```

**TrustedRouter：**

```toml
[api_keys]
trustedrouter_api_key = "sk-tr-..."
niutrans_api_key = "your-key"

[llm]
provider = "trustedrouter"
model = "deepseek/deepseek-v4-flash"
```

可通过 `[llm].base_url` 或环境变量 `LLM_BASE_URL` / `LLM_API_KEY` 覆盖 API 端点。完整说明见 [docs/configuration.md](docs/configuration.md)。

### n8n 工作流

1. 将 `n8n/humanize_standard.json` 导入你的 n8n 实例
2. 在 HTTP Request 节点中配置 LLM API Key 和 URL（默认为 DeepSeek；可改为 OpenRouter 的 `https://openrouter.ai/api/v1/chat/completions`）
3. 运行 — 输入文本,输出拟人化结果

---

## 真实样例展示 — 5 组完整中间步骤输出

> 以下结果来自**旧方案(v1.x 翻译链)**,非当前的结构优先管线。

我们在 5 段真实输入文本上端到端运行了管线,并保存了每一步的中间输出。在这些样本上,5 段最终输出都被我们测试的检测器判定为 `human`。这些是开源链路的示例轨迹,并非保证 —— 检测是概率性的,且随检测器和版本而变（见本文顶部说明）。

| # | 主题 | 检测结果 | 置信度 |
|---|------|---------|--------|
| [01](examples/showcase/example_01.md) | 量子计算 | `human` | 0.9997 |
| [02](examples/showcase/example_02.md) | 量子准备度战略 | `human` | 0.9982 |
| [03](examples/showcase/example_03.md) | 可持续供应链 | `human` | 0.7810 |
| [04](examples/showcase/example_04.md) | 财商教育 | `human` | 0.9924 |
| [05](examples/showcase/example_05.md) | 学术同行评议 | `human` | 0.7218 |

每个样例展示: 原始输入 → 步骤 1（中文改写）→ 步骤 2（日语改写）→ 步骤 3（一轮翻译）→ 步骤 4（二轮翻译,最终输出）。完整轨迹见 [`examples/showcase/`](examples/showcase/)。

---

## 质量指标

在 50 组文本对上经专家评估：

| 维度 | 评分（满分 10 分） |
|------|-------------------|
| 信息完整性 | 10.0 |
| 语言流畅度 | 9.0 |
| 风格适应性 | 8.8 |
| 可读性 | 9.2 |
| 创意与感染力 | 8.5 |
| **综合评分** | **9.1** |

- **关键信息保留率：** 100%（50/50 组）
- 所有文本均完整保留原文关键信息，无重大遗漏或意义扭曲

> 以上评分仅衡量**旧方案(v1.x 翻译链)**的输出,是旧方案的静态指标,非当前结构优先方法、也非顶部提到的 Lynote.ai 数据。

---

## 与其他层级对比

| | Standard（本仓库） | Lynote.ai |
|---|---|---|
| 可用层级 | 仅 Standard | Standard + Advanced + Focus |
| 层级选择 | 手动 | 逐段自动 |
| 风格保留度 | 最好 | 自适应 — 逐段取最优 |
| 部署 | Python + API Key | 零部署 |
| 适合 | 风格敏感内容 | 任意内容类型 |

---

## 文档

- [管线技术详解](docs/pipeline.md) — v1.5 生产管线
- [4 种方法论参考](docs/techniques.md) — v1.0 底层方法
- [研究笔记](docs/research-notes.md) — 为什么纯风格改写有天花板（StoryScope, COLM 2026）
- [训练数据管线](training-data-pipeline/) — 当前的结构优先 SFT + KTO 数据方法
- [配置指南](docs/configuration.md)
- [n8n 工作流指南](docs/n8n-guide.md)
- [Lynote.ai 与开源版对比](docs/lynote-comparison.md)
- [常见问题](docs/faq.md)

### 仓库结构

```
training-data-pipeline/      # ★ 当前方法 — 结构优先 SFT + KTO 数据管线
├── code/                    # 有序阶段 a–f、harness、测试
├── configs/  data/demos/    # 版本化策略 + 每阶段 50 条 demo
└── docs/                    # ARCHITECTURE、DATA_CONSTRUCTION、PROMPTS

src/                         # 旧方案 v1.x 翻译链参考（可运行）
├── standard/                # Standard 管线（4 步链路,CLI 入口）
│   ├── pipeline.py          # 4 步链路,CLI 入口
│   ├── llm_client.py        # OpenAI 兼容客户端（DeepSeek / OpenRouter）
│   ├── llm_rewriter.py      # LLM 拟人化改写
│   └── translators.py       # 谷歌 + 小牛引擎
│
└── methodologies/           # v1.0 四方法论参考实现
    ├── humanizer.py         # v1.0 dispatcher + FastAPI 应用
    ├── translation_chain.py # 方法 1
    ├── llm_rewriter.py      # 方法 2
    ├── detection_pipeline.py# 方法 3
    ├── mixed_engine.py      # 方法 4
    ├── postprocess.py
    ├── detectors/           # 方法 3 检测器
    └── utils/

examples/
├── example_usage.py         # ★ v1.5.1 最小入口
├── showcase/                # ★ 5 组真实样本 + 中间步骤输出
└── legacy/                  # v1.0 示例 + 四方法对比输出
```

---

---
## 局限性

往返翻译会损失精度。技术术语和引用可能发生漂移,越深的层级会用更多原文风格换取更多重构。如果你处理的内容对措辞精确性要求很高,请仔细核对输出,不要盲信管线。

没有任何改写方法能让文本可靠地不被检出。检测器的更新速度快过管线,结果也随输入长度、主题以及你面对的具体检测器而变。请把 `showcase/` 的结果当作快照,而非保证。

## 相关

- [Lynote AI 检测器](https://lynote.ai/ai-detector) — 句子级评分,免费
- [Lynote AI 拟人化](https://lynote.ai/ai-humanizer) — 本管线的托管版本
- [Lynote Humanizer API](https://lynote.ai/ai-humanizer-api) — 以 REST API 形式接入托管版拟人化引擎
- [Hugging Face Space](https://huggingface.co/spaces/Lynote/free-ai-detector) — 无需安装即可试用

## 开源协议

MIT License。详情见 [LICENSE](LICENSE)。

---

## 支持与联系

⭐ 如果这套一体化文本拟人化工具对你有帮助，欢迎给这个仓库点个 **Star**。

⭐ 国内用户也可以通过 AtomGit 镜像访问：https://atomgit.com/babydx/humanize-text

🌐 访问官网 [lynote.ai](https://lynote.ai) 解锁完整高级功能。

🔌 **需要 API?** 访问 [lynote.ai/ai-humanizer-api](https://lynote.ai/ai-humanizer-api) 获取 Humanizer API Key。

💬 有疑问、功能建议或使用问题？欢迎在 [Discussions](https://github.com/lynote-ai/humanize-text/discussions) 发起讨论。

