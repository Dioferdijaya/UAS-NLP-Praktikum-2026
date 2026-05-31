import os
import uuid
import tempfile
import subprocess

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# =========================
# WHISPER CONFIG
# =========================

WHISPER_DIR = os.path.abspath(
    os.path.join(BASE_DIR, "..", "Models", "whisper.cpp")
)

WHISPER_BINARY = os.path.join(
    WHISPER_DIR,
    "build",
    "bin",
    "Release",
    "whisper-cli.exe"
)

WHISPER_MODEL_PATH = os.path.join(
    WHISPER_DIR,
    "ggml-large-v3-turbo.bin"
)

# =========================
# STT FUNCTION
# =========================

def transcribe_speech_to_text(
    file_bytes: bytes,
    file_ext: str = ".wav"
) -> str:

    if not os.path.exists(WHISPER_BINARY):
        return "[ERROR] whisper-cli.exe tidak ditemukan"

    if not os.path.exists(WHISPER_MODEL_PATH):
        return "[ERROR] Model Whisper tidak ditemukan"

    with tempfile.TemporaryDirectory() as tmpdir:

        audio_path = os.path.join(
            tmpdir,
            f"{uuid.uuid4()}{file_ext}"
        )

        result_base = os.path.join(
            tmpdir,
            "transcription"
        )

        result_path = result_base + ".txt"

        # save temp audio
        with open(audio_path, "wb") as f:
            f.write(file_bytes)

        # whisper command
        cmd = [
            WHISPER_BINARY,
            "-m", WHISPER_MODEL_PATH,
            "-f", audio_path,
            "-l", "id",
            "-otxt",
            "-of", result_base
        ]

        try:

            subprocess.run(
                cmd,
                check=True,
                capture_output=True,
                text=True
            )

        except subprocess.CalledProcessError as e:

            return f"[ERROR] {e.stderr}"

        # read txt result
        try:

            with open(
                result_path,
                "r",
                encoding="utf-8"
            ) as result_file:

                return result_file.read().strip()

        except FileNotFoundError:

            return "[ERROR] Transcription file not found"