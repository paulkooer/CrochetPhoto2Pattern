"""English catalog: Chinese source text → English display text.

Stitch terms are US crochet terms, as in ``STITCH_LEGEND_US``. ``{fields}`` must match
the source text (checked by tests/test_i18n.py). Missing entries fall back to Chinese.
"""
from __future__ import annotations

MESSAGES: dict[str, str] = {
    # Interface messages, in the order of the workflow: entry, sidebar, photo, manual, result, export
    "{product}：本地视觉与规则驱动的立体钩织图解生成器": (
        "{product}: a rule-based amigurumi pattern generator with local photo analysis"
    ),
    "照片分析（本地）": "Photo analysis (local)",
    "手动输入": "Manual input",
    "2D 像素网格": "2D pixel grid",
    (
        "🔗 已通过分享链接载入图解——刷新会丢失，请点结果页「备份完整结果」下载到本机保存；"
        "「存入历史」仅在部署方开启单用户历史时可用，且存在运行 Streamlit 的主机上（默认关闭）。"
    ): (
        '🔗 Pattern loaded from a share link. It is lost on refresh: click "Back up complete result" '
        'on the result page to save it to your device. "Save to history" works only if the host has '
        "enabled single-user history (off by default), and stores the pattern on the machine running "
        "Streamlit."
    ),
    "分享链接内容无效或已损坏，无法载入": "The share link is invalid or damaged and could not be loaded.",
    "搜索历史": "Search history",
    "历史记录未启用；可下载完整备份，在自己的会话中恢复。": (
        "History is not enabled. You can download a complete backup and restore it in your own session."
    ),
    "关键词（体型/部件…）": "Keyword (body type, part…)",
    "暂无匹配的历史——生成图解后点「存入历史」即可跨会话保留": (
        'No matching history. After generating a pattern, click "Save to history" to keep it across '
        "sessions."
    ),
    "载入": "Load",
    "删": "Del",
    "创作设置": "Design settings",
    "先选择密度与塑形偏好，再开始生成你的专属钩织图解。本地视觉与人工确认，无需 API Key。": (
        "Choose gauge and shaping first, then generate your crochet pattern. Local analysis with your "
        "own review; no API key needed."
    ),
    "编织密度（小样）": "Gauge (swatch)",
    "密度预设": "Gauge preset",
    "打开已有工作": "Open existing work",
    "历史读取失败: {error}": "Could not read history: {error}",
    (
        "钩 10×10cm "
        "小样数一下针数×行数再选/填——所有尺寸、网格比例、材料标签都由它推导（消除两层隐含几何互相矛盾的问题）"
    ): (
        "Crochet a 10×10 cm swatch, count its stitches and rows, then choose or enter them. All sizes, "
        "grid proportions and material labels are derived from this gauge."
    ),
    "10cm 针数": "Stitches per 10 cm",
    "10cm 行数": "Rows per 10 cm",
    "塑形选项（进阶）": "Shaping options (advanced)",
    "头部球体": "Head shape",
    "头身一体钩（免缝合）": "One-piece head and body (no sewing)",
    "裙子做法": "Skirt construction",
    "波浪裙摆（末圈每针放2针）": "Ruffled hem (2 sts in each st of the last round)",
    "我的图解（历史）": "My patterns (history)",
    "该记录已不存在": "This record no longer exists.",
    (
        "阶梯球=发布图解通用做法；理想球逐圈针数按 sin 极角分布（mspremiseconclusion 2010），"
        "布料量更接近真球；蛋形为玩偶头主流形状"
    ): (
        "Stepped sphere: the usual method in published patterns. Ideal sphere: stitches per round "
        "follow the sine of the polar angle (mspremiseconclusion 2010), closer to a true sphere. Egg: "
        "the common shape for doll heads."
    ),
    "头收针到颈围后不断线直接钩身体；身体顶端比头宽时无法一体钩，生成会提示改为分件": (
        "After decreasing the head to the neck, continue straight into the body without fastening off. "
        "Not possible when the top of the body is wider than the head; generation will then tell you "
        "to use separate parts."
    ),
    "该记录已损坏，无法载入（可点「删」清除）: {error}": (
        'This record is damaged and cannot be loaded (click "Del" to remove it): {error}'
    ),
    "经典阶梯球（图解通行）": "Classic stepped sphere (standard)",
    "理想球（sinθ，更圆）": "Ideal sphere (sinθ, rounder)",
    "蛋形（下半收窄）": "Egg (narrower lower half)",
    "独立裙筒（腰部环起）": "Separate tube (ring at waist)",
    "挑后半针（钩在身体上）": "Back-loop join (worked on body)",
    "打开备份图解": "Open pattern backup",
    "导入结果备份": "Import result backup",
    "支持完整图解备份和钩织工程；工程会同时恢复已完成圈次与个人备注。": (
        "Accepts complete pattern backups and crochet projects. Projects also restore completed rounds "
        "and personal notes."
    ),
    "导入方式": "Import method",
    "导入并打开图解": "Import and open pattern",
    "导入并替换当前结果": "Import and replace current result",
    "无需先生成图解或开启历史。导入后在「照片分析（本地）」页查看。": (
        'No need to generate a pattern or enable history first. After importing, view it in the "Photo '
        'analysis (local)" tab.'
    ),
    "选择完整备份 JSON": "Choose a complete backup JSON",
    "粘贴备份 JSON 内容": "Paste backup JSON",
    "粘贴限 2 MiB；较大备份请上传文件（最多 20 MiB）。": (
        "Pasting is limited to 2 MiB; upload a file for larger backups (up to 20 MiB)."
    ),
    "「照片分析（本地）」页": 'in the "Photo analysis (local)" tab',
    "本页": "on this page",
    "成功导入会替换{destination}当前图解，请先保存需要保留的完整备份。": (
        "A successful import replaces the current pattern {destination}. Save a complete backup first "
        "if you want to keep it."
    ),
    (
        "旧工程中有 {count} 个完成圈次无法区分属于哪份实体。可保留原文件，并选择只恢复其他进度；"
        "这些圈次需要按实物重新勾选。"
    ): (
        "Completed rounds in this older project that cannot be matched to a specific copy: {count}. "
        "You can keep the original file and restore only the other progress; tick those rounds again "
        "by checking your actual work."
    ),
    "仅恢复无歧义进度并打开": "Restore only unambiguous progress and open",
    "备份已打开，请在「照片分析（本地）」页查看。": (
        'Backup opened. View it in the "Photo analysis (local)" tab.'
    ),
    "选择「备份完整结果」下载的文件，最多 20 MiB。": (
        'Choose the file downloaded with "Back up complete result", up to 20 MiB.'
    ),
    (
        "从旧工程恢复时，{count} 个完成圈次无法区分属于哪份实体，已暂不标记；请按实物核对后重新勾选，"
        "再保存工程。"
    ): (
        "Completed rounds in the older project that could not be matched to a specific copy: {count}. "
        "They were left unticked. Check your actual work, tick them again, then save the project."
    ),
    "导入失败：{error}": "Import failed: {error}",
    "从照片开始创作": "Start from a photo",
    "<p class='sheet-note'>上传一张轮廓清晰的正面照片，我们会整理人物比例、结构与逐圈针法。</p>": (
        "<p class='sheet-note'>Upload a front-facing photo with a clear outline. We work out the "
        "proportions, structure and round-by-round stitches.</p>"
    ),
    "本地估算：轮廓与头部候选框推算比例，部件需人工确认；Mock：固定演示数据，配色来自照片。": (
        "Local estimate: proportions from the outline and a candidate head box; you confirm the parts. "
        "Mock: fixed demo data with colors from the photo."
    ),
    "上传照片（正面为主）": "Upload a photo (front view works best)",
    "目标成品高度 (cm)": "Target finished height (cm)",
    "📏 照片只用于估算相对比例，绝对尺寸由上面的目标高度决定。": (
        "📏 The photo is used only for relative proportions. Actual size comes from the target height "
        "above."
    ),
    (
        "🔒 上传的照片会传到运行此应用的主机；只有在自己电脑部署时才是本机处理。照片通过本地算法处理，"
        "不调用云端视觉模型。历史记录默认关闭，启用后保存于部署主机的磁盘。"
    ): (
        "🔒 Uploaded photos go to the machine running this app; processing is on your own computer "
        "only if you host the app there. Photos are processed by local algorithms, with no cloud "
        "vision model. History is off by default; when enabled, it is saved on the host's disk."
    ),
    "解析模式": "Analysis mode",
    "建议上传正面清晰照片（JPG/PNG，20MB 以内）": (
        "A clear front-facing photo is recommended (JPG/PNG, up to 20 MB)"
    ),
    (
        "单张照片无法测出真实厘米尺寸；系统按确认页选择的头身比例风格换算照片比例，"
        "再按这个目标高度生成图解。"
    ): (
        "A single photo cannot give real centimetres. Photo proportions are converted using the "
        "proportion style chosen at review, then the pattern is generated at this target height."
    ),
    "<div class='sheet-empty'>上传照片后，这里显示预览；生成的图解会出现在下方。</div>": (
        "<div class='sheet-empty'>Your photo preview appears here after upload; the generated pattern "
        "appears below.</div>"
    ),
    "裁剪左右范围（%）": "Crop left/right (%)",
    "裁剪上下范围（%）": "Crop top/bottom (%)",
    "保留完整主体；裁剪范围外的像素不会发送给视觉模型。": (
        "Keep the whole subject in frame. Pixels outside the crop are not sent to the vision model."
    ),
    "单次任务运行预算（秒，不含人工确认时间）": "Time budget per run (seconds, excluding your review time)",
    "预算在阶段边界检查；本地计算无法中途强制终止。": (
        "The budget is checked between stages; a local computation cannot be stopped midway."
    ),
    "① 识别照片，进入确认": "① Analyze photo and review",
    "将用于识别的裁剪照片": "Cropped photo to be analyzed",
    "识别中…": "Analyzing…",
    "最近一次失败的诊断": "Diagnostics for the last failure",
    "识别失败（{kind}），原有图解已保留。请检查配置后重试。": (
        "Analysis failed ({kind}). Your existing pattern was kept. Check the settings and try again."
    ),
    "② 检查识别结果，再生成图解": "② Review the analysis, then generate the pattern",
    "检查和调整在本地完成。修改裁剪范围或解析模式后需要重新识别。": (
        "Review and adjustments run locally. Changing the crop or analysis mode requires a new analysis."
    ),
    "确认照片主体": "Confirm the photo subject",
    "手动框选头部范围": "Set the head box manually",
    "手动限定身体轮廓范围": "Limit the body outline manually",
    "当前为 Mock 演示：比例与部件是模板值，请自行确认。": (
        "This is a mock demo: proportions and parts are template values. Please check them yourself."
    ),
    (
        "本地模式不能识别动物种类或完整部件。下方是初始模板，请补选耳朵、尾巴、帽子，"
        "并移除照片中没有的部件。"
    ): (
        "Local mode cannot identify the kind of animal or all of its parts. The list below is a "
        "starting template: add ears, tail or hat as needed, and remove parts that are not in the "
        "photo."
    ),
    "已忽略头部候选框：{reason}。可手动框选头部。": (
        "The candidate head box was ignored: {reason}. You can set the head box manually."
    ),
    "请返回裁剪区，只保留一个目标后重新识别。": (
        "Go back to the crop, keep a single subject, and analyze again."
    ),
    "头部左右边界（%）": "Head left/right edges (%)",
    "头部上下边界（%）": "Head top/bottom edges (%)",
    "蓝框内测量身体轮廓，尽量排除手臂、腿和背景。框选不会补回分割遗漏的像素。": (
        "The body outline is measured inside the blue box; try to exclude arms, legs and background. "
        "The box does not restore pixels missed by segmentation."
    ),
    "身体左右边界（%）": "Body left/right edges (%)",
    "身体上下边界（%）": "Body top/bottom edges (%)",
    (
        "蓝框仅限定轮廓测量；成品尺寸仍由目标高度和部件比例决定。身体色带使用框的上下范围，"
        "左右范围不用于重新采样颜色。"
    ): (
        "The blue box only limits the outline measurement; finished size still comes from the target "
        "height and part proportions. Body color bands use the box's top and bottom; its left and "
        "right edges are not used to resample colors."
    ),
    "头身比例风格": "Proportion style",
    "照片约 1:{photo:.1f} → 玩偶约 1:{doll:.1f}（身高 : 头径）": (
        "Photo about 1:{photo:.1f} → doll about 1:{doll:.1f} (head : height)"
    ),
    "头部两侧上部的轮廓有对称凸起，可能是耳朵。这只是轮廓提示，默认不加入部件。": (
        "The outline has matching bumps on both sides of the upper head, possibly ears. This is only "
        "an outline hint and is not added by default."
    ),
    "检测到头部两侧轮廓凸起，添加耳朵？": "Bumps detected on both sides of the head. Add ears?",
    "轮廓下方较宽，可能由腿、底座、背景或裙摆造成。默认不加入裙子。": (
        "The lower outline is wide, which may come from legs, a base, the background or a skirt. A "
        "skirt is not added by default."
    ),
    "检测到下摆展开，添加裙子？": "Flared lower edge detected. Add a skirt?",
    "主体下方一侧有较窄的轮廓突出，可能是尾巴。单张正面图分不清前后，默认不加入。": (
        "A narrow shape sticks out on one lower side, possibly a tail. A single front view cannot tell "
        "front from back, so it is not added by default."
    ),
    "检测到一侧下部突出，添加尾巴？": "Shape detected on one lower side. Add a tail?",
    "确认需要的部件": "Confirm the parts you need",
    "暂不能生成：{error}": "Cannot generate yet: {error}",
    "把目标成品高度提高到 {size:g} cm": "raise the target finished height to {size:g} cm",
    "没有可用的头部检测结果；当前比例来自默认模板，请调整头部框或比例。": (
        "No head was detected. The current proportions come from the default template; adjust the head "
        "box or the ratio."
    ),
    "当前照片流程不支持该结构。翅膀、象鼻、触角、打结长管等不能用人形部件直接替代。": (
        "The photo workflow does not support this structure. Wings, trunks, antennae, knotted tubes "
        "and similar shapes cannot be replaced by doll parts."
    ),
    "绿色：估算主体边界；橙色：头部范围；蓝色：人工身体范围（未经实物校准）": (
        "Green: estimated subject outline; orange: head; blue: your body box (not calibrated against "
        "physical pieces)"
    ),
    "未取得可靠主体边界；头部框比例按裁剪图高度估算。": (
        "No reliable subject outline was found; the head-box ratio uses the cropped image height."
    ),
    "头部框推算头径／主体高度：{ratio:.3f}": "Head diameter / subject height from the head box: {ratio:.3f}",
    "头径／主体高度": "Head diameter / subject height",
    (
        "照片保留被摄者的写实比例；常见玩偶约 1:2–1:3。Q 版把照片比例压缩到 1:2–1:3，适中压缩到 "
        "1:2–1:4.5，写实直接使用照片比例。"
    ): (
        "A photo keeps the subject's realistic proportions, while dolls are usually about 1:2–1:3. "
        "Q-style compresses the photo ratio to 1:2–1:3, balanced to 1:2–1:4.5, and realistic uses the "
        "photo ratio unchanged."
    ),
    "已限定身体轮廓，请选择身体部件，或关闭身体框。": (
        "A body box is set. Select the body part, or turn off the body box."
    ),
    "确认并生成图解": "Confirm and generate pattern",
    "检查或生成失败：{error}": "Review or generation failed: {error}",
    "把头身比例风格改为「{style}」": 'change the proportion style to "{style}"',
    "扩大头部框，使头径／主体高度达到 {ratio:.2f}": (
        "enlarge the head box until head diameter / subject height reaches {ratio:.2f}"
    ),
    "把头径／主体高度提高到 {ratio:.2f}": "raise head diameter / subject height to {ratio:.2f}",
    "头部范围来自主体轮廓顶部，不是人脸检测；请核对比例，必要时手动框选。": (
        "The head area comes from the top of the subject outline, not face detection. Check the "
        "proportions and set the head box manually if needed."
    ),
    "。请移除误识别项并选择对应的受支持部件；真实特殊结构需另行设计。": (
        ". Remove misidentified items and choose the matching supported parts; genuinely special "
        "structures need a separate design."
    ),
    "按确认后的比例与部件生成图解…": "Generating the pattern from the confirmed proportions and parts…",
    "暂不支持自动生成：": "Automatic generation is not supported for: ",
    "本次生成失败的诊断": "Diagnostics for this failed generation",
    "、": ", ",
    "在侧栏把密度预设改为「{preset}」（更细的线）": (
        'change the sidebar gauge preset to "{preset}" (finer yarn)'
    ),
    "生成前预览 · 各部件最宽一圈：": "Preview before generating · widest round of each part: ",
    "。": ".",
    "在可调范围内找不到能通过的设置；请改用更细的线，或在「手动输入」页直接指定尺寸。": (
        "No passing setting was found within the adjustable range. Use a finer yarn, or enter the size "
        'directly in the "Manual input" tab.'
    ),
    "⛔ 暂不能生成：": "⛔ Cannot generate yet: ",
    "{name} {count} 针": "{name} {count} sts",
    "调整任意一项即可：": "Any one of these changes is enough: ",
    "；": "; ",
    "如需达到常见尺寸，可调整任意一项：": "To reach a common size, make any one of these changes: ",
    "手动设计玩偶": "Design a doll manually",
    "<p class='sheet-note'>无需上传照片，填写人物比例、姿态与部件，就能直接生成专属钩织图解。</p>": (
        "<p class='sheet-note'>No photo needed: enter proportions, pose and parts to generate your "
        "crochet pattern directly.</p>"
    ),
    "生成钩织图解": "Generate crochet pattern",
    "体型（仅记录）": "Body type (label only)",
    "头部直径 (cm)": "Head diameter (cm)",
    "整体高度 (cm)": "Total height (cm)",
    "难度": "Difficulty",
    "姿态": "Pose",
    "包含部件": "Parts to include",
    "主要特征（逗号分隔）": "Main features (comma-separated)",
    "把头部直径提高到 {size:g} cm": "raise the head diameter to {size:g} cm",
    "仅作为描述保存，不改变尺寸或针数；请用头径和整体高度调整比例。": (
        "Saved as a description only; it does not change size or stitch counts. Use head diameter and "
        "total height to adjust proportions."
    ),
    "请至少选择一个部件。": "Select at least one part.",
    "图解已生成": "Pattern generated",
    "生成图解中…": "Generating pattern…",
    "生成失败: {error}": "Generation failed: {error}",
    (
        "<p class='sheet-note'>下面是这份图解：先核对比例与结构，再按部件逐圈勾选进度；需要时局部修正，"
        "并下载备份。</p>"
    ): (
        "<p class='sheet-note'>This is your pattern. Check the proportions and structure first, then "
        "tick off each part round by round; make local edits if needed, and download a backup.</p>"
    ),
    "逐份配色待修正：{error}。修正前请保留原备份。": (
        "Per-copy colors need correcting: {error}. Keep the original backup until this is fixed."
    ),
    "启发式估算（未经校准）": "heuristic estimate (uncalibrated)",
    "人物与比例": "Figure and proportions",
    "体型": "Body type",
    "目标头部直径": "Target head diameter",
    "目标整体高度": "Target total height",
    "（已限制到可生成范围）": " (limited to the range that can be generated)",
    "按「{style}」风格换算为玩偶约 1:{ratio:.1f}；": (
        'converted with the "{style}" style to a doll ratio of about 1:{ratio:.1f}; '
    ),
    (
        "📏 照片头径/身高比例约 {ratio}{clamp_note}；{styled}照片不提供绝对厘米尺度，"
        "以上尺寸来自生成时选择的目标高度。"
    ): (
        "📏 Head diameter / height in the photo is about {ratio}{clamp_note}; {styled}the photo gives "
        "no absolute scale in centimetres. The sizes above come from the target height chosen at "
        "generation."
    ),
    "旧版本地照片结果的体型标签可能按头身比例估算，不能据此判断胖瘦，也不影响图解。": (
        "Body type labels in older local photo results may be estimated from head-to-body proportions. "
        "They do not indicate build and do not affect the pattern."
    ),
    "复核记录无法识别，请重新核对主体、头部与部件。": (
        "The review record could not be recognized. Check the subject, head and parts again."
    ),
    "来源与限制": "Sources and limitations",
    "**推荐毛线颜色**（按主色占比排序）:": "**Suggested yarn colors** (ordered by share of the subject):",
    "颜色仅供参考，请根据实际毛线颜色调整": "Colors are for reference only; adjust them to your actual yarn.",
    "此标签仅供记录，不影响尺寸或针数；本地照片分析不判断胖瘦。": (
        "This label is for the record only and does not affect size or stitch counts. Local photo "
        "analysis does not judge build."
    ),
    (
        "难度档按 CYC（Craft Yarn Council）Project Levels 官方定义对齐：Basic=基础针法+基础加减针；"
        "Easy=简单配色/塑形；Intermediate=复杂塑形"
    ): (
        "Levels follow the Craft Yarn Council (CYC) Project Levels: Basic = basic stitches with basic "
        "increases and decreases; Easy = simple color work or shaping; Intermediate = complex shaping."
    ),
    "照片中的局部色块需要复核：当前图解只有整圈配色，眼斑等局部颜色尚未转换成圈内换色或附着装饰。": (
        "Local color patches in the photo need review: this pattern only colors whole rounds. Details "
        "such as eye patches have not been converted to color changes within a round or to attached "
        "decorations."
    ),
    " 使用已有结构与图解，请人工核对形状；不支持从该名称自动推断": (
        " use the existing structure and pattern. Check the shape yourself; it cannot be inferred from "
        "the name."
    ),
    "✓ 主体选区已经过人工补选／擦除；轮廓与配色来自修正后的掩码，部件仍需确认。": (
        "✓ The subject selection was corrected by hand. Outline and colors come from the corrected "
        "mask; parts still need confirmation."
    ),
    "📐 单图轮廓观测 · {confidence}；深度按旋转体假设补充，可在尺寸与结构区继续修正。": (
        "📐 Single-image outline · {confidence}; depth is filled in by assuming a body of revolution. "
        "You can correct it under size and structure."
    ),
    "主要特征: ": "Main features: ",
    "识别部件: ": "Detected parts: ",
    (
        "色块按裁剪照片定位，不代表针目位置或制作方法。阴影、背景残留也可能形成色块。"
        "修改图解不会改写这份照片观测。"
    ): (
        "Patches are located on the cropped photo and do not represent stitch positions or techniques. "
        "Shadows and leftover background can also form patches. Editing the pattern does not change "
        "this photo record."
    ),
    "📊 旧版图解记录的 Vision 用量（{provider}）：输入 {input_tokens} tok · 输出 {output_tokens} tok": (
        "📊 Vision usage recorded in the older pattern ({provider}): input {input_tokens} tok · output "
        "{output_tokens} tok"
    ),
    "部分请求未返回用量；以上合计不代表完整账单，失败与重试也可能计费。": (
        "Some requests did not report usage. The totals above are not a complete bill; failures and "
        "retries may also be charged."
    ),
    "运行耗时与回退原因（耗时只计运行阶段，不含人工确认停留时间；预算在阶段边界检查）：": (
        "Run times and fallback reasons (stage run time only, excluding your review time; the budget "
        "is checked between stages):"
    ),
    "✓ 比例与部件已经过人工确认；原始解析来源保留如下。": (
        "✓ Proportions and parts were confirmed by a person. The original analysis source is kept below."
    ),
    "🎬 Mock 演示数据（体型与部件为固定演示值，配色与分段参考照片，仅供体验流程）": (
        "🎬 Mock demo data (body type and parts are fixed demo values; colors and segments follow the "
        "photo; for trying out the workflow only)"
    ),
    "⚠️ 未识别的部件 ": "⚠️ Unrecognized parts ",
    "另有 {count} 个微小或超出展示上限的色块；其颜色计数保留在备份中。": (
        "Small patches, or patches beyond the display limit, not shown: {count}. Their color counts "
        "are kept in the backup."
    ),
    "部件为 CLI 显式选择；主体类型、头部与比例仍待人工确认。": (
        "Parts were chosen explicitly in the CLI; subject type, head and proportions still need review."
    ),
    "解析来源：{source}": "Analysis source: {source}",
    "，身高/头径 ≈ {body_ratio}": ", height / head diameter ≈ {body_ratio}",
    "头部框记录无效或与分段不一致，无法确认人工框选来源。": (
        "The head-box record is invalid or does not match the segments, so a manual box cannot be "
        "confirmed."
    ),
    "；身体框仅限定轮廓范围，不代表实物尺寸校准。": (
        "; the body box only limits the outline and is not a calibration of physical size."
    ),
    " 来自姿态关键点实测；未框选或实测的部件按常规比例先验": (
        " measured from pose landmarks; parts without a box or measurement use typical proportions"
    ),
    "📐 未人工框选的部件分段按常规比例先验（未检出姿态关键点）": (
        "📐 Segments without a manual box use typical proportions (no pose landmarks detected)"
    ),
    "颜色": "Color",
    "占主体比例": "Share of subject",
    "左边界": "Left edge",
    "上边界": "Top edge",
    "右边界": "Right edge",
    "下边界": "Bottom edge",
    "📐 人工框选分段：": "📐 Manually boxed segments: ",
    "📐 部件分段：": "📐 Part segments: ",
    "🤖 Anthropic Vision（AI 语义解析）": "🤖 Anthropic Vision (AI semantic analysis)",
    "🤖 OpenAI Vision（AI 语义解析）": "🤖 OpenAI Vision (AI semantic analysis)",
    "🧮 本地视觉估算（人脸检测）": "🧮 Local estimate (face detection)",
    "🧮 本地视觉估算（轮廓头部候选）": "🧮 Local estimate (head candidate from outline)",
    "🧮 本地默认估算": "🧮 Local default estimate",
    "部件结构设计（基础形状）": "Part structure (basic shapes)",
    (
        "当前基础色是图解正在使用的颜色。原始结构色是照片或模板最初记录的颜色，手工改色不会改写它。"
        "连接来自结构模板推断，并非单张照片的三维测量；坐标、位置和旋转细节见「查看结构 JSON」。"
    ): (
        "Current base color is what the pattern uses now. Original structure color is what the photo "
        "or template first recorded; recoloring by hand does not change it. Connections are inferred "
        'from the structure template, not measured in 3D from a photo. See "View structure JSON" for '
        "coordinates, positions and rotations."
    ),
    "直径 {diameter_cm}cm": "diameter {diameter_cm} cm",
    "高 {height_cm}cm": "height {height_cm} cm",
    "长 {length_cm}cm": "length {length_cm} cm",
    "轮廓可视化不可用：{error}": "Outline view unavailable: {error}",
    "轮廓对应验证（生成侧影 vs 照片剖面）": "Outline check (generated silhouette vs photo profile)",
    "3D 结构预览（示意）": "3D structure preview (schematic)",
    "查看结构 JSON": "View structure JSON",
    "{instance} → {target}.{anchor}（{method}）": "{instance} → {target}.{anchor} ({method})",
    "独立部件 / 未记录": "Separate part / not recorded",
    "{name}：逐圈针数反渲染的侧影（蓝）与照片剖面（橙虚线）": (
        "{name}: silhouette rebuilt from stitch counts (blue) and photo profile (orange dashes)"
    ),
    "当前结构无可预览的实体部件。": "The current structure has no parts to preview.",
    (
        "结构 v2 坐标：x 左−右+，y 底部0→顶部1，z 后−前+；位置、旋转和连接来自模板推断，"
        "并非单张照片的三维测量。"
    ): (
        "Structure v2 coordinates: x left − / right +, y bottom 0 → top 1, z back − / front +. "
        "Positions, rotations and connections are inferred from a template, not measured in 3D from a "
        "photo."
    ),
    "待选色使用示意颜色，请根据实际毛线选色。": (
        "Colors not chosen yet are shown in placeholder shades. Choose colors to match your actual yarn."
    ),
    "3D 预览按各份实体的颜色示意；未单独选色的份沿用部件主色。不显示逐圈条纹，请以逐圈图解为准。": (
        "The 3D preview shows each copy in its own color; copies without one use the part's main "
        "color. Round stripes are not shown; follow the round-by-round pattern."
    ),
    "，": ", ",
    "3D 预览按部件主色示意：不显示逐圈条纹；请以逐圈图解与材料清单为准。": (
        "The 3D preview uses each part's main color and does not show round stripes; follow the "
        "round-by-round pattern and the materials list."
    ),
    "这些颜色没有显示色，3D 使用中性灰，没有沿用部件原来的颜色：": (
        "These colors have no screen swatch. The 3D view shows them in neutral gray instead of the "
        "part's previous color: "
    ),
    "{name}{quantity}（{rounds}）": "{name}{quantity} ({rounds})",
    "圈次较多，按部件分页显示；切换页面会保留进度。全部完成/重置仅作用于所选部件。": (
        "There are many rounds, so progress is shown in pages by part. Switching pages keeps your "
        'progress. "Mark all done" and "Reset progress" affect only the selected part.'
    ),
    "进度部件": "Part",
    "▶ 前往下一未完成圈": "▶ Go to next incomplete round",
    "进度页": "Page",
    " × {quantity} 个": " × {quantity}",
    "{per_piece} 圈/个，共 {total} 圈次": "{per_piece} rounds each, {total} in total",
    "{per_piece} 圈": "Rounds: {per_piece}",
    "钩织参数": "Crochet instructions",
    "默认密度": "default gauge",
    "当前密度": "current gauge",
    "**所需材料**:": "**Materials**:",
    "克重/米数为估算值（请以实际线标为准）；品牌色号仅收录已核实条目": (
        "Grams and metres are estimates (follow your yarn label); brand color numbers include verified "
        "entries only."
    ),
    "{name}：已完成 {done}/{total} 圈次": "{name}: {done}/{total} rounds done",
    "重置进度": "Reset progress",
    "全部完成": "Mark all done",
    "下一未完成圈：第 {copy} 个 {name} · 第 {row} 圈": (
        "Next incomplete round: {name}, copy {copy} · round {row}"
    ),
    "此部件的所有实体圈次均已完成。": "All rounds of every copy of this part are done.",
    "第 {copy} 个 · 第 {row} 圈 · {stitches} 针　{color}　{notes}": (
        "Copy {copy} · Round {row} · {stitches} sts　{color}　{notes}"
    ),
    "**形状**: {shape} | **颜色**: {color}": "**Shape**: {shape} | **Color**: {color}",
    "**逐圈进度**：勾选已完成的圈": "**Round progress**: tick the rounds you have finished",
    "针法速查（五体系对照 · 含突尼斯针族）": (
        "Stitch reference (five terminology systems, including Tunisian stitches)"
    ),
    (
        "工时为未校准的基础估算，仅计针数与每圈固定开销；不含缝合、填充、换色、刺绣、返工和休息，"
        "完整项目通常会更久。"
    ): (
        "Time is an uncalibrated basic estimate that counts only stitches and a fixed overhead per "
        "round. It excludes sewing, stuffing, color changes, embroidery, rework and breaks, so a full "
        "project usually takes longer."
    ),
    (
        "塑形口径：{basis}的连续几何变化率约 {delta:.2f} 针/圈，按六等分针法向上量化为 ±{max_change} "
        "针；较平缓轮廓仍可使用 6 针步长。"
    ): (
        "Shaping: at the {basis}, the continuous geometric rate is about {delta:.2f} sts/round, "
        "rounded up to ±{max_change} sts for six equal sections. Gentler outlines may still use steps "
        "of 6 sts."
    ),
    "实体部件": "Physical pieces",
    "{count} 个": "{count}",
    "总针数": "Total stitches",
    "{count:,} 针": "{count:,} sts",
    "{hours:.1f} 小时": "{hours:.1f} h",
    "{minutes} 分钟": "{minutes} min",
    "基础操作估时": "Basic time estimate",
    "✅ 针数代数与相邻圈跳变检查通过（已检查 {count} 圈）": (
        "✅ Stitch arithmetic and round-to-round changes passed (rounds checked: {count})"
    ),
    (
        "自检覆盖针数代数及可识别操作式的消耗、产出与加减针；自定义工艺说明仍需人工复核。"
        "已声明的预留半针连接也会核对圈号、针数及挑针范围；其他连接和实际成形仍需试钩确认。"
    ): (
        "The check covers stitch arithmetic and the stitches consumed, produced, increased and "
        "decreased by recognized formulas; custom technique notes still need your review. Declared "
        "reserved-loop joins are also checked for round number, stitch count and pickup range. Other "
        "joins and the actual shape still need a test crochet."
    ),
    "此圈序需制作 {quantity} 份相同部件；总针数、材料和工时已按 {quantity} 份计算。": (
        "Make {quantity} identical pieces from these rounds. Total stitches, materials and time "
        "already count all {quantity}."
    ),
    "钩织进度 {pct}%  ({done}/{total} 圈次)": "Progress {pct}%  ({done}/{total} rounds)",
    "**第 {row} 圈**　{stitches} 针{change}{color}{notes}": (
        "**Round {row}**　{stitches} sts{change}{color}{notes}"
    ),
    "低置信度经验模型：只按针数和实体圈次计算。": (
        "Low-confidence empirical model: counts only stitches and physical rounds."
    ),
    "⚠️ 图解自检发现问题（可在局部修正中修复）：\n": (
        "⚠️ The pattern check found problems (fix them under Local edits):\n"
    ),
    "。可在「局部修正 → 快速调整尺寸」增大尺寸后重新生成。": (
        '. You can increase the size under "Local edits → 快速调整尺寸 (quick resize)" and regenerate.'
    ),
    "顶视图（环形圈数图）": "Top view (round chart)",
    "**第 {copy} 个 {name}**": "**{name}, copy {copy}**",
    "（{inc_str}{dec_str}）": " ({inc_str}{dec_str})",
    "⚠️ 可钩性提示：": "⚠️ Crochetability: ",
    "**逐圈符号条**（×=短针，V=加针，A=减针，W=一放三，M=三并一；F/B=前/后半针）": (
        "**Round-by-round symbol strip** (× = sc, V = increase, A = decrease, W = 3 sc in one st, M = "
        "sc3tog; F/B = front/back loop)"
    ),
    "可识别操作式按原顺序显示；只有总针数时为均匀分布示意，文字错位提示需另行核对。": (
        "Recognized formulas keep their original order. Rounds with only a total are drawn evenly "
        "spaced; check any written placement offsets separately."
    ),
    "顶视图不可用: {error}": "Top view unavailable: {error}",
    "装配说明": "Assembly",
    "局部修正": "Local edits",
    "**下载与保存**": "**Download and save**",
    (
        "直接编辑生成结果或部件结构的 JSON；建议先预览影响再应用。"
        "尺寸、部件、逐圈与材料的常用修正请使用上方面板。"
    ): (
        "Edit the JSON of the generated result or part structure directly. Preview the impact before "
        "applying. For common changes to size, parts, rounds and materials, use the panels above."
    ),
    "编辑 JSON 输出": "Edit JSON output",
    (
        "部件结构 JSON：可修改部件尺寸、形状、数量、位置和连接节点。结构 v2 会严格检查 "
        "part_id、实例数量、镜像引用与 attachment 目标；修改数量时也要同步 instances。"
        "位置/旋转用于结构表达，连接节点影响装配说明；针数主要由形状和尺寸决定。"
    ): (
        "Part structure JSON: edit part size, shape, quantity, position and connection nodes. "
        "Structure v2 strictly checks part_id, instance count, mirror references and attachment "
        "targets; when changing a quantity, update instances too. Position and rotation describe the "
        "structure, and connection nodes affect the assembly text; stitch counts depend mainly on "
        "shape and size."
    ),
    "编辑结构 JSON": "Edit structure JSON",
    "高级编辑（JSON）": "Advanced editing (JSON)",
    "「高级编辑」中有尚未应用的 JSON 草稿；以下下载、分享和存入历史使用当前已应用的图解。": (
        'There is an unapplied JSON draft under "Advanced editing". The downloads, sharing and history '
        "below use the pattern as currently applied."
    ),
    "备份完整结果": "Back up complete result",
    "下载 JSON": "Download JSON",
    "下载 Markdown 图解": "Download Markdown pattern",
    "生成 PDF 图解": "Generate PDF pattern",
    "历史命名（可选）": "History title (optional)",
    "生成分享链接": "Create share link",
    "存入历史": "Save to history",
    "导出 CrochetPARADE（3D 验证）": "Export CrochetPARADE (3D check)",
    (
        "把图解翻译为 [CrochetPARADE](https://crochetparade.org) 的文本语法："
        "粘贴到其网页应用（本地计算、照片不外发）可得可旋转 3D "
        '模型、"过松/过紧针目"物理分析与逐针动画——本应用代数自检之外的独立检查工具。'
        "语法映射基于其官方手册的已核对子集。"
    ): (
        "Translates the pattern into the text syntax of [CrochetPARADE](https://crochetparade.org). "
        "Paste it into their web app (computed locally; photos are not sent) for a rotatable 3D model, "
        "a physical analysis of stitches that are too loose or too tight, and stitch-by-stitch "
        "animation: an independent check beyond this app's own arithmetic. The mapping covers a "
        "verified subset of the official manual."
    ),
    "本应用只检查导出完整性与文本语法，尚未运行外部仿真；仿真结果也不能替代实体试钩。": (
        "This app checks only export completeness and text syntax and has not run the external "
        "simulation. Simulation results do not replace a physical test crochet either."
    ),
    (
        "可识别操作式保留针法顺序及明确的 FLO/BLO；挑针范围不清时停止该部件导出。"
        "仅文字描述的错位和收口动作需对照原图解核对。"
    ): (
        "Recognized formulas keep their stitch order and explicit FLO/BLO. If the loops to work are "
        "unclear, that part is not exported. Check placement offsets and finishing steps that exist "
        "only as text against the original pattern."
    ),
    "最近一次导出耗时": "Last export timing",
    "预览 Markdown 图解": "Preview Markdown pattern",
    "JSON 草稿尚未应用。请点击「重新生成」应用修改；下载、分享和存入历史使用当前已应用的图解。": (
        'The JSON draft has not been applied. Click "Regenerate" to apply it; downloads, sharing and '
        "history use the pattern as currently applied."
    ),
    "预览 JSON 修改影响": "Preview impact of JSON edits",
    "重新生成": "Regenerate",
    "预览结构 JSON 修改影响": "Preview impact of structure edits",
    "校验结构并重新生成": "Validate structure and regenerate",
    "启用后才加载两段 JSON 编辑器；未启用时不会在每次刷新时序列化整份图解。": (
        "The two JSON editors load only after you enable them; until then the full pattern is not "
        "serialized on every refresh."
    ),
    "启用 JSON 编辑器": "Enable JSON editors",
    "含解析、结构与参数，可稍后导入恢复图解；不含照片缩略图和人工修正掩码": (
        "Contains the analysis, structure and parameters, and can be imported later to restore the "
        "pattern. Excludes the photo thumbnail and hand-corrected mask."
    ),
    (
        "备份、分享、工程文件及新建试钩包不保存画笔修正掩码；生成的图解与轮廓摘要仍会保存，"
        "但恢复后无法识别画笔修正来源。要重新修正选区须重新上传照片。"
    ): (
        "Backups, share links, project files and new trial bundles do not store the brush-corrected "
        "mask. The generated pattern and outline summary are kept, but after restoring, the brush "
        "correction can no longer be identified. Upload the photo again to correct the selection."
    ),
    "下载 PDF": "Download PDF",
    "给这份图解起个名字": "Name this pattern",
    "图解包含无法分享的数据，请先检查并修正。": (
        "The pattern contains data that cannot be shared. Check and correct it first."
    ),
    "保存到部署主机的图解历史，可在侧栏随时载回": (
        "Save to the pattern history on the host; load it again from the sidebar at any time."
    ),
    "下载 CrochetPARADE DSL": "Download CrochetPARADE DSL",
    "Markdown 生成失败：{error}": "Markdown export failed: {error}",
    "图解超过分享链接大小上限，请使用「备份完整结果」文件分享。": (
        'The pattern is too large for a share link. Share the "Back up complete result" file instead.'
    ),
    "✅ 已存入历史（左侧栏「我的图解」可载回）": (
        '✅ Saved to history (load it from "My patterns" in the sidebar)'
    ),
    "请先修复图解自检错误": "Fix the pattern check errors first",
    (
        "{inferred_rounds} 个实体圈次仅按数值均匀安排针位；其余可识别操作式保留针法顺序，"
        "特殊工艺及文字错位提示仍需核对。"
    ): (
        "Physical rounds placed evenly from their totals only: {inferred_rounds}. Other recognized "
        "formulas keep their stitch order; special techniques and written offsets still need checking."
    ),
    (
        "仅导出部分图解；不可视为完整验证：{exported_rounds}/{requested_rounds} 圈次，"
        "{exported_parts}/{requested_parts} 个完整实体部件。"
    ): (
        "Only part of the pattern was exported; do not treat this as a complete check: "
        "{exported_rounds}/{requested_rounds} rounds, {exported_parts}/{requested_parts} complete "
        "physical pieces."
    ),
    "CrochetPARADE 导出不可用: {error}": "CrochetPARADE export unavailable: {error}",
    "✅ 已更新图解并按实体 ID 对齐逐份颜色，请核对各份配色。": (
        "✅ Pattern updated, with per-copy colors matched by piece ID. Please check the color of each copy."
    ),
    "✅ 已根据修正更新图解，向上查看结果！": (
        "✅ Pattern updated with your corrections. Scroll up to see the result."
    ),
    "解析/应用失败: {error}": "Could not parse or apply: {error}",
    "✅ 已按修正后的部件结构重新生成图解与装配说明！": (
        "✅ Pattern and assembly regenerated from the corrected part structure."
    ),
    "结构校验或重生成失败: {error}": "Structure validation or regeneration failed: {error}",
    "PDF 导出需安装 reportlab：pip install crochet-photo2pattern[pdf]": (
        "PDF export requires reportlab: pip install crochet-photo2pattern[pdf]"
    ),
    "PDF 生成失败: {error}": "PDF generation failed: {error}",
    "分享链接生成失败：{error}": "Could not create the share link: {error}",
    (
        "🔗 点「生成分享链接」得到可分享的 URL 参数；链接包含图解和分析摘要，不含照片缩略图与画笔掩码。"
        "图解过大时请使用「备份完整结果」文件。"
    ): (
        '🔗 Click "Create share link" for a shareable URL parameter. The link contains the pattern and '
        "an analysis summary, without the photo thumbnail or brush mask. If the pattern is too large, "
        'use the "Back up complete result" file.'
    ),
    "🔗 分享链接（{length}/6000 字符，复制下面整行拼到本应用域名后打开即载入；修改图解后请重新生成）：": (
        "🔗 Share link ({length}/6000 characters; copy the whole line below and append it to this "
        "app's address to open it; create a new link after editing the pattern):"
    ),
    "存入历史失败: {error}": "Could not save to history: {error}",
    "导出自检提示：\n": "Export check notes:\n",
    "展开分享链接": "Show share link",
    "把一张照片整理成比例、部件结构和逐圈针数，得到一份能边钩边勾选的玩偶图解。": (
        "Turn a photo into proportions, part structure and round-by-round stitch counts: a doll "
        "pattern you can tick off as you crochet."
    ),
    "生成结果是设计草稿：尺寸、用线与可钩性以小样和试钩为准。": (
        "The result is a design draft: rely on your swatch and a test crochet for size, yarn use and "
        "crochetability."
    ),
    "{label}只有 {peak} 针，是约两圈的小凸起": "{label}: only {peak} sts, a small bump of about two rounds",
    "{label}最宽一圈只有 {peak} 针，少于真实图解常见的 {usual} 针，成品会很小，建议先钩小样核对": (
        "{label}: the widest round has only {peak} sts, fewer than the {usual} usual in real patterns. "
        "The piece will be very small; crochet a swatch first"
    ),
    "{label}是 {peak} 针细管，起针后基本不加针直钩，适合细长部件": (
        "{label}: a thin tube of {peak} sts, worked straight with almost no increases; suited to "
        "slender parts"
    ),
    "{label}最宽一圈只有 {peak} 针，低于 {minimum} 针下限，{reason}": (
        "{label}: the widest round has only {peak} sts, below the minimum of {minimum}; {reason}"
    ),
    "已记录 {completed} 个完成圈次及个人备注；图解版本 {revision}。": (
        "Recorded {completed} completed rounds and your personal notes; pattern revision {revision}."
    ),
    "这是点击保存时的快照。继续钩织或修改后，请再次点击「保存工程」。": (
        'This is a snapshot from when you clicked save. After more crocheting or edits, click "Save '
        'project" again.'
    ),
    "下载工程 JSON": "Download project JSON",
    "我的钩织工程": "My crochet project",
    "个人备注（随工程保存）": "Personal notes (saved with the project)",
    (
        "工程文件保留每份部件的进度、备注和图解版本；关闭页面前请保存到自己的设备。重新打开时，"
        "在侧栏「打开已有工作」下的「打开备份图解」上传工程文件。撤销历史仅保留在当前会话。"
    ): (
        "The project file keeps the progress of every copy, your notes and the pattern revision. Save "
        'it to your device before closing the page. To reopen it, upload it under "Open existing work" '
        '→ "Open pattern backup" in the sidebar. Undo history stays in this session only.'
    ),
    "保存工程（含进度）": "Save project (with progress)",
    "可记录针号、线材、暂停位置或返工情况。分享链接和图解备份不包含这些备注。": (
        "Record hook size, yarn, where you stopped, or rework. Share links and pattern backups do not "
        "include these notes."
    ),
    "工程超过 20 MiB 导入上限，请减少工程内容后再保存": (
        "The project exceeds the 20 MiB import limit; reduce its contents and save again"
    ),
    "工程保存失败：{error}": "Could not save the project: {error}",
    # Labels outside the page flow
    "前六圈顶视图：6、12、18、24、30、36 针": "Top view of the first six rounds: 6, 12, 18, 24, 30, 36 sts",
    "下载钩织工程": "Download crochet project",
    # Option values, shapes and preset labels (stored values stay Chinese)
    "标准": "Standard",
    "瘦": "Slim",
    "胖": "Chubby",
    "站立": "Standing",
    "坐姿": "Sitting",
    "其他": "Other",
    "头身（一体）": "Head and body (one piece)",
    "头身一体件的头部段": "Head section of the one-piece",
    "本地视觉估算（推荐）": "Local estimate (recommended)",
    "Mock 演示数据": "Mock demo data",
    "单个玩偶，所需部件可用下方列表表达": "A single doll whose parts are covered by the list below",
    "多个主体，需要先裁剪": "Several subjects; needs cropping first",
    "食品或其他无法用现有部件表达的作品": "Food or another item the available parts cannot describe",
    "上传 JSON 文件": "Upload a JSON file",
    "粘贴 JSON": "Paste JSON",
    "自定义": "Custom",
    "经典图解(粗线)": "Classic (bulky yarn)",
    "DK 中粗": "DK weight",
    "紧密玩偶(2.5mm)": "Tight amigurumi (2.5 mm)",
    "Q 版（推荐）": "Q-style (recommended)",
    "适中": "Balanced",
    "写实（照片原比例）": "Realistic (photo proportions)",
    "球形": "Sphere",
    "圆柱": "Cylinder",
    "开口杯形": "Open cup",
    "照片轮廓": "Photo outline",
    "头身一体": "One-piece head and body",
    "部件": "Part",
    "数量": "Quantity",
    "形状": "Shape",
    "尺寸": "Size",
    "连接": "Connections",
    "当前基础色": "Current base color",
    "原始结构色": "Original structure color",
    "肤色（待选色）": "Skin tone (not chosen yet)",
    "主体色（待选色）": "Main color (not chosen yet)",
    # Messages defined in app/models and shown by the UI
    "钩不出球形，也装不下安全眼": "too small to form a ball or hold safety eyes",
    "无法形成可填充的筒身": "too small to form a body that can be stuffed",
    "厘米尺寸由用户直接指定，不是从照片测得": (
        "Sizes in centimetres were entered directly, not measured from a photo."
    ),
    (
        "记号：X=短针，T=中长针，F=长针，E=长长针，V=加针（1针目钩2短针），A=减针（2针并1针），"
        "W=1针目钩3短针，M=三针短针并一针，B=枣形针（5卷长针并1，进出各1针），SL=引拔针，"
        "FV=长针加针（1针目出2长针），FA=长针并针（2长针并1），K=跳针（消耗1针、不产出，不是并针），"
        "NX=内钩短针，S-SC=站立短针；FLO=只挑前半针，BLO=只挑后半针；(4X,V)×6 = “4短针+1加针”重复 6 "
        "次。短针以外的这些针不能写成短针，行高也不按短针估算。"
    ): (
        "Key: X = sc, T = hdc, F = dc, E = tr, V = increase (2 sc in one st), A = decrease (2 sts into "
        "1), W = 3 sc in one st, M = sc3tog, B = bobble (5 dc together; uses 1 st, makes 1 st), SL = "
        "sl st, FV = dc increase (2 dc in one st), FA = dc2tog, K = skip (uses 1 st, makes none; not a "
        "decrease), NX = inner-loop sc, S-SC = standing sc; FLO = front loop only, BLO = back loop "
        "only; (4X,V)×6 = '4 sc + 1 increase' repeated 6 times. Stitches other than sc cannot be "
        "replaced by sc, and their row height is not estimated as sc."
    ),
    (
        "钩法：默认螺旋钩（不引拔、不翻转），每圈第一针挂记号扣；具体做法以本圈说明为准。"
        "普通圈可参考隐形减针（只挑两针目的前半针）；FLO/BLO 圈按本圈指定针法。头发和衣物常另起片钩，"
        "或改用中长针、长针，并可能换钩针。帽子也可以先合圈，再改成来回片钩。鞋底可以是锁针椭圆，"
        "再加一圈内钩短针，并衬入硬片。袖筒和裤筒有时单独起片，或反向钩，或同时穿入较早的一圈做出褶。"
        "头发也可以先钩一片较高的帽片，再把发束钩进留下的线圈。这些都不是身体螺旋的展开，"
        "行高不能按短针圈数估算。"
    ): (
        "Working method: crochet in a continuous spiral by default (no joining, no turning) with a "
        "marker in the first st of each round; the notes of each round take priority. Plain rounds may "
        "use the invisible decrease (front loops of the two sts only); follow the stated loops in "
        "FLO/BLO rounds. Hair and clothes are often worked flat as separate pieces, or in hdc or dc, "
        "sometimes with a different hook. Hats may also start in joined rounds and change to flat "
        "rows. Shoe soles may be a chain oval with one round of inner-loop sc and a stiff insert. "
        "Sleeves and trouser legs are sometimes started flat, worked in reverse, or worked through an "
        "earlier round to form a pleat. Hair may also start as a tall cap, with strands worked into "
        "the loops left free. None of these are an unrolled body spiral, so their row height cannot be "
        "estimated from sc rounds."
    ),
    (
        "加针点提示：按操作式给出的段尾或段中位置钩织，不再额外错位；每圈起点以记号扣为准。改用 CH "
        "起立＋SL 引拔圈钩法时，须重新核对起立针计数、换色边界与加减针位置。"
    ): (
        "Increase placement: work at the end or middle of each section as the formula states, with no "
        "extra offset; the marker shows the start of each round. If you switch to joined rounds (CH to "
        "start + SL to join), recheck whether the starting chain counts as a stitch, the color-change "
        "boundary and the placement of increases and decreases."
    ),
    # English-only notice
    "界面语言不改变图解内容：下载文件，以及图解中的针法说明、材料和装配文字，仍为简体中文。": (
        "The interface language does not change the pattern itself: downloads, and the stitch notes, "
        "materials and assembly text inside the pattern, are still in Simplified Chinese."
    ),
}
