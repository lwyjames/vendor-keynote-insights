# 友商洞察 · 发行前指导书核查清单

每次准备发布时，将下列检查结果写入本次发行记录。涉及使用方式的修改，与说明和示例一同提交。仅改实现细节时，记录不影响使用方式的依据。

## 指导书写给使用者

正文只写使用者需要关注的步骤。逐段判断“读完这段，使用者需要做什么决定或动作？” 保留材料准备、可复制的提问、需要选择或确认的事项、修改反馈、结果验收及遇到问题时的下一步。

- [ ] 助手自行完成的步骤默认省略。只在影响用户选择、等待或验收时，用一句话说明结果。
- [ ] 能用一句话说明的操作，不要求读者填表、维护编号、手算参数、手改文件或运行命令。技术复现、依赖安装和内部检查放在维护资料。
- [ ] 至少有一个从首次提问到第一次修改的连贯例子。读者能判断改对没有，知道材料不足时能先做到哪一步。

## 先核对变更

- [ ] 对照上一个公开提交和本次差异，检查输入与授权、默认行为、命令参数、外部依赖、输出、验收标准、旧版迁移七项。
- [ ] 对每项变化注明影响的章节。同步 [README](../README.md)、[工作流指导书](../collaboration-workflow.md)、相关专题和[更新记录](../changelog.md)，按实际情况更新适配版本。
- [ ] 从 README 进入指导书，以普通使用者的身份检查任务目标、所需素材、首次提问、关键选择、第一次修改、期望结果、验收和问题处理。验证链接、文件名、大小写和示例命令。
- [ ] 在新目录使用可公开复现的材料，保留旧结果。检查无私人链接、账号路径、敏感数据或缺少授权的资源。

## 本仓库的回归练习

用批准整稿和独立读取的成品做一次核对。验证旧页表及错误顺序被拦截，观测文件路径可以登记，新文件在视觉检查前保持待复核。

## 记录结果

| 变更与受影响的使用步骤 | 指导书章节或无需修改的原因 | 实测环境和输入 | 预期与实际结果 | 未验项与影响 |
|---|---|---|---|---|
| 每项变更填写一行 | 记录可定位的章节 | 记录版本与样例 | 通过、失败或未测 | 写明范围 |

- [ ] 处理错误命令、断链、内容冲突和不应公开的材料后复测。将脚本结果、人工检查和外部平台实测分开记录。
- [ ] 发布后按提交号从远端回读文件，复查 README 入口、指导书、更新记录及改动范围，记录最终提交号和上一可用版本。

---

## 维护者复测资料

本节供维护者在仓库根目录复现练习。使用独立副本和新的输出目录，普通使用者可直接按前面的指导书提问。

报告使用 Storyboard_Manifest.md。每页保留稳定 ID，修改意见回到清单。按 ID 关联证据，展示给读者的版本以观点和视觉意图为主。只有当前整稿得到明确确认后，才能进入受控成品制作。

## 同步批准页表

以下操作由助手或维护者在具备所需工具的环境中完成。所有输入使用工作副本。从本仓库根目录运行，变量 CHECK 指向内容统筹的 validate_storyboard_manifest.py，MASTER 为清单，MAP 为新的输出路径，REGISTER 为当前项目登记表，FILE 为成品。各变量均用绝对路径。先从[登记表模板](../assets/project-register.json)建立工作副本，按[登记约定](../references/register-contract.md)填写清单路径、指定资料和目标格式。已有登记表保留原证据。下方命令使用 POSIX shell，先设置各变量。

```sh
python3 -B "$CHECK" "$MASTER" --require-approved --page-map "$MAP"
python3 -B scripts/approved_pages.py sync "$REGISTER" "$MAP"
```

每条命令成功才继续。旧版仅含 slides 的页表需要重新生成，不能手动补批准信息。试算时不写入。若出现停用页，先迁移它的证据。核实清单身份、页序和工作副本，获得写入授权后才应用。

```sh
python3 -B scripts/approved_pages.py sync "$REGISTER" "$MAP" --apply
python3 -B scripts/validate_project.py "$REGISTER"
```

## 成品核对与验收

先对实际成品作独立观察。HTML 每页用 data-storyboard-id 和可见标题，ZIP 仅保留一个 index.html。PPTX 的每页备注含唯一 STORYBOARD_ID 标记。PDF 检查可读的页首标题和页数，不能据此断定隐藏 ID。图像化标题、动态页面和缺少解析器的情况应如实记录。

```sh
python3 -B scripts/approved_pages.py compare "$MASTER" "$MAP" "$FILE"
```

**`--slides` 接收 JSON 文件路径。** `compare` 只输出核对摘要，不生成这个文件。以 HTML 为例，从实际成品逐页读取 ID 和标题，按出现顺序保存为 UTF-8 文件 `observed-slides.json`。以下仅示范两页的文件格式。

```json
[
  {"id":"BK-LIST","title":"阅读清单"},
  {"id":"BK-NOTES","title":"阅读笔记"}
]
```

每种成品单独核对。不要复制预期清单冒充观测。PDF 只能核页数与可读页首标题，需另核页面对应关系，无法确认时保留待核状态。将 `OBSERVED` 指向观测文件的绝对路径，`FORMAT` 取 `html`、`zip`、`pptx` 或 `pdf`。下例假定观测文件在当前目录，`FILE` 指向已核对的 HTML。登记会更新工作副本，新文件的视觉复核状态回到 `pending`。

```sh
OBSERVED="$PWD/observed-slides.json"
FORMAT=html
python3 -B scripts/record_artifact.py "$REGISTER" "$FORMAT" "$FILE" --slides "$OBSERVED"
```

逐页检查清晰度、内容完整性、图片证据和布局。只将确已通过的对应版本标记为 passed。所有目标格式复核后再检查交付条件。

```sh
python3 -B scripts/validate_project.py "$REGISTER" --delivery
```

若主稿、资产或文件版本变化，复查受影响项并重新登记。保留历史证据和原始文件。站点发布和外发须有相应授权。

## 常见问题与依赖

- **找不到文件**　核对 `OBSERVED` 指向的文件是否存在。直接传数组字符串会被当作文件名。
- **页表被拒绝**　确认主稿的项目、修订、内容和批准范围，使用配套[内容统筹](https://github.com/lwyjames/presentation-storyboard-governance)重新生成整稿页表，失败时停用旧表。
- **解析器缺失**　Python 脚本核对 HTML 和 ZIP 需 lxml，PDF 需 PyMuPDF，PPTX 需 python-pptx。缺少相应环境时可交分析草稿，另列未验格式。

## 新手入口和候选包复核

- [ ] 用未登录 GitHub 的窗口从首页下载单项 ZIP，确认大小和摘要与 [下载清单](https://github.com/lwyjames/vendor-keynote-insights/blob/main/downloads/README.md) 一致，能找到指导书和练习。
- [ ] 解压后顶层只有 `vendor-keynote-insights`，下一层直接包含 SKILL.md 和配套文件。排除仓库设置与 downloads 目录，勿重复压入旧包。候选包在 agents/openai.yaml 的 policy.products 中仅略去当前本地读取器无法识别的 api 值，保留 chatgpt、codex 和 atlas。源码中的平台声明保持原样。该候选包不用于验证 API 接入。
- [ ] 用空白账号分别验证 ChatGPT 和 WorkBuddy，记录平台、版本、账号权限、上传提示、名称、启用状态和实际调用证据。用首页原题先试一次，再在同一对话只改一处，记录用时和偏差。不能仅凭本地加载或相似回答判定通过。
- [ ] 每次修改指导书、示例或能力后，重新检查题面、资源、依赖和安装包。变更包名并更新首页、校验值及验收状态。仅对已实测的平台说明兼容性。
