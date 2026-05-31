🗣️ Voice-Activated Chatbot: STT, Gemini LLM, & TTS
Sistem ini adalah proyek chatbot interaktif yang memungkinkan komunikasi dua arah menggunakan suara melalui antarmuka web. Alur kerja aplikasi ini dimulai dengan mengonversi ucapan pengguna menjadi teks (Speech-to-Text), memproses teks tersebut untuk menghasilkan balasan cerdas (Google Gemini API), dan akhirnya mensintesis teks balasan kembali menjadi audio (Text-to-Speech).

✨ Sorotan Fitur
Pengenalan Suara (STT): Diimplementasikan menggunakan whisper.cpp dari OpenAI untuk transkripsi audio yang efisien.

Pemrosesan Bahasa (LLM): Ditenagai oleh Google Gemini API guna merancang respons natural berbahasa Indonesia.

Sintesis Suara (TTS): Menggunakan model Coqui TTS (versi Indonesia) untuk menghasilkan output suara yang luwes.

Antarmuka Pengguna: Dibangun dengan kerangka kerja Gradio guna memfasilitasi pengujian langsung dari browser web.

📂 Arsitektur Direktori
Plaintext
voice_chatbot_project/
├── app/
│   ├── main.py         # Routing dan endpoint utama FastAPI
│   ├── llm.py          # Modul penghubung Google Gemini API
│   ├── stt.py          # Pemrosesan STT via whisper.cpp
│   ├── tts.py          # Pemrosesan TTS via Coqui
│   ├── coqui_utils/    # Konfigurasi & model Coqui TTS
│   └── whisper.cpp/    # Hasil clone repositori whisper.cpp
├── gradio_app/
│   └── app.py          # UI Interaktif Gradio
├── .env                # Variabel lingkungan (API Key Gemini)
├── requirements.txt    # Kumpulan dependensi Python
└── ...
📌 Catatan Teknis & Konfigurasi
Format Audio: Seluruh pemrosesan input dan output audio difokuskan pada format .wav.

Konversi Fonetik: Untuk akurasi pelafalan TTS, teks output dari Gemini perlu dikonversi menjadi format fonetik (contoh: dəˈnɡan).

Rekomendasi Model: * STT: Sangat disarankan untuk memuat model ggml-large-v3-turbo.

TTS: Gunakan profil speaker wibowo pada model Coqui v1.2.

🎓 Konteks Akademik
Repositori ini dikembangkan sebagai bentuk pemenuhan tugas Ujian Akhir Semester (UAS) mata kuliah Pemrosesan Bahasa Alami (Semester Genap 2024/2025) di program studi Informatika, Universitas Syiah Kuala.

Dikembangkan oleh: Dio Ferdi Jaya