# 友商洞察

用两句话练习区分已公布的事实和未来计划。

**[下载候选安装包 ZIP](https://github.com/lwyjames/vendor-keynote-insights/raw/refs/heads/main/downloads/vendor-keynote-insights-20261229-rc1.zip)**　·　**[工作流指导书](collaboration-workflow.md)**

无需 GitHub 账号。下载后保留完整 ZIP。此包已做离线检查，ChatGPT 和 WorkBuddy 的实际导入均待验证。

### 1　选择你使用的平台

- [ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt)　插件（Plugins）→ Skills → 添加（Add）→ 从电脑上传。确认来源可信，按提示选包，查看扫描结果。
- [WorkBuddy](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)　技能 → 添加技能 → 上传技能。导入后在“已安装”里确认已开启。

找不到上传入口，先确认账号权限。若平台不接受这个 ZIP，保留提示和文件名反馈给维护者。不用反复下载或手动改包。

### 2　第一次使用

新开对话，选择「友商洞察」。若只显示英文，找 `vendor-keynote-insights`。发送下面这句，有调用提示时核对名称。

```text
只用以下虚构材料。甲产品的发布会讲解词说“点一下，把书加入清单”。产品介绍页写着“可将清单分享给好友，计划下月开放”。请给我一条结论，列出证据、推断和仍待核实的事，先不做报告。
```

### 3　第一次修改

在同一对话接着发。

```text
把结论缩成一句，保留“分享计划开放”这个限定。请把直接证据和你的推断分开列在下面。
```

缩短后的结论仍保留“计划开放”，直接证据和推断分列。这道练习无需其他 Skill。

## 更多用法和本地运行说明

原名 Vendor Keynote Insights。技术名为 `vendor-keynote-insights`。根据指定发布会的讲解词、视频和官网，区分已公布事实、现场演示、未来计划和分析推断，按需形成可追溯的报告。

需要源码时，选 main 分支的 Code → Download ZIP。源码包和上面的单项候选包用途不同。仅阅读指导书或做文字练习，无需配置本地制作工具。

## 先做分析

> 只根据我提供的讲解词，找出这场发布会面向的主要用户。把明确表述和你的推断分开，列出还缺哪些证据。暂时不制作演示文稿。

请同时附上讲解词。来源不全时标明限制，不能把一段演示推断成普遍效果。仅做分析无须准备完整分镜、登记表或导出工具。

## 从分析到报告

保留 [SKILL.md](SKILL.md) 所在的完整源码目录，通过支持本地 Skill 的宿主加载。下载源码不会自动安装到个人账号。完整报告需配套[内容统筹](https://github.com/lwyjames/presentation-storyboard-governance)，其页表必须支持 approved-map/1。缺少配套工具时可以交付分析和草案，保留未完成的交接检查。

| 环节 | 要准备的材料 |
|---|---|
| 立项 | [需求清单](assets/brief-template.md)、指定资料、核心问题与大致篇幅 |
| 证据与清单 | [视频取证](references/video-capture.md)、[登记表模板](assets/project-register.json)、[字段和版本约定](references/register-contract.md) |
| 交付 | [画面与导出检查](references/visual-and-export.md)、[交付报告模板](assets/delivery-report-template.md) |

## 解析与版本配套

脚本在 Python 3.12 环境测试。按所需格式准备解析工具。HTML、ZIP 使用 lxml，PDF 使用 PyMuPDF，PPTX 使用 python-pptx。登记、证据整理和页表同步使用标准库。排版、渲染与在线发布另需相应工具和授权。

升级时将 approved_pages.py、record_artifact.py 和 validate_project.py 作为一个版本使用。旧项目先备份，重新从获批整稿生成页表并试算，再按需迁移。旧成品的检查记录不能自动算作新版本已验收。回退时恢复配套源码和迁移前的备份，保留新增工作。

[更新记录](changelog.md) · [维护者 · 发行核查与复测示例](docs/release-checklist.md)
