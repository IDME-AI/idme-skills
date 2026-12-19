# 维护 IDME Skills

## 选择分类

按用户要完成的主要任务选择一个目录。跨场景技能保留一份，在首页的相关任务中链接到它。

| 目录 | 适用任务 | 示例 |
| --- | --- | --- |
| `skills/research/` | 文献、选题、试验、数据、绘图、写作和评审 | `research-paper-reading` |
| `skills/teaching/` | 教材、专著研讨与课程设计 | `teaching-course-design` |
| `skills/field/` | 工程现场记录、监测复核和问题研判 | `field-microseismic-qc` |

## 命名和内容

- 使用 `类别-领域或对象-任务` 的英文短名。按需省略领域，只用小写字母、数字和单个连字符，最多 63 个字符。相同任务沿用相同后缀，如 `cs-data-preparation` 和 `mining-data-preparation`。
- 目录名与 `SKILL.md` 的 `name` 完全一致。正文一级标题与 `agents/openai.yaml` 的 `display_name` 使用同一个中文名称。默认提示词写明 `$技能名` 和具体任务。
- 在 `description` 中交代技能能做什么、适用情形和关键边界。配套文件按需放入 `references/`、`assets/`、`templates/`、`examples/` 或 `scripts/`。在入口中指明何时使用这些文件，使用相对路径。
- 示例使用合成或获准共享并已脱敏的数据。不要提交凭据、原始现场资料、个人路径、嵌套仓库或运行产物。

## 提交前检查

更新[首页目录](README.md)和分类计数。重命名时同步修改调用示例和[迁移表](docs/migration.md)。新增脚本请附最小可运行样例，测试至少一项可核对的输出。

在仓库根目录用 Python 3.10 或更新版本运行以下命令。PyYAML 仅供仓库校验使用。

```sh
python -m pip install -r requirements-dev.txt
python tools/validate.py
python -m unittest discover -s tests -v
```

结构检查覆盖名称、元数据、本地链接和首页索引。示例测试会在临时目录中生成结果。提交变更时说明适用场景、验证方式以及旧用户是否需要迁移。
