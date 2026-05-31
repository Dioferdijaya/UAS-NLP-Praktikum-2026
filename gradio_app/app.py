import os
import tempfile
import requests
import gradio as gr
import scipy.io.wavfile
import numpy as np

def voice_chat(audio):
    if audio is None:
        return (
            None,
            "❌ Tidak ada audio yang direkam.",
            "",
            "Menunggu input...",
            "-"
        )

    sr, audio_data = audio

    duration = round(len(audio_data) / sr, 2)

    status = "🎤 Audio diterima\n"

    # Simpan audio sementara
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmpfile:
        scipy.io.wavfile.write(tmpfile.name, sr, audio_data)
        audio_path = tmpfile.name

    try:
        status += "📝 Mengirim ke Whisper STT...\n"

        with open(audio_path, "rb") as f:
            files = {
                "file": (
                    "voice.wav",
                    f,
                    "audio/wav"
                )
            }

            response = requests.post(
                "http://localhost:8000/voice-chat",
                files=files,
                timeout=180
            )

    except requests.exceptions.ConnectionError:
        return (
            None,
            "[ERROR] Backend FastAPI belum berjalan.",
            "",
            "❌ Gagal koneksi ke backend",
            "-"
        )

    except requests.exceptions.Timeout:
        return (
            None,
            "[ERROR] Request timeout.",
            "",
            "❌ Timeout",
            "-"
        )

    if response.status_code == 200:

        transcript = response.headers.get(
            "X-Transcript",
            "-"
        )

        llm_response = response.headers.get(
            "X-LLM-Response",
            "-"
        )

        status += "✅ Whisper selesai\n"
        status += "✅ Gemini selesai\n"
        status += "✅ Coqui TTS selesai"

        output_audio_path = os.path.join(
            tempfile.gettempdir(),
            "tts_output.wav"
        )

        with open(output_audio_path, "wb") as f:
            f.write(response.content)

        audio_info = (
            f"Sample Rate : {sr} Hz\n"
            f"Durasi Audio : {duration} detik"
        )

        return (
            output_audio_path,
            transcript,
            llm_response,
            status,
            audio_info
        )

    else:
        try:
            detail = response.json().get(
                "detail",
                "Unknown Error"
            )
        except:
            detail = "Unknown Error"

        return (
            None,
            f"[ERROR] {detail}",
            "",
            "❌ Pipeline gagal",
            "-"
        )


with gr.Blocks(
    title="Voice Chatbot Code-Switching"
) as demo:

    gr.Markdown(
        """
# 🎙️ Voice Chatbot Code-Switching

Mendukung:
- 🇮🇩 Bahasa Indonesia
- 🇺🇸 English
- 🇸🇦 العربية

### Pipeline Sistem

🎤 Audio Input → 📝 Whisper STT → 🤖 Gemini LLM → 🔊 Coqui TTS
"""
    )

    with gr.Row():

        with gr.Column(scale=1):

            audio_input = gr.Audio(
                sources=["microphone"],
                type="numpy",
                label="🎤 Rekam Pertanyaan"
            )

            submit_btn = gr.Button(
                "🚀 Submit",
                variant="primary"
            )

            audio_info = gr.Textbox(
                label="📊 Informasi Audio",
                interactive=False,
                lines=2
            )

            status_box = gr.Textbox(
                label="⚙️ Status Pipeline",
                interactive=False,
                lines=5
            )

        with gr.Column(scale=1):

            audio_output = gr.Audio(
                type="filepath",
                label="🔊 Balasan Suara dari Asisten"
            )

    with gr.Accordion(
        "🔍 Detail Hasil Pipeline",
        open=True
    ):

        transcript_box = gr.Textbox(
            label="📝 Hasil Whisper STT",
            lines=4,
            interactive=False
        )

        llm_box = gr.Textbox(
            label="🤖 Respons Gemini LLM",
            lines=6,
            interactive=False
        )

    submit_btn.click(
        fn=voice_chat,
        inputs=audio_input,
        outputs=[
            audio_output,
            transcript_box,
            llm_box,
            status_box,
            audio_info
        ]
    )

    gr.Markdown(
        """
---
🎤 Audio → 📝 Whisper STT → 🤖 Gemini LLM → 🔊 Coqui TTS
"""
    )

if __name__ == "__main__":
    demo.launch(
        server_name="127.0.0.1",
        server_port=7860
    )