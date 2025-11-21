#!/usr/bin/env python
import argparse
import os
from pathlib import Path

import whisper


def format_timestamp(seconds: float) -> str:
    """
    0.0 -> '00:00', 65.3 -> '01:05' gibi sade bir timestamp.
    İstersen saatli hale de getirilebilir.
    """
    seconds = int(round(seconds))
    m, s = divmod(seconds, 60)
    h, m = divmod(m, 60)
    if h > 0:
        return f"{h:02d}:{m:02d}:{s:02d}"
    else:
        return f"{m:02d}:{s:02d}"


def write_plain_transcript(segments, out_path: Path):
    """
    Sadece düz metin transcript (timestamp yok, okunması rahat).
    """
    text = " ".join(seg["text"].strip() for seg in segments).strip()
    out_path.write_text(text, encoding="utf-8")
    print(f"[+] Düz transcript kaydedildi: {out_path}")


def write_timestamped_transcript(segments, out_path: Path, min_gap: float = 0.0):
    """
    Timestamp'li transcript.
    Her segment için satır yazıyor:
    [mm:ss] konuşulan cümle

    min_gap > 0 olursa, segmentler arası zaman farkı bu süreden büyükse
    araya boş satır koyarak blok gibi ayırıyor.
    """
    lines = []
    last_end = None

    for seg in segments:
        start = seg["start"]
        end = seg["end"]
        text = seg["text"].strip()

        if last_end is not None and (start - last_end) > min_gap:
            # Biraz uzun boşluk varsa araya boş satır at
            lines.append("")

        ts = format_timestamp(start)
        lines.append(f"[{ts}] {text}")
        last_end = end

    out_path.write_text("\n".join(lines).strip() + "\n", encoding="utf-8")
    print(f"[+] Zaman damgalı transcript kaydedildi: {out_path}")


def write_srt(segments, out_path: Path):
    """
    Basit SRT çıktısı. Zorunlu değil ama elinin altında dursun.
    """
    def format_srt_timestamp(seconds: float) -> str:
        milliseconds = int(round(seconds * 1000))
        s, ms = divmod(milliseconds, 1000)
        m, s = divmod(s, 60)
        h, m = divmod(m, 60)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

    lines = []
    for i, seg in enumerate(segments, start=1):
        start = format_srt_timestamp(seg["start"])
        end = format_srt_timestamp(seg["end"])
        text = seg["text"].strip()

        lines.append(str(i))
        lines.append(f"{start} --> {end}")
        lines.append(text)
        lines.append("")  # Boş satır

    out_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"[+] SRT altyazı kaydedildi: {out_path}")


def main():
    parser = argparse.ArgumentParser(
        description=(
            "Whisper ile ses dosyasını transcribe eder.\n"
            "Hem düz transcript hem de timestamp'li transcript üretir."
        )
    )

    parser.add_argument(
        "audio_path",
        type=str,
        help="Ses dosyasının yolu (mp3, wav, m4a, mp4 vs).",
    )
    parser.add_argument(
        "--model",
        type=str,
        default="medium",
        help=(
            "Whisper model adı: tiny, base, small, medium, large, large-v2, large-v3...\n"
            "GPU'n iyiyse `large-v3` daha doğru sonuç verir."
        ),
    )
    parser.add_argument(
        "--language",
        type=str,
        default=None,
        help="Dil kodu (ör: tr, en). Boş bırakılırsa Whisper otomatik tespit etmeye çalışır.",
    )
    parser.add_argument(
        "--device",
        type=str,
        default=None,
        help="cuda veya cpu. Boş bırakırsan whisper kendisi seçmeye çalışır.",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default=None,
        help="Çıktı klasörü. Boş bırakılırsa ses dosyasının bulunduğu klasöre yazar.",
    )
    parser.add_argument(
        "--no-srt",
        action="store_true",
        help="SRT dosyası oluşturma.",
    )
    parser.add_argument(
        "--min-gap",
        type=float,
        default=0.0,
        help=(
            "Timestamp'li transcriptte segmentler arası bu saniyeden büyük boşluk olursa "
            "araya boş satır koyar (blok gibi görünsün diye). Varsayılan: 0.0 (kapalı)."
        ),
    )

    args = parser.parse_args()

    audio_path = Path(args.audio_path)
    if not audio_path.exists():
        raise FileNotFoundError(f"Ses dosyası bulunamadı: {audio_path}")

    if args.output_dir is None:
        out_dir = audio_path.parent
    else:
        out_dir = Path(args.output_dir)
        out_dir.mkdir(parents=True, exist_ok=True)

    stem = audio_path.stem

    print(f"[+] Model yükleniyor: {args.model}")
    load_kwargs = {}
    if args.device is not None:
        load_kwargs["device"] = args.device

    model = whisper.load_model(args.model, **load_kwargs)

    print(f"[+] Transcription başlıyor: {audio_path}")
    transcribe_kwargs = {
        "verbose": False,
        "word_timestamps": False,  # Gerekirse True yaparsın, ama output çok büyür.
    }
    if args.language is not None:
        transcribe_kwargs["language"] = args.language

    result = model.transcribe(str(audio_path), **transcribe_kwargs)

    segments = result.get("segments", [])
    if not segments:
        print("[-] Segment bulunamadı, transcription başarısız gibi görünüyor.")
        return

    # Çıktı dosya yolları
    plain_path = out_dir / f"{stem}_transcript.txt"
    ts_path = out_dir / f"{stem}_transcript_with_timestamps.txt"
    srt_path = out_dir / f"{stem}.srt"

    # Yazımlar
    write_plain_transcript(segments, plain_path)
    write_timestamped_transcript(segments, ts_path, min_gap=args.min_gap)

    if not args.no_srt:
        write_srt(segments, srt_path)

    print("[+] İşlem bitti.")


if __name__ == "__main__":
    main()

