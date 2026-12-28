# 友商报告的制作和核对

## 1　确定问题与证据

提供讲解词、核心问题、每个问题的篇幅，以及希望使用的视频和官网。只用已获授权的来源。涉及特定产品或平台的启示时，说明希望比较的对象。缺少视频时可分析已有文字，不宣称完成画面核对。

> 只用附上的讲解词和指定官网，比较两项功能的目标受众。每项两页正文，另计封面、目录和章节封面。先给逐页草稿，区分证据和推断。

## 2　审阅同一份逐页清单

报告使用 Storyboard_Manifest.md。每页保留稳定 ID，修改意见回到清单。按 ID 关联证据，展示给读者的版本以观点和视觉意图为主。只有当前整稿得到明确确认后，才能进入受控成品制作。

## 3　同步批准页表

以下操作由助手或维护者在具备所需工具的环境中完成。所有输入使用工作副本。从本仓库根目录运行，变量 CHECK 指向内容统筹的 validate_storyboard_manifest.py，MASTER 为清单，MAP 为新的输出路径，REGISTER 为当前项目登记表，FILE 为成品。各变量均用绝对路径。先按[登记约定](references/register-contract.md)填写指定资料和目标格式。

```sh
python3 -B "$CHECK" "$MASTER" --require-approved --page-map "$MAP"
python3 -B scripts/approved_pages.py sync "$REGISTER" "$MAP"
```

每条命令成功才继续。旧版仅含 slides 的页表需要重新生成，不能手动补批准信息。试算时不写入。若出现停用页，先迁移它的证据。核实清单身份、页序和工作副本，获得写入授权后才应用。

```sh
python3 -B scripts/approved_pages.py sync "$REGISTER" "$MAP" --apply
python3 -B scripts/validate_project.py "$REGISTER"
```

## 4　检查实际成品

先对实际成品作独立观察。HTML 每页用 data-storyboard-id 和可见标题，ZIP 仅保留一个 index.html。PPTX 的每页备注含唯一 STORYBOARD_ID 标记。PDF 检查可读的页首标题和页数，不能据此断定隐藏 ID。图像化标题、动态页面和缺少解析器的情况应如实记录。

```sh
python3 -B scripts/approved_pages.py compare "$MASTER" "$MAP" "$FILE"
```

若核对通过，用实际观测得到的有序 id、title 数组作为 OBSERVED。FORMAT 取 html、zip、pptx 或 pdf。禁止复制预期清单冒充实际观测。下列登记操作会更新项目工作副本，记录新文件后视觉检查状态回到 pending。

```sh
python3 -B scripts/record_artifact.py "$REGISTER" "$FORMAT" "$FILE" --slides "$OBSERVED"
```

逐页检查清晰度、内容完整性、图片证据和布局。只将确已通过的对应版本标记为 passed。所有目标格式复核后再检查交付条件。

```sh
python3 -B scripts/validate_project.py "$REGISTER" --delivery
```

若主稿、资产或文件版本变化，复查受影响项并重新登记。保留历史证据和原始文件。站点发布和外发须有相应授权。

[返回说明](README.md)
