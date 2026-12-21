**English** · [Türkçe](./README.tr.md)

# Qwen 3.8 27B · Agentic AI Gateway

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/emrebalkan16/qwen-3.8-27b-colab-gateway/blob/main/Qwen3_8_27B.ipynb)
![vLLM 0.34.0](https://img.shields.io/badge/vLLM-0.34.0-2563eb)
![API FastAPI](https://img.shields.io/badge/API-FastAPI-087F8C)
![Weights BF16](https://img.shields.io/badge/Weights-BF16-6750cc)
![Context 128K](https://img.shields.io/badge/Context-128K-1E293B)

Serve Qwen3.8-27B on Google Colab with an OpenAI-compatible API for chat, streaming and tool calls. The client executes tools.

<p align="center">
  <img src="./docs/flow-en.svg" width="280" alt="Client → HTTPS → ngrok → FastAPI · 8001 → vLLM · 8000 → Qwen3.8-27B · GPU">
</p>

## Quick start

1. Use **Open in Colab** above or [inspect the notebook](./Qwen3_8_27B.ipynb). Use a separate runtime with about 80 GB or more VRAM. The notebook uses ports 8000 and 8001.
2. Grant access to Colab Secrets `VLLM_API_KEY` (32+ random printable ASCII characters without spaces) and `NGROK_TOKEN`. Optional secrets are `HF_TOKEN` and `EXTRA_API_KEYS_JSON`, a JSON object mapping usernames to distinct keys. The name `default` is reserved.
3. Choose **Run all** with STOP disabled. Local checks precede HTTPS access. Step 12 prints the base URL ending in /v1. Keep the runtime connected.

Step 4 uses `virtualenv` for Python 3.13 compatibility. If pip is missing, it tries `ensurepip` and falls back to `get-pip.py` from bootstrap.pypa.io.

## Send a streaming request

Install `openai` and `python-dotenv` locally. Copy .env.example to .env, then enter the URL and your client key. Keep the ngrok token in Colab.

```python
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(".env")
client = OpenAI(base_url=os.environ["QWEN_BASE_URL"], api_key=os.environ["VLLM_API_KEY"])
for chunk in client.chat.completions.create(
    model="qwen3.8-27b", stream=True,
    messages=[{"role": "user", "content": "Tell me about Ankara."}],
):
    if chunk.choices:
        print(chunk.choices[0].delta.content or "", end="", flush=True)
```

## Server configuration

| Setting | Default |
| --- | --- |
| Context / default output / maximum output | 131,072 / 8,192 / 32,768 tokens |
| GPU memory target | 90% |
| Concurrent requests | 4 shared |
| Chat quota | 120 per minute per key |
| Request size | 20 MiB |
| Tools / thinking | qwen3_xml / off |

Leave batch and image overrides at None to keep vLLM defaults. HIDE_REASONING removes structured reasoning fields only. Set RUN_EXTENDED_TESTS to True for additional tool, image, thinking and parallel checks.

## Manage the session

Run these commands in a separate code cell in the same Colab runtime.

| Action | Command |
| --- | --- |
| Check vLLM and FastAPI health | `qwen_status()` |
| Inspect GPU memory | `!nvidia-smi` |
| Refresh usage counters | Run step 13 |
| Stop the model, gateway and ngrok tunnel | `stop_gateway_v2()` |

Alternatively, set `STOP = True` in step 14 and run only that cell. Restore `False` before **Run all**.

**Restart** by running steps 8–12 in order in the same runtime. Update your client URL. Usage counters reset. In a fresh runtime, start at step 1.

Stopping services leaves the Colab runtime running. When done with the GPU, save any files you need, then disconnect and delete the runtime.

## Troubleshooting

Use a different runtime if ports are occupied. For startup errors inspect vllm.log and gateway.log under /content/qwen_gateway_v2. A 128K context is a per-request ceiling. Concurrent requests share GPU memory.
