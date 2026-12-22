# 千帆阅读助手 Demo

[English](README.md) | 简体中文

在本机导入网页或文档，基于内容提问，并展开答案引用的原文。后端只用 Python 标准库，无需安装第三方依赖。

> 本项目是调用百度千帆 API 的个人示例，非百度官方项目。

## 快速开始

```bash
git clone https://github.com/VankoJiang/qianfan-reader-demo.git
cd qianfan-reader-demo
python3 server.py
```

打开 [http://127.0.0.1:8765](http://127.0.0.1:8765)，点击「体验内置样例」即可走完问答与展开原文的流程。样例使用预设答案，不需要 API Key。

导入自己的资料并提问，需要先设置 API Key 再启动：

```bash
export QIANFAN_API_KEY="你的 API Key"
python3 server.py
```

| 配置 | 说明 |
| --- | --- |
| `QIANFAN_API_KEY` | 千帆 API Key，也接受 `BAIDU_API_KEY` |
| `QIANFAN_OCR_API_KEY` | 可选，OCR 单独授权时使用 |
| `QIANFAN_MODEL` | 可选，默认 `deepseek-v4.1-flash-1214` |
| `QIANFAN_READER_DATA_DIR` 或 `--data-dir` | 可选，资料目录，默认 `data/` |
| `--port` | 可选，默认 `8765` |

## 工作方式

| 输入 | 处理 |
| --- | --- |
| 公开网页 | [千帆 Web Fetch](https://cloud.baidu.com/doc/qianfan-api/s/3mx8os7sb) 提取正文 |
| 本地文件或带文件后缀的公开文档直链 | [OCR 文档解析](https://cloud.baidu.com/doc/OCR/s/Klxag8wiy) 异步解析，[结果接口](https://cloud.baidu.com/doc/qianfan-api/s/Hmwbl49d8) 提取分页面文本 |
| 已导入资料和问题 | [千帆 Chat Completions](https://cloud.baidu.com/doc/qianfan-api/s/wmwbl48n4) 问答，返回可展开的原文引用 |

本地上传上限 10 MB。问答保留最近三轮，长来源按关键词挑选相关片段，因此长文摘要仅覆盖检索到的片段。

## 隐私、费用与安全

- **会发送给百度的内容：** 上传的文件、导入的链接，以及提问时的问题、最近三轮对话和相关原文片段。请勿导入无权外发的资料。
- **保存在本机的内容：** 上传原件和解析文本存放在 `data/documents.sqlite3`，**未加密**。页面暂不支持删除单份资料；停止服务后删除资料目录会清空整个资料库。
- **费用：** 网页抓取、文档解析和模型问答都可能计费，以百度智能云的计费说明为准。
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
