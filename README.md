# Document Q&A Plugin

English | [简体中文](README.zh-CN.md)

Import web pages or documents, ask questions about them, and expand the source passages cited in each answer. It runs on its own as a local web app. The backend uses only the Python standard library, so there are no third-party dependencies to install.

> **The code is open source, but it relies on paid cloud services.** Web extraction, document parsing and model answers are handled by third-party cloud services, so importing your own material needs your own API key, and usage may be charged. It cannot run fully offline. This project is not affiliated with the service provider.
>
> Building an API for a phone assistant? See the separate project [Document Q&A API](https://github.com/VankoJiang/document-qa-api). It uses a different cloud service, and neither project depends on the other's code.

![The built-in sample: a source on the left, and an answer with its cited passage expanded on the right](docs/screenshot-en.png)

*The built-in sample, which works without an API key.*

## Supported sources

| Type | Formats |
| --- | --- |
| Web pages | Public HTTP / HTTPS links |
| Documents | PDF, DOC, DOCX, TXT |
| Spreadsheets and slides | XLSX, PPTX |
| Images | PNG, JPG, JPEG |

Documents, spreadsheets, slides and images can be uploaded from your computer or imported from a public link ending in the file extension.

## Quick start

```bash
git clone https://github.com/VankoJiang/document-qa-plugin.git
cd document-qa-plugin
python3 server.py
```

Open [http://127.0.0.1:8765](http://127.0.0.1:8765) and click **Try the built-in sample** to walk through asking a question and expanding the sources. The sample uses preset answers and needs no API key.

The interface and the built-in sample are available in English and Chinese. The page follows your browser language at first, and you can switch with the button in the top right corner.

To import your own material and ask questions about it, set an API key for the cloud service before starting the server. The service addresses are defined at the top of `server.py`:

```bash
export READER_API_KEY="your API key"
python3 server.py
```

| Setting | Description |
| --- | --- |
| `READER_API_KEY` | API key for the cloud service |
| `READER_OCR_API_KEY` | Optional. Use it if OCR is authorized separately |
| `READER_MODEL` | Optional. See `server.py` for the default |
| `READER_DATA_DIR` or `--data-dir` | Optional data directory. Defaults to `data/` |
| `--port` | Optional. Defaults to `8765` |

## How it works

| Input | Processing |
| --- | --- |
| Public web page | A web extraction service returns the main text |
| Local file, or a public document link ending in a file extension | An OCR service parses the document asynchronously and returns text by page |
| Imported material plus a question | A language model answers with expandable source citations |

Local uploads are limited to 10 MB. Each question includes up to the last three rounds of conversation. For long sources, relevant passages are selected by keyword, so a summary of a long document covers only the passages retrieved.

## Use it from an agent

The project includes a skill, [`skills/document-qa`](skills/document-qa/SKILL.md), that lets an agent import sources, ask questions and get cited answers through the local service. For Claude Code, copy it into your skills directory:

```bash
mkdir -p ~/.claude/skills
cp -R skills/document-qa ~/.claude/skills/
```

Keep `python3 server.py` running, then ask the agent something like "Use document-qa to summarize this PDF". For other agents, point them to `SKILL.md`. You can also run the script yourself:

```bash
python3 skills/document-qa/scripts/docqa.py import "https://example.com/article"
python3 skills/document-qa/scripts/docqa.py ask "SOURCE_ID" "What are the key points?"
```

The script connects to `http://127.0.0.1:8765` by default. Set `DOCQA_URL` if you use another port.

## Privacy, cost and security

- **Sent to third-party cloud services:** uploaded files, imported links and, when you ask a question, the question itself, up to the last three rounds of conversation and relevant source passages. Do not import material you are not allowed to share externally.
- **Stored on your machine:** uploaded originals and parsed text are kept **unencrypted** in `data/documents.sqlite3`. The interface cannot delete individual documents yet. Stopping the server and deleting the data directory clears the entire library.
- **Cost:** web fetching, document parsing and model calls may all be billed. See the service provider's pricing for details.
- **Deployment:** there is no login or rate limiting. The app is meant for one user on one machine, so do not expose it directly to the internet.

## Local library

- Open **Local library** to return to parsed material, or to download uploaded originals and the parsed JSON with page numbers.
- Importing a link saves the link and the parsed result. The original file stays at its source.
- Uploads with the same extension are deduplicated by SHA-256 of their content. Links reuse the snapshot saved for the exact same address. If the source changes, import it from a new link or upload the new version.
- OCR task IDs are saved with each upload. If you close the page or restart the server after submitting, import the same file or link again to resume the original task.
- If an old task keeps failing or has expired, click **Discard the old task and resubmit** to create a new one. This may be billed again.
- Conversations are held only by the current page and are lost on refresh.

## License

[MIT](LICENSE)
