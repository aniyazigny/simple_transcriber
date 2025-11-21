# 🎙️ Whisper Transcription Script

Bu repo, OpenAI Whisper kullanarak **ses dosyalarını yüksek doğrulukla** transcribe eden bir komut satırı aracını içerir.  
Tüm ses dosyalarında çalışır (mp3, wav, m4a, mp4, flac...).  
Ayrıca **timestamp’li transcript**, **düz metin transcript** ve isteğe bağlı **SRT altyazı** üretir.

## 🚀 Özellikler

- Her ses dosyası için kolay kullanım  
- Argümanlı yapı (model seçme, dil seçme, cihaz seçme, çıktı klasörü...)  
- Segment segment **timestamp’li transcript**  
- Opsiyonel **SRT dosyası**  
- Uzun sessizlikleri bloklara ayırmak için `--min-gap`  
- Whisper’ın tüm modelleri desteklenir (`tiny` → `large-v3`)  
- CUDA veya CPU ile çalışabilir  
- Tek dosyalık basit kurulum

---

## 📦 Kurulum

### 1. Ortamı hazırla

```bash
conda activate <senin_env>
```

### 2. Whisper kur

```bash
pip install -U openai-whisper
```

### 3. ffmpeg kurulu değilse (Ubuntu)

```bash
sudo apt-get update
sudo apt-get install ffmpeg
```

---

## 🧩 Kullanım

### Basit kullanım

```bash
python transcribe_whisper.py benim_ses.mp3
```

Üretilen dosyalar:

- `benim_ses_transcript.txt`  
- `benim_ses_transcript_with_timestamps.txt`  
- `benim_ses.srt`

### Büyük model + Türkçe + GPU

```bash
python transcribe_whisper.py kayit.wav --model large-v3 --language tr --device cuda
```

### Çıktıları belirli klasöre yazdırmak

```bash
python transcribe_whisper.py kayit.m4a --output-dir ./transcripts
```

### SRT dosyası istemiyorsan

```bash
python transcribe_whisper.py kayit.wav --no-srt
```

### Uzun sessizlikleri bloklara ayır (ör: 5 saniye)

```bash
python transcribe_whisper.py kayit.mp3 --min-gap 5
```

---

## 🛠 Argümanlar

| Argüman | Açıklama | Varsayılan |
|--------|-----------|------------|
| `audio_path` | Ses dosyasının yolu | — |
| `--model` | whisper modeli | `medium` |
| `--language` | Dil kodu | otomatik |
| `--device` | cuda veya cpu | otomatik |
| `--output-dir` | Çıktı klasörü | dosyanın bulunduğu klasör |
| `--no-srt` | SRT üretme | kapalı |
| `--min-gap` | Sessizlik boşluğu eşiği | `0.0` |

---

## 🧪 Test

```bash
python transcribe_whisper.py test.wav --model small
```

---

## ❓ Sorun yaşarsan

CUDA, ffmpeg, Whisper veya Python ortamıyla ilgili bir hata alırsan komutu ve hata çıktısını gönder — hızlıca çözeriz.
