import os
import csv

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse

from app.stt import transcribe_speech_to_text
from app.llm import generate_response
from app.tts import transcribe_text_to_speech

# =========================
# FASTAPI
# =========================

app = FastAPI()

# =========================
# ROOT
# =========================

@app.get("/")
def root():

    return {
        "message": "Voice Chatbot API is running."
    }

# =========================
# API VOICE CHAT
# =========================

@app.post("/voice-chat")
async def voice_chat(
    file: UploadFile = File(...)
):

    file_bytes = await file.read()

    file_ext = (
        os.path.splitext(file.filename)[-1]
        or ".wav"
    )

    # =========================
    # STT
    # =========================

    transcript = transcribe_speech_to_text(
        file_bytes,
        file_ext
    )

    if transcript.startswith("[ERROR]"):

        raise HTTPException(
            status_code=500,
            detail=transcript
        )

    print("\n[STT]")
    print(transcript)

    # =========================
    # LLM
    # =========================

    response_text = generate_response(
        transcript
    )

    if response_text.startswith("[ERROR]"):

        raise HTTPException(
            status_code=500,
            detail=response_text
        )

    print("\n[LLM]")
    print(response_text)

    # =========================
    # TTS
    # =========================

    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

    output_path = os.path.join(
    BASE_DIR,
    "coqui_utils",
    "response.wav"
)

    audio_path = transcribe_text_to_speech(
        response_text,
        output_path
    )

    if audio_path.startswith("[ERROR]"):

        raise HTTPException(
            status_code=500,
            detail=audio_path
        )

    print("\n[TTS]")
    print(audio_path)

    # CEK FILE ADA ATAU TIDAK
    print("EXISTS =", os.path.exists(audio_path))

    if not os.path.exists(audio_path):
        raise HTTPException(
        status_code=500,
        detail=f"File audio tidak ditemukan: {audio_path}"
    )

    # =========================
    # RETURN AUDIO
    # =========================

    return FileResponse(
        path=audio_path,
        media_type="audio/wav",
        filename="response.wav",
        headers={
            "X-Transcript": transcript,
            "X-LLM-Response": response_text,
            "Access-Control-Expose-Headers":
            "X-Transcript, X-LLM-Response"
        }
    )

# =========================
# BATCH PIPELINE
# =========================

def batch_pipeline():

    AUDIO_FOLDER = "data/corpus/audio"

    CSV_OUTPUT = "final_output.csv"

    AUDIO_RESPONSE_FOLDER = "stt_audio_output"

    os.makedirs(
        AUDIO_RESPONSE_FOLDER,
        exist_ok=True
    )

    audio_files = [
        f for f in os.listdir(AUDIO_FOLDER)
        if f.endswith(".wav")
    ]

    print("=" * 60)
    print("FULL PIPELINE")
    print("=" * 60)

    print(f"TOTAL AUDIO: {len(audio_files)}")

    with open(
        CSV_OUTPUT,
        mode="w",
        newline="",
        encoding="utf-8"
    ) as csv_file:

        writer = csv.writer(csv_file)

        writer.writerow([
            "filename",
            "transcription",
            "llm_response",
            "audio_response_path"
        ])

        for index, filename in enumerate(
            audio_files,
            start=1
        ):

            print(f"\n[{index}/{len(audio_files)}]")
            print(f"Processing: {filename}")

            audio_path = os.path.join(
                AUDIO_FOLDER,
                filename
            )

            try:

                # read audio
                with open(audio_path, "rb") as f:
                    audio_bytes = f.read()

                # STT
                transcript = transcribe_speech_to_text(
                    audio_bytes,
                    ".wav"
                )

                print("\n[STT]")
                print(transcript)

                # LLM
                response_text = generate_response(
                    transcript
                )

                print("\n[LLM]")
                print(response_text)

                # TTS
                output_audio_name = (
                    os.path.splitext(filename)[0]
                    + "_response.wav"
                )

                output_audio_path = os.path.join(
                    AUDIO_RESPONSE_FOLDER,
                    output_audio_name
                )

                audio_result = transcribe_text_to_speech(
                    response_text,
                    output_audio_path
                )

                print("\n[TTS]")
                print(audio_result)

                # SAVE CSV
                writer.writerow([
                    filename,
                    transcript,
                    response_text,
                    output_audio_path
                ])

                print("\n[SUCCESS]")

            except Exception as e:

                print("\n[FAILED]")
                print(str(e))

    print("\nSELESAI")
    print(f"CSV saved at: {CSV_OUTPUT}")

# =========================
# MAIN
# =========================

if __name__ == "__main__":

    batch_pipeline()