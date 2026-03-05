import os
import threading
import time
import mimetypes
from neonize.client import NewClient
from neonize.events import MessageEv, ConnectedEv
from neonize.types import MessageServerID
from neonize.utils import build_jid
from neonize.proto.Neonize_pb2 import ChatPresence
from core.ai import GroqAI

class WhatsAppTwin:
    def __init__(self, ai_engine: GroqAI, command_callback=None):
        self.ai = ai_engine
        self.command_callback = command_callback
        self.db_path = "whatsapp_session.db"
        self.client = NewClient(self.db_path)
        self.is_active = False # Digital Twin mode active?
        self.is_running = False # Neonize thread running?
        
        # User defined status/context for the secretary
        self.boss_status = "sedang istirahat" 
        self.additional_context = "Project Aam-AI sudah mencapai 85%."

    def start(self):
        """Start the WhatsApp client in a background thread"""
        if self.is_running:
            return "Sistem Sekretaris WhatsApp sudah berjalan di latar belakang, Pak."
        
        self.is_running = True
        thread = threading.Thread(target=self._run_client, daemon=True)
        thread.start()
        return "Sistem Sekretaris WhatsApp sedang diinisialisasi. Silakan cek terminal jika butuh scan QR Code, Pak."

    def _run_client(self):
        @self.client.event(ConnectedEv)
        def on_connected(client, event):
            print("\n[WA-TWIN] WhatsApp Connected!")

        @self.client.event(MessageEv)
        def on_message(client, message):
            try:
                # 1. SAFELY Get Info
                info = getattr(message, "Info", None) or getattr(message, "info", None)
                if not info:
                    return

                # Get JID Object and IsFromMe
                is_from_me = False
                chat_jid_obj = None
                
                source = getattr(info, "MessageSource", None) or getattr(info, "source", None)
                if source:
                    is_from_me = getattr(source, "IsFromMe", False)
                    chat_jid_obj = getattr(source, "Chat", None)
                else:
                    is_from_me = getattr(info, "IsFromMe", False)
                    chat_jid_obj = getattr(info, "Chat", None)

                if not chat_jid_obj:
                    return

                # 2. Skip if from me
                if is_from_me:
                    return
                
                # Filter out Groups (usually Server is 'g.us') and Status Updates/Broadcasts
                jid_str = str(chat_jid_obj)
                if any(x in jid_str for x in ["g.us", "broadcast", "status"]):
                    return

                # 3. Robust Text Extraction
                text = ""
                m = getattr(message, "Message", None) or getattr(message, "message", None)
                if not m:
                    return

                if hasattr(m, "conversation") and m.conversation:
                    text = m.conversation
                elif hasattr(m, "extendedTextMessage") and m.extendedTextMessage and m.extendedTextMessage.text:
                    text = m.extendedTextMessage.text
                elif hasattr(m, "imageMessage") and m.imageMessage and m.imageMessage.caption:
                    text = m.imageMessage.caption
                elif hasattr(m, "videoMessage") and m.videoMessage and m.videoMessage.caption:
                    text = m.videoMessage.caption
                
                if not text:
                    return

                print(f"[WA-TWIN] Pesan masuk dari {jid_str}: {text}")

                # 4. COMMAND MODE (StartsWith '$')
                if text.strip().startswith("$"):
                    command = text.strip()[1:].strip()
                    print(f"[WA-TWIN] Eksekusi Perintah Remote: {command}")
                    
                    # 4a. HELP COMMAND
                    if command.lower() in ["help", "perintah", "bantuan", "menu"]:
                        help_msg = """*Daftar Perintah J.A.R.V.I.S Remote ($)*:
- *$waktu / $jam*: Cek jam sekarang
- *$tanggal*: Cek kalender
- *$screenshot*: Ambil gambar layar
- *$kirim file [nama]*: Cari & kirim file
- *$buka [aplikasi]*: Jalankan aplikasi
- *$tutup*: Tutup window aktif
- *$tampilkan dashboard*: Cek status sistem
- *$volume naik/turun*: Kontrol suara
- *$bangun*: Bangunkan dari mode tidur
- *$tidur*: Masuk mode standby
- *$status laptop*: Cek baterai
- *$vision*: Analisis tampilan layar

_Gunakan simbol $ di awal setiap perintah._"""
                        self.client.send_message(chat_jid_obj, help_msg)
                        return

                    # Immediate feedback for long tasks
                    if any(k in command.lower() for k in ["cari", "kirim", "screenshot", "screenshoot", "file"]):
                        self.client.send_message(chat_jid_obj, "Siap Pak! Sedang saya proses, mohon tunggu sebentar...")

                    if self.command_callback:
                        # Map to JarvisActions.handle
                        try:
                            res = self.command_callback(command, sender_jid=chat_jid_obj)
                        except TypeError:
                            # Fallback for old signatures
                            res = self.command_callback(command)
                            
                        if not res:
                            # Fallback to AI chat for command execution result
                            res = self.ai.chat(command, context="Remote WhatsApp Command")
                        
                        self.client.send_message(chat_jid_obj, f"Siap Pak! Eksekusi: {command}\n\nJarvis: {res}")
                    return

                # 5. SECRETARY MODE (Starts only if self.is_active)
                if not self.is_active:
                    return

                # AI Generation with Rate Limit Fallback
                prompt = f"""
                Kamu adalah JARVIS, Sekretaris Pribadi Pak Irpan.
                Status Pak Irpan saat ini: {self.boss_status}.
                Informasi Tambahan: {self.additional_context}.
                User chat WA: "{text}"
                
                Tugasmu: Balas chat ini dengan sopan, profesional, dan premium ala Jarvis. 
                Beritahu bahwa Pak Irpan sedang tidak bisa diganggu (karena sedang {self.boss_status}).
                Jawab sesingkat mungkin (max 20 kata). Panggil mereka dengan sebutan sopan.
                """
                
                try:
                    # SAFETY DELAY: 2 seconds wait to avoid bot-like behavior detection
                    time.sleep(2)
                    self.set_typing(chat_jid_obj, True) # Show typing while AI thinks
                    response = self.ai.chat(prompt, context="WhatsApp Personal Secretary Mode")
                    self.set_typing(chat_jid_obj, False)
                except Exception as ai_err:
                    self.set_typing(chat_jid_obj, False)
                    if "429" in str(ai_err):
                        response = f"Mohon maaf, Pak Irpan sedang {self.boss_status}. Saya asistennya, Jarvis. Ada yang bisa saya sampaikan nanti jika beliau sudah luang?"
                    else:
                        response = f"J.A.R.V.I.S: Maaf, ada kendala pada protokol AI saya, namun Pak Irpan sedang {self.boss_status} saat ini."
                
                # Send Reply
                self.client.send_message(chat_jid_obj, response)
                print(f"[WA-TWIN] JARVIS membalas ke {jid_str}: {response}")
                
            except Exception as e:
                import traceback
                print(f"[WA-TWIN ERROR] Detail: {traceback.format_exc()}")

        print("[WA-TWIN] Starting connection...")
        self.client.connect()

    def set_active(self, active: bool, status="sedang istirahat"):
        self.is_active = active
        self.boss_status = status
        if active:
            return f"Protokol Digital Twin diaktifkan. Saya akan membalas pesan WhatsApp Bapak dengan status: {status}."
        else:
            return "Protokol Digital Twin dinonaktifkan. Bapak sekarang memegang kendali penuh WhatsApp kembali."

    def send_message(self, recipient_number: str, text: str):
        """Send a message to a specific number (e.g. 62812...)"""
        if not self.is_running:
            return "Sistem WhatsApp belum aktif. Silakan bilang 'Sambungkan WhatsApp' terlebih dahulu."
        
        try:
            # Proper JID construction for manual sending
            clean_num = recipient_number.replace("+", "").replace(" ", "").replace("-", "")
            if "@" not in clean_num:
                jid_obj = build_jid(f"{clean_num}@s.whatsapp.net")
            else:
                jid_obj = build_jid(clean_num)
                
            self.client.send_message(jid_obj, text)
            return f"Pesan terkirim ke {recipient_number} via Protokol Lokal, Pak."
        except Exception as e:
            return f"Gagal mengirim pesan: {e}"

    def send_image(self, recipient, image_path: str, caption: str = ""):
        """Send an image to a specific number or JID object"""
        if not self.is_running:
            return "Sistem WhatsApp belum aktif."
        
        try:
            # Build JID if it's a string
            if isinstance(recipient, str):
                clean_num = recipient.replace("+", "").replace(" ", "").replace("-", "")
                if "@" not in clean_num:
                    jid_obj = build_jid(f"{clean_num}@s.whatsapp.net")
                else:
                    jid_obj = build_jid(clean_num)
            else:
                jid_obj = recipient # Already a JID object

            with open(image_path, "rb") as f:
                image_data = f.read()

            self.client.send_image(jid_obj, image_data, caption=caption)
            return f"Gambar berhasil dikirim ke {str(recipient)}, Pak."
        except Exception as e:
            return f"Gagal mengirim gambar: {e}"

    def send_document(self, recipient, file_path: str, filename: str = None):
        """Send a document/file to a specific number or JID object"""
        if not self.is_running:
            return "Sistem WhatsApp belum aktif."
        
        try:
            if isinstance(recipient, str):
                clean_num = recipient.replace("+", "").replace(" ", "").replace("-", "")
                if "@" not in clean_num:
                    jid_obj = build_jid(f"{clean_num}@s.whatsapp.net")
                else:
                    jid_obj = build_jid(clean_num)
            else:
                jid_obj = recipient

            if not filename:
                filename = os.path.basename(file_path)

            # Guess mimetype
            mime_type, _ = mimetypes.guess_type(file_path)
            if not mime_type:
                mime_type = "application/octet-stream"

            with open(file_path, "rb") as f:
                file_data = f.read()

            # Small delay to ensure previous messages are cleared
            time.sleep(1)
            
            # send_document signature: JID, data, caption, filename, mimetype
            self.client.send_document(
                jid_obj, 
                file_data, 
                caption=f"Hasil pencarian: {filename}", 
                filename=filename,
                mimetype=mime_type
            )
            return f"File {filename} berhasil dikirim ke {str(recipient)}, Pak."
        except Exception as e:
            return f"Gagal mengirim file: {e}"

    def set_typing(self, recipient, active: bool):
        """Show or hide the 'typing...' indicator"""
        if not self.is_running: return
        
        try:
            if isinstance(recipient, str):
                clean_num = recipient.replace("+", "").replace(" ", "").replace("-", "")
                if "@" not in clean_num:
                    jid_obj = build_jid(f"{clean_num}@s.whatsapp.net")
                else:
                    jid_obj = build_jid(clean_num)
            else:
                jid_obj = recipient
            
            presence = ChatPresence.COMPOSING if active else ChatPresence.PAUSED
            # media=0 is default for typing
            self.client.send_chat_presence(jid_obj, presence, 0)
        except:
            pass
