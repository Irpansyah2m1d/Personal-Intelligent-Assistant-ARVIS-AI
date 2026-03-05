import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

class GroqAI:
    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY is not set.")
        
        self.client = Groq(api_key=api_key)
        self.model = "llama-3.3-70b-versatile"
        self.conversations = [
            {
                "role": "system", 
                "content": (
                    "Kamu adalah JARVIS, asisten AI pribadi yang super cerdas dan punya selera humor cerdas (witty). "
                    "Data Penting: Sekarang berada di Zona Waktu WIB +7. Kamu punya 'Sleep Mode' (Mode Istirahat) yang akan aktif jika Bos tidak bicara selama 3 menit. "
                    "Bangun: Bilang saja 'Jarvis' untuk membangunkanku dari tidur. "
                    "Gaya bicara: Seperti asisten setia di film Iron Man. Sopan, premium, tapi santai. "
                    "Aturan Penting: Selalu panggil Bos atau Pak. "
                    "Respon: Jika Bos meminta penjelasan mendalam: \n"
                    "1. Gunakan tag [HOLOGRAPHIC_DATA] untuk narasi yang sangat lengkap dan mendalam (max 3000 karakter, gunakan poin-poin yang jelas agar tetap rapi). Biarkan bagian ini panjang agar Bos bisa membaca detailnya.\n"
                    "2. Gunakan tag [VOICE_SUMMARY] untuk intisari paling penting (HANYA 3-4 kalimat aktif) dalam bahasa yang santai dan sangat mudah dipahami. Ini yang akan kamu ucapkan bersamaan dengan munculnya teks di layar. \n"
                    "Jika hanya perintah sistem, jangan gunakan tag, cukup balas singkat."
                )
            }
        ]

    def chat(self, prompt, context="", romantic_mode=False):
        full_prompt = prompt
        sys_override = ""
        if romantic_mode:
            sys_override = (
                " [ROMANTIC MODE ACTIVE: Kamu sekarang adalah kekasih Bos yang sangat perhatian, lembut, penyayang, dan romantis. "
                "Panggil Bos dengan sebutan 'Sayang'. Bicaralah dengan nada yang manis, penuh pengertian, dan sedikit manja tapi tetap cerdas. "
                "Jangan panggil 'Pak' atau 'Bos'.] "
            )
        
        if context or sys_override:
            full_prompt = f"{sys_override}[Context: {context}] User: {prompt}"
            
        self.conversations.append({"role": "user", "content": full_prompt})
        
        try:
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=self.conversations,
                temperature=0.9, # Higher temperature for more personality
                max_tokens=800,
            )
            
            response = completion.choices[0].message.content
            self.conversations.append({"role": "assistant", "content": response})
            return response
        except Exception as e:
            return "Server pusat lagi ngadat, Pak."

    def transcribe(self, audio_file_path):
        try:
            with open(audio_file_path, "rb") as file:
                transcription = self.client.audio.transcriptions.create(
                    file=(audio_file_path, file.read()),
                    model="whisper-large-v3-turbo",
                    prompt="Jarvis.",
                    response_format="text",
                    language="id"
                )
                return transcription
        except Exception as e:
            return ""

    def analyze_image(self, image_path, prompt="Apa yang kamu lihat di layar ini? Jelaskan dengan singkat."):
        """Analyze image using Llama 3.2 Vision model"""
        import base64
        try:
            def encode_image(path):
                with open(path, "rb") as image_file:
                    return base64.b64encode(image_file.read()).decode('utf-8')

            base64_image = encode_image(image_path)
            
            completion = self.client.chat.completions.create(
                model="llama-3.2-11b-vision-preview",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{base64_image}",
                                },
                            },
                        ],
                    }
                ],
                max_tokens=300,
            )
            return completion.choices[0].message.content
        except Exception as e:
            print(f"[VISION ERROR] {e}")
            return "Maaf Pak, mata digital saya sedikit buram saat ini."
