import os

def setup():
    print("=== Jarvis Setup ===")
    if os.path.exists(".env"):
        with open(".env", "r") as f:
            content = f.read()
            if "your_groq_api_key_here" not in content:
                print(".env sudah terkonfigurasi.")
                return

    api_key = input("Masukkan Groq API Key Anda: ").strip()
    if not api_key:
        print("API Key tidak boleh kosong!")
        return

    with open(".env", "w") as f:
        f.write(f"GROQ_API_KEY={api_key}\n")
        f.write("JARVIS_NAME=Jarvis\n")
        f.write("VOICE_RATE=180\n")
        f.write("VOICE_VOLUME=1.0\n")
    
    print("Setup berhasil! Sekarang Anda bisa menjalankan Jarvis dengan: python main.py")

if __name__ == "__main__":
    setup()
