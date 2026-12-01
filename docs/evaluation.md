# 授权真实照片评测

**简体中文** | [English](evaluation.en.md) | [文档索引 / Documentation index](README.md)

真实评测只运行本地视觉路径，不调用 OpenAI、Anthropic 或第三方中转站。照片、
带识别含义的文件名及报告默认放在 Git 忽略的 `eval_data/`、`eval_outputs/`；
清单中的授权声明只是审计记录，不能替代适用地区所需的真实同意流程。
免责声明、作者致谢和“通知即删”也不是授权，详见
[第三方内容政策](../THIRD_PARTY_CONTENT.md)。

## 1. 建立数据集

```bash
mkdir -p eval_data/release-01 eval_outputs
cp docs/eval_manifest.example.json eval_data/release-01/eval_manifest.json
shasum -a 256 eval_data/release-01/standing-plain-001.jpg
```

把输出的 64 位哈希填入清单。评测开始前会验证所有文件的 SHA-256；图片被替换、
重新压缩或旋转后必须重新标注版本和哈希，避免结果与实际输入脱节。
文件格式与上传入口一致，支持 JPEG（`.jpg`、`.jpeg`）和 PNG；WebP 在清单校验时拒绝。

清单必须包含：

- `schema_version`：现行发布策略为 `2`；候选预览 `3` 见下文。版本 1 不含逐图权利证据，不能再作为 G3
  发布凭据；迁移时应逐张核实，不能从数据集级声明自动推断。
- `dataset`：数据集名称、版本、权利基础、评测用途批准、个人数据标记和保留策略。
- `thresholds`：最小样本数与发布质量阈值。
- `cases`：稳定案例 ID、相对文件路径、SHA-256、逐图权利证据、场景标签和人工真值。

每个案例的 `rights` 必须记录：

- `copyright_basis`：`self_owned`、`written_permission`、`open_license` 或
  `public_domain`；数据集混合多类来源时，`dataset.rights_basis` 必须为 `mixed`。
- `author_or_rightsholder` 与 `verified_on`。
- 自有/书面许可使用不含个人信息的 `permission_reference`；开放许可/公有领域使用
  原始 `source_url`、精确 `license_identifier` 与 `license_url`。
- `depicts_identifiable_person` 与独立的 `subject_authorization`。可识别人物必须是
  `self` 或 `documented_consent`；开放许可不自动满足这一项。
- `evaluation_use_approved=true` 与 `redistribution_allowed`。后者即使为 true 也不表示
  应把原图提交到仓库。

只有搜索结果、转载页、署名、感谢或下架承诺的图片均不合格。网络图片必须先找到
原始资源页并逐项核实；无法确认时保持在评测集之外。

部件和颜色必须使用项目规范名称。`dominant_colors` 可提供最多三个可接受主色；
预测前三色命中任意一个即算成功。`tags` 只允许小写 ASCII，便于跨报告统计。

## 2. 数据集分层

首个发布基线建议至少 30 张，并避免同一人物连续照片构成虚假的大样本。至少覆盖：

- 全身、半身/特写、坐姿或遮挡；
- 纯色背景、室内杂乱背景、低对比背景；
- 有/无裙摆、深浅肤色、浅色/深色服装；
- 横图、竖图、带 EXIF 旋转的手机照片。

报告会输出 `tag_counts`。`--release` 检查最低覆盖；发布审核者仍需检查分布、
照片真实性、标签准确性，并确保测试集没有被用于针对性调参。

严格模式固定要求至少 30 个不同 SHA-256，且禁止重复图片内容；每例必须有裙摆和
主色标签，并覆盖有/无裙摆。场景组至少各含五例：`full-body`、`half-body` 或 `close-up`、
`seated` 或 `occluded`、`plain-background`、`complex-background`、`low-contrast`。
哈希去重不能识别裁剪、转码或同一对象的近重复照片，标签也不能自动证明场景真实。

严格模式取清单阈值与固定下限的较大值：30 例、单例部件召回 0.5、宏 F1 0.6、
单例通过率/裙摆准确率/主色准确率 0.8、图解有效率、可钩率及 Parade 导出率 1.0。
报告另列 `release_readiness.automated_passed` 和阻断原因；`summary.passed` 仅表示质量指标。

> **环形起针（审核 F-10，策略 v3 起单列）**：环形/锁针起针的部件（独立裙筒腰部）
> 无法被当前 Parade 导出器忠实表达——按魔法环 `scNinc` 导出会把开口圆筒变成闭合
> 圆片，故仍记 `complete=False`。发布数据集必须覆盖有裙案例，策略 v2 的“严格完整
> 导出率 1.0”因此在逻辑上无法达标。策略 v3 把环形起针和跨部件预留半针接合登记为
> 导出器声明不支持的构造（`parade_export.unsupported_constructions`），门槛只要求
> 其余内容完整翻译；严格完整率另报 `parade_complete_rate`，不再高估也不再自相矛盾。
> 锁针起环语法落地后，这类部件应恢复为严格完整导出。
>
> 默认运行器与无交互 CLI 使用同一条全自动生成路径：基础四部件来自模板，
> 轮廓出现耳朵、裙子或尾巴候选时自动加入相应部件；显式指定 `--parts` 仍优先。
> 这些候选是未经真实照片校准的启发式，并非高置信度预测，可能误报或漏报。
> 照片界面的确认草稿仍只显示提示，不预勾选；界面确认结果不混入此自动评测。
> 交付评分只看实际生成的 `params.parts`，分析、结构和交付仍须一致。
> 门禁阈值未降低；合成图上能超过模板基线不代表真实照片或发布门禁已通过。
`release_approved` 固定为 false：自动检查不能替代授权证据审核及实体试钩。

报告版本为 `6`：默认运行器在 `evaluator.part_selection` 中记录自动轮廓候选，
自定义运行器为 `null`；版本 5 加入非门禁提示统计。发布策略仍为 `3`，输入清单仍为 `2`。
版本 `4` 起新增可钩率，Parade 门槛单列声明不支持的构造；旧报告需重跑以取得新增指标。默认运行器按产品默认的
Q 版头身比例风格生成，记录在 `evaluator.proportion_style`（自定义运行器为 `null`）。以下为策略 `2`
起保留的规则。2026-10-11 起部件 precision/recall/F1 改为读取最终 `params.parts`；逐例要求分析、结构与交付
部件一致，结构数量与交付数量一致；数量沿用整数兼容规则（1–20，拒绝布尔值和小数）。
仅 `type=onepiece` 的头身一体交付件按头部和身体展开比较，单凭名称不能冒充。
严格自动门禁另要求：部件集合精确匹配率 ≥0.8，各预期部件召回率 ≥0.8，
裙摆正负类召回率各 ≥0.8 且各至少五例，各场景组至少五例，交付部件宏 F1
严格高于固定“头部、身体、手臂、腿部”模板基线。新增指标见
`release_readiness.quality_metrics`。这些是工程验收下限，不是实测准确率声明；
同模板数据集与固定基线打平时不能证明视觉增益，仍会阻断。旧报告需重跑。

## 3. 运行与状态码

```bash
uv run crochet2pattern-eval \
  --dataset eval_data/release-01 --release \
  --out eval_outputs/release-01.json
```

- `0`：所选模式的自动检查通过；严格模式还要求样本、标签和场景覆盖通过。
- `1`：清单、路径、授权字段、图片或哈希无效。
- `2`：评测已完成，但质量指标或严格模式的证据条件未通过。

探索阶段可加 `--allow-fail` 保持状态码 `0`，但报告中的 `summary.passed` 仍为
`false`，不得把它作为发布通过凭据。`--release` 下 `--allow-fail` 不生效。
真实照片 pytest 门禁同样使用严格模式。

也可以接入 pytest 门禁：

```bash
CROCHET_EVAL_DIR=eval_data/release-01 \
CROCHET_EVAL_REPORT=eval_outputs/pytest-release-01.json \
uv run pytest -q tests/test_eval_real.py
```

## 4. 指标含义

- `review_hint_metrics`：对耳朵、裙子、尾巴分别报告确认页提示的 precision、recall、
  TP/FP/FN、已观测和不可用案例数；真值来自清单中的 `expected.parts`。提示未提供、
  不是布尔值或管线失败时计为不可用，不冒充“未提示”；分母为零时相应指标为 `null`。
  `cases[].review_hints` 保留逐例提示。此统计本身不修改运行器的交付部件或门禁；
  默认自动运行器会先把部分提示作为候选交付。结果须结合不可用数量与数据集覆盖解读。
- `macro_part_f1`：逐图部件集合 F1 的宏平均，同时惩罚漏检和多报。
- `case_pass_rate`：部件召回达到单图阈值、已标注裙摆/主色命中且图解自检通过的比例。
- `flare_accuracy`：仅在提供 `flare` 真值的案例上统计。
- `color_top3_accuracy`：仅在提供主色真值的案例上统计。
- `pattern_valid_rate`：生成图解通过针数代数和塑形门禁的比例，发布默认必须为 100%。
- `crochetable_rate`：头部、身体（含头身一体件的头部段）最宽一圈不少于 18 针的比例，
  阈值 `min_crochetable_rate` 默认且发布固定为 100%。每例 `crochetability` 列出阻断、
  提示和说明项。默认运行器不触发生成门禁，退化结果照常计算其他指标，不记为管线错误。
- `parade_export_rate`：除导出器声明不支持的构造外完整导出、并通过 CrochetPARADE DSL
  语法自检的比例，发布默认必须为 100%，进入单案例和总体 `passed` 判定。
- `parade_complete_rate`：严格完整导出率（声明的构造也计为不完整），仅供对照。
- `parade_syntax_rate`：仅通过本项目 DSL 语法自检的比例；截断后的有效前缀可能通过，
  因此不能替代完整导出率。每例 `parade_export` 记录完整性、已导出/请求圈次、
  已完整导出/请求实体部件数及警告；数量包含左右部件的每份副本。
  `exported_rounds` 是实际写进 DSL 的圈次（含未忠实表达的部件），`exported_parts` 只计
  忠实且完整导出的实体。2026-11-04 修正了计数错误：声明不支持的构造（如独立裙筒的
  环形起针）此前被算作完整导出实体，三个部件会误报 3/3；门槛与
  `unsupported_constructions` 口径未变。

### 部件级选色指标（V1）

以下是[部件级选色规格](part-color-selection.md) §9 的后续评测定义，不表示已经采集
部件级真值或真实用户操作数据；缺少所需数据时报告「未评估」。

- `part_color_match_rate`：每个已标注部件或实体的预测颜色与对应人工颜色真值匹配的
  比例；预测缺失或对应错误计不匹配。分母＝有可比部件级真值的部件或实体数；缺标签者
  排除并记录数量，全部缺失报告「未评估」。自动结果与人工修改后结果分开报告。现有
  全图 `dominant_colors` 和 Top-3 不能代替逐部件真值；需新增经授权的人工标注。
- `manual_recolor_rate`：可观察的真实会话中，用户至少修改一次配色的部件或实体比例。
  分母＝会话中可观察的部件或实体数；无真实会话或不能还原操作时报告「未评估」。
  `color_origin` 缺失不代表没有修改，保存的结果本身不足以还原完整操作；V1 不采集遥测。
- `color_correction_seconds`：从看到生成配色到应用最终选色之间的实际用时。分母＝完成
  选色的真实用户会话。**V1 不采集**；无真实数据时报告「未评估」。日后实现必须本地、
  明确告知并由用户主动选择开启，不得默认开启。
- `color_consistency_rate`：同一结果在页面、Markdown、PDF 与材料清单上逐圈颜色与逐色
  汇总一致的比例。分母＝参与比较的部件与颜色条目；缺少某一导出载体时该案例不计入并
  记录跳过原因。数据来源＝自动化一致性断言与浏览器回归证据。

2026-10-04 修正了截断导出被计为成功的问题；此前仅有语法通过的报告必须重跑，
不能作为完整导出率达到 100% 的凭据。这里的自检仍不是第三方官方解析器执行结果。

这些指标衡量照片到图解的软件行为，不能证明实际尺寸、用线量、工时或成品可钩性。
实体试钩需要独立记录毛线批次、小样密度、实际尺寸、耗材、工时和人工修改。


## 候选策略 v4 预览（未正式采用）

现有 schema 2、策略 v3 和报告版本 6 保持不变。候选 schema 3 使用报告版本 7；
策略 v4 预览叠加 v3 的全部阻断条件，不代替现行发布规范或历史收据。先用获得授权的私有材料
验证设计，再由维护者与独立审核者决定是否采用。

在原 schema 2 的权利、场景、文件和标签字段之外，schema 3 要求：

- 清单顶层 `development_work_ids`：明确列出所有用于探索、调参或选择算法的作品身份，
  使用稳定匿名 ID，不上传原图或个人信息。
- 每例 `work_id`：同一原作/设计的不同角度、裁剪、转码或重复制作使用同一身份。
  预览严格留出集只允许每个作品一张计分照片，且与开发身份清单不重叠。
- `expected.part_quantities`：由人工核对、与 `parts` 键完全一致的整数数量（1–20）。
  不能从模型生成值反填真值。看不清的隐蔽部件应先核对，不作无依据标注。
- schema 3 的 `dominant_colors` 表示同时存在的最多三个已确认主色，不是可接受答案的
  任选一项；使用相同规范色名，旧 schema 2 标签不能直接改版本冒充新真值。

新增候选下限（待独立审核）：至少 30 个不同留出作品；现有八个部件类别均至少 5 个
独立正例，尾巴、耳朵、帽子、裙子各至少 5 个独立负例。实际交付部件及数量完全匹配率
至少 0.8；主色集合平均召回率至少 0.8，精确率另报供诊断。保留原任意主色命中指标以便
比较。自定义运行器的 v4 预览报告不得作为默认管线验收证据。

使用 `crochet2pattern-eval --dataset <已核对的schema-3私有目录> --preview-v4` 严格评测候选策略。
报告包含 `policy_version=4`、`policy_status=candidate_preview_not_adopted`、
`v3_criteria_met` 和新增指标；仅 `preview_automated_passed=true` 时此预览命令返回 0，
不满足候选门槛时返回 2，不能用 `--allow-fail` 绕过。schema 3 的正式 `automated_passed`
及 `release_approved` 始终为 false，故 `--release` 和现有真实照片发布测试不能将预览通过
误作正式 G3 通过。作品身份与开发清单是声明，不是视觉去重证明，仍须人工检查近重复、
开发/验证隔离、权利证据与标签；本实现未自动检测近重复或评估部件级配色。
