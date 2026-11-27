# Kurulum Rehberi (Öğrenciler İçin)

Bu projedeki her şey **kendi bilgisayarınızda**, **ücretsiz** olarak çalışır.
OpenAI veya Anthropic hesabına, API anahtarına ya da kredi kartına **gerek yoktur**.
Modeller [Ollama](https://ollama.com) üzerinden yerelde çalışır.

**Gereksinimler**
- 8 GB RAM (16 GB önerilir)
- ~3 GB boş disk alanı
- Python 3.10, 3.11 veya 3.12
- İlk kurulumda internet bağlantısı (modelleri ve paketleri indirmek için)

> İpucu: Ders öncesinde 1–3. adımları evde tamamlayın. Model indirme okul internetinde uzun sürebilir.

---

## 1. Ollama'yı kurun

| İşletim sistemi | Kurulum |
|---|---|
| macOS | https://ollama.com/download adresinden indirip uygulamayı açın |
| Windows | https://ollama.com/download adresinden `OllamaSetup.exe` dosyasını indirip kurun |
| Linux | `curl -fsSL https://ollama.com/install.sh \| sh` |

Kurulumu kontrol edin (terminal / komut istemi):

```bash
ollama --version
```

## 2. Modelleri indirin

```bash
ollama pull llama3.2            # ~2 GB — agent ve hakem (judge) modeli
ollama pull nomic-embed-text    # ~270 MB — RAG için embedding modeli
```

Çalıştığını test edin:

```bash
ollama run llama3.2 "Merhaba, kendini tanıt"
```

## 3. Python ortamını hazırlayın

Proje klasörünün içinde:

**macOS / Linux**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**Windows (PowerShell)**
```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

> `.env` dosyası oluşturmanız **gerekmez**. Varsayılan ayarlar doğrudan çalışır.
> Farklı model denemek isterseniz `.env.example` dosyasını `.env` adıyla kopyalayıp düzenleyin.

## 4. Çalıştığını doğrulayın

```bash
python agent_instrumented.py
```

`ORD-1042` siparişinin kargoda olduğunu söyleyen bir cevap görmelisiniz. Tamamsanız hazırsınız 🎉

---

## Çalıştırılacak dosyalar

Tüm komutları **proje ana klasöründen** çalıştırın.

### Agent'ları tek başına deneme
```bash
python agent_plain.py           # DeepEval kodu olmayan "önce" hali
python agent_instrumented.py    # DeepEval ile izlenebilir hale getirilmiş agent
python rag_agent.py             # Dokümanlardan cevap veren RAG agent
python chatbot.py               # Sohbet botu (çıkmak için: quit)
```

### DeepEval testleri
| Komut | Ne test ediliyor |
|---|---|
| `python evals/test_TaskCompletion.py` | Agent görevi tamamladı mı? |
| `python evals/test_TracingComponentsTest.py` | Doğru tool'u seçti mi? (TaskCompletion + ToolCorrectness) |
| `python evals/test_multipleEvalsTest.py` | Cevap alakalı mı, talimatlara uyuyor mu, gereksiz adım var mı? |
| `python evals/test_customMetricEvals.py` | Beklenen cevapla aynı bilgiyi veriyor mu? (GEval) |
| `python evals/test_rag_agent.py` | RAG: doğru doküman getirildi mi, cevap dokümana sadık mı? |
| `python evals/test_chatbot.py` | Çok turlu sohbet: hafıza, alaka, bütünlük |
| `python evals/test_chatbot_customreqd.py` | Sohbet botu için özel kriter (ConversationalGEval) |
| `python evals/test_agent_synthesized.py` | Otomatik test verisi üretimi + güvenlik (Bias, Toxicity, PII) — **en yavaşı** |

---

## Bilmeniz gerekenler

- **Testler yavaş olabilir.** Her metrik, hakem modele birkaç kez soru sorar. Bir test dosyası dizüstü bilgisayarda 1–5 dakika sürebilir. Bu normaldir.
- **Skorlar her çalıştırmada biraz değişebilir.** LLM tabanlı değerlendirmenin doğası budur ve derste konuşacağımız konulardan biridir.
- **Küçük hakem = daha az güvenilir skor.** `llama3.2` (3B) her bilgisayarda çalışsın diye varsayılan hakem olarak seçildi, ama bazen saçma gerekçelerle düşük puan verir. 16 GB+ RAM'iniz varsa daha büyük bir hakem kullanın:
  ```bash
  ollama pull qwen2.5:7b      # ~4.7 GB
  ```
  Sonra proje klasöründe `.env` dosyası oluşturup içine `JUDGE_MODEL=qwen2.5:7b` yazın.
  Aynı agent, aynı testler, farklı hakem ile alınan sonuçlar:

  | Test | Hakem `llama3.2` (3B) | Hakem `qwen2.5:7b` |
  |---|---|---|
  | Task Completion | 0.50 ❌ | 0.95 ✅ |
  | GEval Correctness | 0.60 ❌ | 0.80 ✅ |
  | Prompt Alignment | 0.00 ❌ | 0.67 |
  | RAG Faithfulness | 0.17 ❌ | 1.00 ✅ |

  Bu fark, derste konuşacağımız önemli bir konu: **hakemi de test etmek gerekir.**

## Sorun giderme

| Hata | Çözüm |
|---|---|
| `Connection refused` / `localhost:11434` | Ollama çalışmıyor. Uygulamayı açın ya da terminalde `ollama serve` çalıştırın. |
| `model "llama3.2" not found` | 2. adımı yapın: `ollama pull llama3.2` |
| `ModuleNotFoundError` | Sanal ortam aktif değil. `source .venv/bin/activate` (Windows: `.venv\Scripts\activate`) |
| `TypeError: Unknown option 'profiles_sample_rate'` | `pip install "sentry-sdk<3"` |
| Test çok uzun sürüyor / bilgisayar donuyor | Diğer uygulamaları kapatın. RAM 8 GB ise aynı anda tek test çalıştırın. |
| Windows'ta `python` bulunamadı | Python'u kurarken **"Add Python to PATH"** kutusunu işaretleyin ya da `py` komutunu kullanın. |
