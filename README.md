# 🤖 ARVIS-AI: Personal Intelligent Assistant
### *Advanced Real-time Virtual Intelligent System*

[![Python Version](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/)
[![AI Model](https://img.shields.io/badge/AI-Groq--Llama%203.3-orange.svg)](https://groq.com/)
[![Status](https://img.shields.io/badge/Status-Active-green.svg)]()

**ARVIS** adalah proyek eksperimental untuk membangun asisten virtual berbasis AI yang terinspirasi dari konsep Jarvis. Proyek ini menggabungkan kekuatan LLM (Large Language Models) dengan kontrol sistem lokal untuk membantu produktivitas, manajemen tugas, dan automasi cerdas.

---

## 💎 Fitur Utama (V5 Edition)

### 🎙️ Core Intelligence & Voice
- **Always Listening Protocol**: ARVIS siap siaga mendengarkan perintah tanpa perlu menekan tombol.
- **Natural Voice**: Menggunakan Edge-TTS (Ardi/Gadis Neural) dengan intonasi yang sangat mirip manusia.
- **Romantic Mode**: Mode khusus dengan suara wanita (Gadis Neural) dan gaya bicara yang lebih personal.

### 🧠 Long-Term Memory & Reminders
- **Persistent Memory**: Menggunakan database SQLite untuk menyimpan data pengingat secara permanen.
- **Prayer & Worship Sync**: Sinkronisasi otomatis jadwal sholat harian (Fajr, Dhuhr, Asr, Maghrib, Isha) dan pengingat Baca Qur'an.
- **Pre-Notification**: Memberikan peringatan suara 15 menit sebelum waktu ibadah dimulai.
- **Custom Reminders**: Setel pengingat apa pun melalui perintah suara natural.

### 👁️ Ocular Vision & Self-Repair
- **Ocular Intelligence**: ARVIS dapat "melihat" layar Anda untuk menganalisis kode, gambar, atau error menggunakan Llama 3.2 Vision.
- **Protocol Sigma**: Jika sistem error, ARVIS akan mendiagnosis diri sendiri dan mengirimkan laporan detail ke asisten pengembang.

### 📱 WhatsApp Orchestration (Remote Control)
- **WhatsApp Twin (Neonize)**: Berfungsi sebagai sekretaris pribadi yang membalas chat orang lain secara otomatis saat Anda sibuk (dengan delay 2s agar aman dari ban).
- **Remote Command ($)**: Kirim perintah ke laptop dari jarak jauh melalui WhatsApp menggunakan prefix `$`.
- **Auto-Connect**: Sistem otomatis terhubung ke WhatsApp saat startup.

### 🖥️ Futuristic GUI & HUD
- **Realistic Eye Tracking**: Widget dengan mata yang berkedip dan melihat sekeliling.
- **Frequency Visualizer**: Animasi spektrum suara saat ARVIS berbicara atau berpikir.
- **Hologram Dashboard**: Tampilan full-screen ala Iron Man (HUD) untuk memonitor CPU, RAM, Network, dan Baterai.

---

## ⌨️ Daftar Perintah Suara (Vocal Commands)

| Kategori | Perintah Contoh | Deskripsi |
|---|---|---|
| **Sistem** | "Buka Notepad", "Tutup jendela ini" | Manajemen aplikasi & jendela Windows |
| **Media** | "Putar lagu Lathi", "Setel Spotify" | Kontrol penuh YouTube & Spotify |
| **Utilitas** | "Screenshot layar", "Cari file tugas.pdf" | Dokumentasi & Pencarian file cerdas |
| **Keamanan** | "Tidur", "Istirahat", "Layar" | Software sleep mode & cek judul aktif |
| **Ibadah** | "Jadwal sholat", "Ingatkan sholat dhuha" | Manajemen jadwal ibadah harian |
| **Volume** | "Volume naik", "Bisu", "Volume 100" | Kontrol audio sistem (langkah 15%) |
| **GUI** | "Pindah ke kiri", "Status laptop" | Kontrol posisi widget & info hardware |

---

## 📲 WhatsApp Remote Command ($)
Gunakan simbol `$` pada chat WhatsApp untuk mengontrol laptop dari jarak jauh:
- **`$help`**: Menampilkan menu bantuan remote.
- **`$screenshot`**: Mengambil screenshot dan mengirimkannya balik ke WA Anda.
- **`$kirim file [kata kunci]`**: Mencari file di laptop dan mengirimkannya via WA.
- **`$bangun`**: Membangunkan ARVIS yang sedang dalam mode tidur (Sleep Mode).
- **`$vision`**: Memerintahkan ARVIS menganalisis layar saat ini & mengirim hasilnya.
- **`$status laptop`**: Mengecek sisa baterai & status pengisian daya.
- **`$cuaca`**: Mendapatkan laporan cuaca real-time & saran aktivitas.

---

## 🚀 Cara Instalasi & Menjalankan

1. **Persiapan Lingkungan**:
   ```bash
   pip install -r requirements.txt
   ```
2. **Konfigurasi**:
   Pastikan file `.env` sudah berisi token yang diperlukan:
   - `GROQ_API_KEY`
   - `FONNTE_TOKEN` (Untuk remote notifications)
3. **Menjalankan Sistem**:
   ```bash
   python main.py
   ```
4. **Startup Otomatis**:
   Katakan *"ARVIS, startup"* atau *"Otomatis jalan"* untuk menanamkan ARVIS ke Windows Registry (berjalan otomatis saat laptop nyala).

---

## 🛡️ Keamanan & Performa
- **Anti-Ban Protocol**: Delay 2 detik pada balasan otomatis sekretaris untuk menjaga akun WA tetap aman.
- **Lightweight Loop**: Pengecekan memori/reminder hanya dilakukan per menit, sehingga hemat CPU.
- **Software Sleep**: Tidak menggunakan hibernasi Windows asli, sehingga aplikasi lain tetap bisa berjalan di background.

---
*Developed for Project Aam-AI. Optimized for Indonesian users.*
