# IDME Skills

面向科研、教学和工程现场的中文 Agent Skills。每项技能都可以单独安装，包含任务说明和所需的参考资料、模板或脚本。

[科研 · 22](#科研技能)　·　[教学 · 3](#教学技能)　·　[现场 · 4](#现场技能)　·　[安装与调用](#安装与调用)　·　[旧名称对照](docs/migration.md)

## 从任务开始

- **准备开题**　先用[文献检索](skills/research/research-literature-search/SKILL.md)建立候选清单，再用[研究空白识别](skills/research/research-gap-analysis/SKILL.md)核对选题依据，最后起草[研究方案](skills/research/research-proposal-drafting/SKILL.md)。
- **准备一节课**　用[教材精读](skills/teaching/teaching-textbook-reading/SKILL.md)提炼先修知识与易错点，把结果交给[课程设计](skills/teaching/teaching-course-design/SKILL.md)安排活动和评价。
- **复核监测异常**　用[现场记录整理](skills/field/field-mining-records/SKILL.md)关联台账与原始资料，通过[异常识别](skills/field/field-mining-monitoring/SKILL.md)定位时段，再用[现场问题研判](skills/field/field-mining-diagnosis/SKILL.md)列出需补查的证据。

## 安装与调用

有仓库读取权限的用户可以让 Codex 按目录安装单项技能。以论文精读为例，发送以下请求。

> 请从 GitHub 仓库 IDME-AI/idme-skills 安装 skills/research/research-paper-reading。

也可以在已配置 GitHub 访问权限的 PowerShell 中运行以下命令，将一个完整技能目录复制到个人 Codex 技能目录。遇到同名目录时，先检查已有版本。

```powershell
git clone https://github.com/IDME-AI/idme-skills.git
if ($LASTEXITCODE -ne 0) { throw "请检查仓库访问权限和目标目录" }
$homeDir = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME ".codex" }
$target = Join-Path $homeDir "skills/research-paper-reading"
if (Test-Path -LiteralPath $target) { throw "该技能已安装" }
New-Item -ItemType Directory -Force -Path (Split-Path $target) | Out-Null
Copy-Item -Recurse -LiteralPath "idme-skills/skills/research/research-paper-reading" -Destination $target
```

重启 Codex 后附上论文，输入示例提示词。

> 请用 $research-paper-reading 精读这篇论文。列出三个核心主张、各自对应的证据和文中尚未验证的假设，标明页码。

安装其他技能时，将路径和调用名换成下表对应项。部分技能附带本地 Python 脚本，建议使用 Python 3.10 或更高版本。每个技能的入口文件给出了适用范围和配套资源。

## 科研技能
### 文献检索与阅读

| 技能 | 用途 | 调用名 |
| --- | --- | --- |
| [学术文献检索](skills/research/research-literature-search/SKILL.md) | 围绕主题构造检索式、筛选文献、核验来源并记录检索边界 | `research-literature-search` |
| [文献综述](skills/research/research-literature-review/SKILL.md) | 组织综述问题、检索筛选、研究主题综合并说明证据局限 | `research-literature-review` |
| [论文精读](skills/research/research-paper-reading/SKILL.md) | 分层阅读论文，解释研究问题、方法结果并标出证据与阅读限制 | `research-paper-reading` |
| [论文对比](skills/research/research-paper-comparison/SKILL.md) | 按统一维度横向比较论文、梳理差异并评估结果可比条件 | `research-paper-comparison` |
| [文献引用管理](skills/research/research-citation-management/SKILL.md) | 核对引用元数据、重复条目、格式、DOI及文内文末对应关系 | `research-citation-management` |

### 选题与研究方案

| 技能 | 用途 | 调用名 |
| --- | --- | --- |
| [研究空白识别](skills/research/research-gap-analysis/SKILL.md) | 核查研究空白和贡献依据，评估可行性并提出后续验证路径 | `research-gap-analysis` |
| [研究构想评估](skills/research/research-idea-evaluation/SKILL.md) | 比较研究构想的新颖性、价值、可行性、风险和最小验证步骤 | `research-idea-evaluation` |
| [研究方案撰写](skills/research/research-proposal-drafting/SKILL.md) | 把研究问题转成目标、方法路线、预期结果、风险和待补依据 | `research-proposal-drafting` |

### 计算机科学

| 技能 | 用途 | 调用名 |
| --- | --- | --- |
| [计算机基准检索](skills/research/research-cs-benchmark-search/SKILL.md) | 检索和核实 Benchmark、数据集、指标、基线、版本与许可限制 | `research-cs-benchmark-search` |
| [计算机实验设计](skills/research/research-cs-experiment-design/SKILL.md) | 规划数据划分、基线、消融、指标、统计与可复现实验记录 | `research-cs-experiment-design` |
| [计算机实验数据准备](skills/research/research-cs-data-preparation/SKILL.md) | 检查数据质量、标签、重复和泄漏风险并记录处理与划分依据 | `research-cs-data-preparation` |
| [计算机实验结果分析](skills/research/research-cs-result-analysis/SKILL.md) | 解释实验指标、基线、消融和误差并标明稳健性与结论边界 | `research-cs-result-analysis` |
| [计算机架构与流程图绘制](skills/research/research-cs-diagram-design/SKILL.md) | 把研究方法组织成清晰可编辑的架构图、流程图或机制示意图 | `research-cs-diagram-design` |

### 采矿工程与岩石力学

| 技能 | 用途 | 调用名 |
| --- | --- | --- |
| [采矿试验设计](skills/research/research-mining-experiment-design/SKILL.md) | 围绕采矿研究问题选择试验设计，优化对照、因素组合与测量安排 | `research-mining-experiment-design` |
| [岩石真三轴试验设计](skills/research/research-true-triaxial-design/SKILL.md) | 设计岩石真三轴试验，核对加载路径、试件分组与三向载荷 | `research-true-triaxial-design` |
| [采矿数据准备](skills/research/research-mining-data-preparation/SKILL.md) | 对齐采矿数据的时间、测点、单位与工况，保留清洗过程和记录映射 | `research-mining-data-preparation` |
| [采矿数值模拟分析](skills/research/research-mining-simulation-analysis/SKILL.md) | 梳理采矿数值模型与工况，通过参数敏感性和实测校核解释结果 | `research-mining-simulation-analysis` |
| [采矿研究结果分析](skills/research/research-mining-result-analysis/SKILL.md) | 结合试验、监测与模拟证据解释采矿现象，辨析机理及结论适用范围 | `research-mining-result-analysis` |
| [采矿工程示意图绘制](skills/research/research-mining-diagram-design/SKILL.md) | 将工程资料绘成可编辑的采矿示意图，清晰表达空间、连接与监测关系 | `research-mining-diagram-design` |

### 论文写作与评审

| 技能 | 用途 | 调用名 |
| --- | --- | --- |
| [论文大纲设计](skills/research/research-paper-outline/SKILL.md) | 规划论文论证主线、章节职责、证据安排、段落衔接和待补内容 | `research-paper-outline` |
| [学术论文写作](skills/research/research-paper-writing/SKILL.md) | 撰写或修改学术论文并检查结构、证据支持、术语和结论一致性 | `research-paper-writing` |
| [论文模拟审稿](skills/research/research-paper-review/SKILL.md) | 评估论文问题、方法、证据和表达，提供分级且可执行的修改意见 | `research-paper-review` |

## 教学技能

| 技能 | 用途 | 调用名 |
| --- | --- | --- |
| [教材精读](skills/teaching/teaching-textbook-reading/SKILL.md) | 提炼教材知识结构、公式适用条件与易混点，形成可用于教学的解读 | `teaching-textbook-reading` |
| [学术专著研读](skills/teaching/teaching-monograph-reading/SKILL.md) | 重建专著的问题、假设与论证脉络，解释理论贡献、争议和适用边界 | `teaching-monograph-reading` |
| [课程设计](skills/teaching/teaching-course-design/SKILL.md) | 从学习目标反向设计课程内容、活动和评价，适配学情与教学资源 | `teaching-course-design` |

## 现场技能

| 技能 | 用途 | 调用名 |
| --- | --- | --- |
| [矿山现场记录整理](skills/field/field-mining-records/SKILL.md) | 关联巡检文字、照片与采样记录，整理可核对的现场台账和事件经过 | `field-mining-records` |
| [矿山监测异常识别](skills/field/field-mining-monitoring/SKILL.md) | 结合阈值、历史基线与测点关联识别监测异常，定位值得优先复核的事件 | `field-mining-monitoring` |
| [矿山现场问题研判](skills/field/field-mining-diagnosis/SKILL.md) | 综合现场证据比较可能原因，核对适用条款并提出有针对性的复核路径 | `field-mining-diagnosis` |
| [深地微震事件质检与班报](skills/field/field-microseismic-qc/SKILL.md) | 复核深埋隧道微震目录，分离爆破与缺测，生成可追溯的图表班报 | `field-microseismic-qc` |

现场示例中的数据和阈值仅供演示。实际项目需核实数据来源、监测方案和适用规范，由项目专业人员复核。技能输出不能作为施工指令或预警签发依据。

## 维护

参见[贡献指南](CONTRIBUTING.md)，了解命名规则、目录结构和提交前检查。已安装旧版的用户可查阅[技能名称对照](docs/migration.md)。
