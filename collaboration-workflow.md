# 友商洞察工作流指导书

2026-12-29 更新 · 适配公开版 [325f0742](https://github.com/lwyjames/vendor-keynote-insights/tree/325f0742c34cadea34d45c03cf6ea68e5421973c) · [更新记录](changelog.md)

从指定资料提炼可核实的结论。只做洞察时可在第 1 步结束。需要报告再做第 2 步，受控交付由具备工具的维护者完成第 3、4 步。

## 第一次使用 · 用两句话试一次

> 只用以下虚构材料。甲产品的发布会讲解词说“点一下，把书加入清单”。产品介绍页写着“可将清单分享给好友，计划下月开放”。请给我一条结论，列出证据、推断和仍待核实的事，先不做报告。

**核对结果**　讲解词提到加入清单，分享仍是计划。没有视频就不能说已看过演示，也无法据此判断功能实际上线日期。若希望继续，给出正文篇幅和允许使用的资料范围。

**第一次修改**　“仅把分享功能改为‘计划开放’，保留原始引文、来源及页面 ID。列出需要重查的交付物。” 还没建页时只改结论。已批准的报告如涉及改稿，先复核修订与批准范围，再更新受影响的文件。

## 1　确定问题与证据

提供讲解词、核心问题、每个问题的篇幅，以及希望使用的视频和官网。只用已获授权的来源。涉及特定产品或平台的启示时，说明希望比较的对象。缺少视频时可分析已有文字，不宣称完成画面核对。

> 只用附上的讲解词和指定官网，比较两项功能的目标受众。每项两页正文，另计封面、目录和章节封面。先给逐页草稿，区分证据和推断。

## 2　审阅同一份逐页清单

报告使用 Storyboard_Manifest.md。每页保留稳定 ID，修改意见回到清单。按 ID 关联证据，展示给读者的版本以观点和视觉意图为主。只有当前整稿得到明确确认后，才能进入受控成品制作。

## 3　同步批准页表

以下操作由助手或维护者在具备所需工具的环境中完成。所有输入使用工作副本。从本仓库根目录运行，变量 CHECK 指向内容统筹的 validate_storyboard_manifest.py，MASTER 为清单，MAP 为新的输出路径，REGISTER 为当前项目登记表，FILE 为成品。各变量均用绝对路径。先从[登记表模板](assets/project-register.json)建立工作副本，按[登记约定](references/register-contract.md)填写清单路径、指定资料和目标格式。已有登记表保留原证据。下方命令使用 POSIX shell，先设置各变量。

```sh
python3 -B "$CHECK" "$MASTER" --require-approved --page-map "$MAP"
python3 -B scripts/approved_pages.py sync "$REGISTER" "$MAP"
```

每条命令成功才继续。旧版仅含 slides 的页表需要重新生成，不能手动补批准信息。试算时不写入。若出现停用页，先迁移它的证据。核实清单身份、页序和工作副本，获得写入授权后才应用。

```sh
python3 -B scripts/approved_pages.py sync "$REGISTER" "$MAP" --apply
python3 -B scripts/validate_project.py "$REGISTER"
```

## 4　成品核对与验收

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

[返回说明](README.md)
