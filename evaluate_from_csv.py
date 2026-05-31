import os
import csv
import json

# ============================================================
# KONFIGURASI
# ============================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CSV_INPUT = os.path.join(
    BASE_DIR,
    "final_output.csv"
)

LOG_DIR = os.path.join(
    BASE_DIR,
    "log"
)

os.makedirs(LOG_DIR, exist_ok=True)

EXPERIMENT_JSON = os.path.join(
    LOG_DIR,
    "experiment_results.json"
)

EXPERIMENT_CSV = os.path.join(
    LOG_DIR,
    "experiment_results.csv"
)

REPORT_TXT = os.path.join(
    LOG_DIR,
    "experiment_report.txt"
)

# ============================================================
# MAIN
# ============================================================

def main():

    if not os.path.exists(CSV_INPUT):
        print(f"[ERROR] File tidak ditemukan:")
        print(CSV_INPUT)
        return

    with open(
        CSV_INPUT,
        "r",
        encoding="utf-8"
    ) as f:

        reader = csv.DictReader(f)
        rows = list(reader)

    total_audio = len(rows)

    success_audio = 0
    failed_audio = 0

    transcript_count = 0
    llm_count = 0
    tts_count = 0

    for row in rows:

        transcript = str(
            row.get(
                "transcription",
                ""
            )
        ).strip()

        llm_response = str(
            row.get(
                "llm_response",
                ""
            )
        ).strip()

        audio_path = str(
            row.get(
                "audio_response_path",
                ""
            )
        ).strip()

        has_transcript = len(transcript) > 0
        has_llm = len(llm_response) > 0
        has_tts = len(audio_path) > 0

        if has_transcript:
            transcript_count += 1

        if has_llm:
            llm_count += 1

        if has_tts:
            tts_count += 1

        if (
            has_transcript
            and has_llm
            and has_tts
        ):
            success_audio += 1
        else:
            failed_audio += 1

    success_rate = 0

    if total_audio > 0:
        success_rate = round(
            success_audio / total_audio * 100,
            2
        )

    experiment = {
        "total_audio": total_audio,
        "successful_audio": success_audio,
        "failed_audio": failed_audio,
        "success_rate_percent": success_rate,
        "transcription_generated": transcript_count,
        "llm_response_generated": llm_count,
        "tts_audio_generated": tts_count
    }

    # ========================================================
    # SAVE JSON
    # ========================================================

    with open(
        EXPERIMENT_JSON,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            experiment,
            f,
            indent=4,
            ensure_ascii=False
        )

    # ========================================================
    # SAVE CSV
    # ========================================================

    with open(
        EXPERIMENT_CSV,
        "w",
        newline="",
        encoding="utf-8"
    ) as f:

        writer = csv.writer(f)

        writer.writerow([
            "metric",
            "value"
        ])

        for key, value in experiment.items():

            writer.writerow([
                key,
                value
            ])

    # ========================================================
    # SAVE REPORT TXT
    # ========================================================

    report = f"""
HASIL ANALISIS PIPELINE

Total Audio                : {total_audio}
Audio Berhasil             : {success_audio}
Audio Gagal                : {failed_audio}
Success Rate               : {success_rate} %

STT Transcript Generated   : {transcript_count}
LLM Response Generated     : {llm_count}
TTS Audio Generated        : {tts_count}

CATATAN:
Eksperimen ini dievaluasi berdasarkan file final_output.csv.
Metrik latency STT, LLM, dan TTS tidak tersedia karena
tidak dicatat saat eksperimen awal dijalankan.

Output LLM dapat berbeda apabila pipeline dijalankan ulang
karena model generatif bersifat non-deterministik.
"""

    with open(
        REPORT_TXT,
        "w",
        encoding="utf-8"
    ) as f:

        f.write(report)

    print("=" * 60)
    print("HASIL ANALISIS")
    print("=" * 60)

    print(f"Total Audio      : {total_audio}")
    print(f"Berhasil         : {success_audio}")
    print(f"Gagal            : {failed_audio}")
    print(f"Success Rate     : {success_rate}%")

    print("\nOutput:")
    print(EXPERIMENT_JSON)
    print(EXPERIMENT_CSV)
    print(REPORT_TXT)

    print("=" * 60)

if __name__ == "__main__":
    main()