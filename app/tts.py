import os
import csv
import subprocess
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# =========================
# PELACAK OTOMATIS ESPEAK-NG
# =========================

espeak_base_paths = [
    r"C:\Program Files\eSpeak NG",
    r"C:\Program Files (x86)\eSpeak NG"
]

espeak_dll = None
espeak_exe = None

for path in espeak_base_paths:

    test_dll = os.path.join(
        path,
        "libespeak-ng.dll"
    )

    test_exe = os.path.join(
        path,
        "espeak-ng.exe"
    )

    if os.path.exists(test_dll) and os.path.exists(test_exe):
        espeak_dll = test_dll
        espeak_exe = test_exe
        break

if espeak_dll:

    espeak_dir = os.path.dirname(espeak_dll)

    os.environ["PHONEMIZER_ESPEAK_LIBRARY"] = espeak_dll
    os.environ["PHONEMIZER_ESPEAK_PATH"] = espeak_exe

    os.environ["PATH"] = (
        espeak_dir
        + os.pathsep
        + os.environ.get("PATH", "")
    )

# =========================
# KONFIGURASI COQUI
# =========================

COQUI_DIR = os.path.join(
    BASE_DIR,
    "coqui_utils"
)

COQUI_MODEL_PATH = os.path.join(
    COQUI_DIR,
    "checkpoint_1260000-inference.pth"
)

COQUI_CONFIG_PATH = os.path.join(
    COQUI_DIR,
    "config.json"
)

SPEAKER_NAME = "wibowo"

print("\n===== DEBUG =====")
print("BASE_DIR =", BASE_DIR)
print("COQUI_DIR =", COQUI_DIR)
print("MODEL =", COQUI_MODEL_PATH)
print("MODEL EXISTS =", os.path.exists(COQUI_MODEL_PATH))
print("CONFIG EXISTS =", os.path.exists(COQUI_CONFIG_PATH))
print("=================\n")

# =========================
# TTS FUNCTION
# =========================

def transcribe_text_to_speech(
    text: str,
    output_path: str
):

    if not os.path.exists(COQUI_MODEL_PATH):
        return f"[ERROR] Model tidak ditemukan: {COQUI_MODEL_PATH}"

    if not os.path.exists(COQUI_CONFIG_PATH):
        return f"[ERROR] Config tidak ditemukan: {COQUI_CONFIG_PATH}"

    cmd = [
        sys.executable,
        "-m",
        "TTS.bin.synthesize",

        "--text",
        text,

        "--model_path",
        COQUI_MODEL_PATH,

        "--config_path",
        COQUI_CONFIG_PATH,

        "--speaker_idx",
        SPEAKER_NAME,

        "--out_path",
        output_path
    ]

    try:

        result = subprocess.run(
            cmd,
            check=True,
            capture_output=True,
            text=True,
            env=os.environ.copy(),
            cwd=COQUI_DIR
        )

        return output_path

    except subprocess.CalledProcessError as e:

        print("\n===== STDOUT =====")
        print(e.stdout)

        print("\n===== STDERR =====")
        print(e.stderr)

        return f"[ERROR] Coqui gagal:\n{e.stderr}"

# =========================
# BATCH TTS DARI CSV
# =========================

def batch_tts_from_csv():

    PROJECT_ROOT = os.path.dirname(BASE_DIR)

    CSV_FILE = os.path.join(
        PROJECT_ROOT,
        "final_output.csv"
    )

    OUTPUT_FOLDER = os.path.join(
        PROJECT_ROOT,
        "tts_audio_output"
    )

    os.makedirs(
        OUTPUT_FOLDER,
        exist_ok=True
    )

    if not os.path.exists(CSV_FILE):

        print(
            f"[ERROR] CSV tidak ditemukan:\n{CSV_FILE}"
        )

        return

    with open(
        CSV_FILE,
        mode="r",
        encoding="utf-8"
    ) as csv_file:

        reader = csv.DictReader(csv_file)
        rows = list(reader)

    total = len(rows)

    print("=" * 60)
    print("BATCH TTS")
    print("=" * 60)
    print(f"TOTAL DATA : {total}")

    for index, row in enumerate(
        rows,
        start=1
    ):

        try:

            filename = row.get(
                "filename",
                f"audio_{index}.wav"
            )

            text = row.get(
                "llm_response",
                ""
            )

            if not text.strip():

                print(
                    f"[SKIP] {filename} -> llm_response kosong"
                )

                continue

            output_name = (
                os.path.splitext(filename)[0]
                + "_response.wav"
            )

            output_path = os.path.join(
                OUTPUT_FOLDER,
                output_name
            )

            print("\n" + "-" * 60)
            print(f"[{index}/{total}]")
            print(f"INPUT FILE : {filename}")
            print(f"OUTPUT FILE : {output_name}")

            result = transcribe_text_to_speech(
                text,
                output_path
            )

            if str(result).startswith("[ERROR]"):

                print(result)

            else:

                print(
                    f"[SUCCESS] {output_name}"
                )

        except Exception as e:

            print(
                f"[FAILED] {filename}"
            )

            print(str(e))

    print("\n" + "=" * 60)
    print("SELESAI")
    print("=" * 60)
    print(f"Hasil audio tersimpan di:\n{OUTPUT_FOLDER}")

# =========================
# MAIN
# =========================

if __name__ == "__main__":
    batch_tts_from_csv()