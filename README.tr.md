[English](./README.md) · **Türkçe**

# Qwen 3.8 27B · Agentic AI Gateway

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/emrebalkan16/qwen-3.8-27b-colab-gateway/blob/main/Qwen3_8_27B.ipynb)
![vLLM 0.34.0](https://img.shields.io/badge/vLLM-0.34.0-2563eb)
![API FastAPI](https://img.shields.io/badge/API-FastAPI-087F8C)
![Ağırlıklar BF16](https://img.shields.io/badge/A%C4%9F%C4%B1rl%C4%B1klar-BF16-6750cc)
![Bağlam 128K](https://img.shields.io/badge/Ba%C4%9Flam-128K-1E293B)

Qwen3.8-27B modelini Google Colab’da çalıştırın. OpenAI uyumlu API üzerinden sohbet edin, akış halinde yanıt alın ve araç çağrıları oluşturun. Araçları istemci çalıştırır.

<p align="center">
  <img src="./docs/flow-tr.svg" width="280" alt="İstemci → HTTPS → ngrok → FastAPI · 8001 → vLLM · 8000 → Qwen3.8-27B · GPU">
</p>

## Hızlı başlangıç

1. Yukarıdaki **Open in Colab** düğmesini kullanın veya [notebook’u inceleyin](./Qwen3_8_27B.ipynb). Yaklaşık 80 GB veya üzeri GPU belleğine sahip ayrı bir oturum kullanın. Sunucu 8000 ve 8001 portlarını kullanır.
2. Colab Secrets üzerinden `VLLM_API_KEY` (boşluksuz, en az 32 rastgele yazdırılabilir ASCII karakteri) ve `NGROK_TOKEN` erişimini açın. İsteğe bağlı olarak `HF_TOKEN` ve kullanıcı adlarını benzersiz anahtarlara eşleyen `EXTRA_API_KEYS_JSON` nesnesini ekleyin. `default` adı ayrılmıştır.
3. STOP kapalıyken **Tümünü çalıştır** seçeneğini kullanın. Yerel testlerden sonra HTTPS tüneli açılır. 12. adımda /v1 ile biten adresi kopyalayın. Oturumu açık tutun.

4. adım Python 3.13 uyumluluğu için `virtualenv` kullanır. pip eksikse önce `ensurepip` denenir. Başarısız olursa bootstrap.pypa.io üzerinden `get-pip.py` indirilip çalıştırılır.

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

Aşağıdaki komutları aynı Colab oturumunda ayrı bir kod hücresinde çalıştırın.

| İşlem | Komut |
| --- | --- |
| vLLM ve FastAPI durumunu kontrol et | `qwen_status()` |
| GPU belleğini kontrol et | `!nvidia-smi` |
| Kullanım sayaçlarını yenile | 13. adımı çalıştırın |
| Modeli, ağ geçidini ve ngrok tünelini durdur | `stop_gateway_v2()` |

Alternatif olarak 14. adımda `STOP = True` yapıp yalnızca o hücreyi çalıştırın. **Tümünü çalıştır** öncesinde tekrar `False` yapın.

**Yeniden başlatma** için aynı oturumda 8–12. adımları sırayla çalıştırın. İstemcideki adresi güncelleyin. Sayaçlar sıfırlanır. Yeni bir Colab oturumunda ilk adımdan başlayın.

Servisleri durdurmak Colab oturumunu sonlandırmaz. GPU ile işiniz bittiyse çalışma zamanının bağlantısını kesip silin. Önce saklamak istediğiniz dosyaları indirin.

## Sorun giderme

Portlar doluysa farklı bir oturum seçin. Başlatma hatalarında /content/qwen_gateway_v2 içindeki vllm.log ve gateway.log dosyalarını inceleyin. 128K tek istek için üst sınırdır. Eşzamanlı istekler GPU belleğini paylaşır.
