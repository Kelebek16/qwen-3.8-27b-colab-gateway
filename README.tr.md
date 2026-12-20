[English](./README.md) · **Türkçe**

# Qwen3.8-27B · Colab API

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Kelebek16/qwen-3.8-27b-colab-api/blob/main/Qwen3_8_27B.ipynb)
![vLLM](https://img.shields.io/badge/vLLM-0.34.0-2563eb)
![BF16](https://img.shields.io/badge/BF16-128K-6750cc)

Qwen3.8-27B modelini Google Colab’da çalıştırın. OpenAI uyumlu API üzerinden sohbet edin, akış halinde yanıt alın ve araç çağrıları oluşturun. Araçları istemci çalıştırır.

```mermaid
flowchart TD
    A[İstemci] -->|HTTPS| B[ngrok]
    B --> C[FastAPI · 8001]
    C --> D[vLLM · 8000]
    D --> E[Qwen3.8-27B · GPU]
```

## Hızlı başlangıç

1. Yukarıdaki **Open in Colab** düğmesini kullanın veya [notebook’u inceleyin](./Qwen3_8_27B.ipynb). Yaklaşık 80 GB veya üzeri GPU belleğine sahip ayrı bir oturum kullanın. Sunucu 8000 ve 8001 portlarını kullanır.
2. Colab Secrets üzerinden `VLLM_API_KEY` (boşluksuz, en az 32 rastgele yazdırılabilir ASCII karakteri) ve `NGROK_TOKEN` erişimini açın. İsteğe bağlı olarak `HF_TOKEN` ve kullanıcı adlarını benzersiz anahtarlara eşleyen `EXTRA_API_KEYS_JSON` nesnesini ekleyin. `default` adı ayrılmıştır.
3. STOP kapalıyken **Tümünü çalıştır** seçeneğini kullanın. Yerel testlerden sonra HTTPS tüneli açılır. 12. adımda /v1 ile biten adresi kopyalayın. Oturumu açık tutun.

## Bilgisayarınızdan ilk istek

Yerel ortamınıza `openai` ve `python-dotenv` kurun. .env.example dosyasını .env olarak kopyalayıp adresi ve istemci anahtarınızı girin. ngrok anahtarı Colab’da kalsın.

```python
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(".env")
client = OpenAI(base_url=os.environ["QWEN_BASE_URL"], api_key=os.environ["VLLM_API_KEY"])
for chunk in client.chat.completions.create(
    model="qwen3.8-27b", stream=True,
    messages=[{"role": "user", "content": "Ankara hakkında bilgi ver."}],
):
    if chunk.choices:
        print(chunk.choices[0].delta.content or "", end="", flush=True)
```

## Sunucu ayarları

| Ayar | Varsayılan |
| --- | --- |
| Bağlam / varsayılan çıkış / en yüksek çıkış | 131.072 / 8.192 / 32.768 token |
| GPU bellek hedefi | %90 |
| Eşzamanlı istek | Toplam 4 |
| Sohbet kotası | Anahtar başına dakikada 120 |
| İstek boyutu | 20 MiB |
| Araç ayrıştırıcısı / düşünme | qwen3_xml / kapalı |

Toplu token ve görsel sınırlarını None bırakırsanız vLLM varsayılanları korunur. HIDE_REASONING yalnızca ayrı muhakeme alanlarını kaldırır. Araç, görsel, düşünme ve paralel istek testleri için RUN_EXTENDED_TESTS değerini True yapın.

## Oturumu yönetme

13. adım ana anahtarın kullanımını gösterir. Yeniden başlatmada sayaçlar sıfırlanır. Kapatmak için STOP değerini True yapıp yalnızca 14. adımı çalıştırın.

## Sorun giderme

Portlar doluysa farklı bir oturum seçin. Başlatma hatalarında /content/qwen_gateway_v2 içindeki vllm.log ve gateway.log dosyalarını inceleyin. 128K tek istek için üst sınırdır. Eşzamanlı istekler GPU belleğini paylaşır.
