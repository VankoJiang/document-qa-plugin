# 文档问答插件

[English](README.md) | 简体中文

导入网页或文档，基于内容提问，并展开答案引用的原文。它以本地网页应用的形式独立运行，后端只用 Python 标准库，无需安装第三方依赖。

> **代码开源，但依赖收费的云服务。** 网页提取、文档解析和模型问答通过第三方云服务完成，导入自己的资料需要自备 API Key，并可能产生费用。目前不能完全离线使用。本项目与服务提供方没有隶属关系。
>
> 如果要给手机助手接入 API，请看另一个独立项目：[文档问答 API](https://github.com/VankoJiang/document-qa-api)。两者使用不同的云服务，代码互不依赖。

![内置样例：左侧是资料，右侧是答案和展开的引用原文](docs/screenshot-zh.png)

*图为内置样例，无需 API Key 即可体验。*

## 支持的资料

| 类型 | 格式 |
| --- | --- |
| 网页 | 公开的 HTTP / HTTPS 链接 |
| 文档 | PDF、DOC、DOCX、TXT |
| 表格与演示 | XLSX、PPTX |
| 图片 | PNG、JPG、JPEG |

文档、表格、演示和图片可以本地上传，也可以使用带文件后缀的公开直链。

## 快速开始

```bash
git clone https://github.com/VankoJiang/document-qa-plugin.git
cd document-qa-plugin
python3 server.py
```

打开 [http://127.0.0.1:8765](http://127.0.0.1:8765)，点击「体验内置样例」即可走完问答与展开原文的流程。样例使用预设答案，不需要 API Key。

页面和内置样例支持中文与英文，首次打开时跟随浏览器语言，也可以用右上角的按钮切换。

导入自己的资料并提问，需要先设置云服务的 API Key 再启动。服务地址定义在 `server.py` 开头：

```bash
export READER_API_KEY="你的 API Key"
python3 server.py
```

| 配置 | 说明 |
| --- | --- |
| `READER_API_KEY` | 云服务 API Key |
| `READER_OCR_API_KEY` | 可选，OCR 单独授权时使用 |
| `READER_MODEL` | 可选，默认值见 `server.py` |
| `READER_DATA_DIR` 或 `--data-dir` | 可选，资料目录，默认 `data/` |
| `--port` | 可选，默认 `8765` |

## 工作方式

| 输入 | 处理 |
| --- | --- |
| 公开网页 | 网页提取服务获取正文 |
| 本地文件或带文件后缀的公开文档直链 | OCR 服务异步解析，提取分页面文本 |
| 已导入资料和问题 | 大模型问答，返回可展开的原文引用 |

本地上传上限 10 MB。问答保留最近三轮，长来源按关键词挑选相关片段，因此长文摘要仅覆盖检索到的片段。

## 供 agent 调用

项目自带一个 skill：[`skills/document-qa`](skills/document-qa/SKILL.md)。agent 可以用它通过本地服务导入资料、提问，并拿到带引用的答案。在 Claude Code 中使用时，把它复制到 skills 目录：

```bash
mkdir -p ~/.claude/skills
cp -R skills/document-qa ~/.claude/skills/
```

保持 `python3 server.py` 运行，然后对 agent 说“用 document-qa 总结这份 PDF”即可。其他 agent 可以直接读取 `SKILL.md`。也可以自己运行脚本：

```bash
python3 skills/document-qa/scripts/docqa.py import "https://example.com/article"
python3 skills/document-qa/scripts/docqa.py ask "资料 ID" "有哪些要点？"
```

脚本默认连接 `http://127.0.0.1:8765`，使用其他端口时请设置 `DOCQA_URL`。

## 隐私、费用与安全

- **会发送给第三方云服务的内容：** 上传的文件、导入的链接，以及提问时的问题、最近三轮对话和相关原文片段。请勿导入无权外发的资料。
- **保存在本机的内容：** 上传原件和解析文本存放在 `data/documents.sqlite3`，**未加密**。页面暂不支持删除单份资料；停止服务后删除资料目录会清空整个资料库。
- **费用：** 网页抓取、文档解析和模型问答都可能计费，以服务提供方的计费说明为准。
- **部署：** 服务没有登录和限流，仅供本机单用户使用，请勿直接暴露到公网。

## 本地资料库

- 页面的「本地资料库」可重新打开已解析资料，下载上传原件和带页码的解析 JSON。
- 通过链接导入时保存原始链接与解析结果。原文件仍由原链接提供。
- 同后缀的上传文件按内容 SHA-256 去重。链接按完整地址复用已保存的快照；来源内容更新时，用新的链接或上传新版文件导入。
- OCR 任务 ID 随上传一并保存。提交成功后若页面关闭或服务重启，重新导入同一文件或链接可继续查询原任务。
- 如果旧任务一直失败或已过期，点击「放弃旧任务，重新提交解析」可新建任务，这可能再次计费。
- 问答记录仅由当前页面维护，刷新后不保留。

## 许可证

[MIT](LICENSE)
