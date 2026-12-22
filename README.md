# Qianfan Reader Demo

English | [简体中文](README.zh-CN.md)

Import web pages or documents on your own machine, ask questions about them, and expand the source passages cited in each answer. The backend uses only the Python standard library, so there are no third-party dependencies to install.

> This is a personal example that calls Baidu Qianfan APIs. It is not an official Baidu project. The app interface and the built-in sample are in Chinese.

## Quick start

```bash
git clone https://github.com/VankoJiang/qianfan-reader-demo.git
cd qianfan-reader-demo
python3 server.py
```

Open [http://127.0.0.1:8765](http://127.0.0.1:8765) and click 「体验内置样例」 (Try the built-in sample) to walk through asking a question and expanding the sources. The sample uses preset answers and needs no API key.

To import your own material and ask questions about it, set an API key before starting the server:

```bash
export QIANFAN_API_KEY="your API key"
python3 server.py
```

| Setting | Description |
| --- | --- |
| `QIANFAN_API_KEY` | Qianfan API key. `BAIDU_API_KEY` is also accepted |
| `QIANFAN_OCR_API_KEY` | Optional. Use it if OCR is authorized separately |
| `QIANFAN_MODEL` | Optional. Defaults to `deepseek-v4.1-flash-1214` |
| `QIANFAN_READER_DATA_DIR` or `--data-dir` | Optional data directory. Defaults to `data/` |
| `--port` | Optional. Defaults to `8765` |

## How it works

The linked API documentation is in Chinese.

| Input | Processing |
| --- | --- |
| Public web page | [Qianfan Web Fetch](https://cloud.baidu.com/doc/qianfan-api/s/3mx8os7sb) extracts the main text |
| Local file, or a public document link ending in a file extension | [OCR document parsing](https://cloud.baidu.com/doc/OCR/s/Klxag8wiy) runs asynchronously, and the [result API](https://cloud.baidu.com/doc/qianfan-api/s/Hmwbl49d8) returns text by page |
| Imported material plus a question | [Qianfan Chat Completions](https://cloud.baidu.com/doc/qianfan-api/s/wmwbl48n4) answers with expandable source citations |

Local uploads are limited to 10 MB. Each question includes up to the last three rounds of conversation. For long sources, relevant passages are selected by keyword, so a summary of a long document covers only the passages retrieved.

## Privacy, cost and security

- **Sent to Baidu:** uploaded files, imported links and, when you ask a question, the question itself, up to the last three rounds of conversation and relevant source passages. Do not import material you are not allowed to share externally.
- **Stored on your machine:** uploaded originals and parsed text are kept **unencrypted** in `data/documents.sqlite3`. The interface cannot delete individual documents yet. Stopping the server and deleting the data directory clears the entire library.
- **Cost:** web fetching, document parsing and model calls may all be billed. See Baidu AI Cloud's pricing for details.
- **Deployment:** there is no login or rate limiting. The app is meant for one user on one machine, so do not expose it directly to the internet.

## Local library

- Open 「本地资料库」 (Local library) to return to parsed material, or to download uploaded originals and the parsed JSON with page numbers.
- Importing a link saves the link and the parsed result. The original file stays at its source.
- Uploads with the same extension are deduplicated by SHA-256 of their content. Links reuse the snapshot saved for the exact same address. If the source changes, import it from a new link or upload the new version.
- OCR task IDs are saved with each upload. If you close the page or restart the server after submitting, import the same file or link again to resume the original task.
- If an old task keeps failing or has expired, click 「放弃旧任务，重新提交解析」 (Discard the old task and resubmit) to create a new one. This may be billed again.
- Conversations are held only by the current page and are lost on refresh.

## License

[MIT](LICENSE)
