from core.whatsapp_twin import WhatsAppTwin
from core.memory import ReminderManager
import os
import webbrowser
import datetime
import subprocess
import pywhatkit
import time
import pygetwindow as gw
import pyautogui
import ctypes
import winreg
import screen_brightness_control as sbc
import win32api
import win32con
import pythoncom
import random
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

class JarvisActions:
    def __init__(self, ai_engine=None, ui_instance=None, tts_instance=None, app_instance=None):
        self.ai = ai_engine
        self.ui = ui_instance
        self.tts = tts_instance
        self.app = app_instance
        self.state = "IDLE" 
        self.wa_contact = None
        self.wa_msg = None
        self.romantic_mode = False
        self.last_query = None # Context memory for search
        self.last_action = None # Context memory for action type
        self.last_wa_id = None # Remote control tracker
        self.wa_twin = WhatsAppTwin(self.ai, command_callback=self.handle)
        self.is_remote_active = False
        self.wa_file_cache = {} # Store search results per sender {jid: [file1, file2]}
        self.memory = ReminderManager()
        
        # Fonnte Config
        self.fonnte_token = os.getenv("FONNTE_TOKEN")
        self.contacts = {
            "mr abri": "6285378152883", 
            "mr a": "6285378152883",
            "abri": "6285378152883",
            "irpansyah": "6282281488763", 
            "saya sendiri": "6282281488763",
            "boss": "6282281488763",
            "nisa": "6281398476750",
            "Aam" : "6287770984334"
        }

        # System State preservation
        try:
            # Save original wallpaper
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Control Panel\Desktop')
            self.original_wallpaper, _ = winreg.QueryValueEx(key, 'Wallpaper')
            
            # Save original brightness
            self.original_brightness = sbc.get_brightness()[0]
        except:
            self.original_wallpaper = None
            self.original_brightness = 50

        # Map app keywords to title patterns and launch info
        self.app_config = {
            "notepad": {"title": "Notepad", "exec": "notepad.exe"},
            "kalkulator": {"title": "Calc", "exec": "calc.exe"},
            "chrome": {"title": "Chrome", "action": lambda: self.open_app("chrome")},
            "spotify": {"title": "Spotify", "exec": "spotify.exe", "path": f"{os.getenv('LOCALAPPDATA')}\\Microsoft\\WindowsApps\\Spotify.exe"},
            "whatsapp": {"title": "WhatsApp", "action": self.open_whatsapp},
            "wa": {"title": "WhatsApp", "action": self.open_whatsapp},
            "explorer": {"title": "File Explorer", "exec": "explorer.exe"},
            "berkas": {"title": "File Explorer", "exec": "explorer.exe"},
        }

        self.commands = {
            "waktu": self.get_time,
            "jam": self.get_time,
            "tanggal": self.get_date,
            "chrome": self.handle_chrome_search,
            "cari": self.handle_chrome_search,
            "youtube": self.handle_youtube_search,
            "putar": self.handle_youtube_search,
            "setel": self.handle_youtube_search,
            "spotify": self.handle_spotify,
            "hentikan": lambda: pyautogui.press("playpause"),
            "jeda": lambda: pyautogui.press("playpause"),
            "lanjut": lambda: pyautogui.press("playpause"),
            "berikutnya": lambda: pyautogui.press("nexttrack"),
            "sebelumnya": lambda: pyautogui.press("prevtrack"),
            "kita bot": self.start_kita_bot,
            "pakai bot": self.start_kita_bot,
            "kirim pesan": self.start_wa_flow,
            "tutup": self.close_window,
            "beralih": self.switch_window,
            "layar": self.get_active_window,
            "screenshot": self.take_screenshot,
            "screenshoot": self.take_screenshot,
            "tulis": self.handle_typing,
            "ketik": self.handle_typing,
            "tekan": self.handle_key_press,
            "scroll": self.handle_scroll,
            "baca layar": self.handle_screen_context,
            "lihat layar": self.handle_screen_context,
            "minimize": self.minimize_all_windows,
            "rapikan": self.minimize_all_windows,
            "keluar": lambda: "EXIT_SIGNAL",
            "volume naik": lambda: self.adjust_volume("up"),
            "volume turun": lambda: self.adjust_volume("down"),
            "volume bisu": lambda: self.adjust_volume("mute"),
            "mutes": lambda: self.adjust_volume("mute"),
            "matikan mode romantis": self.toggle_romantic_mode,
            "mode awal": lambda: self.toggle_romantic_mode("mati"),
            "kembali ke awal": lambda: self.toggle_romantic_mode("mati"),
            "wallpaper random": self.change_random_wallpaper,
            "ganti background": self.change_random_wallpaper,
            "tengah": lambda: self.ui.move_to_center(),
            "kiri": lambda: self.ui.move_to_side("left"),
            "kanan": lambda: self.ui.move_to_side("right"),
            "atas": lambda: self.ui.move_to_side("top"),
            "status laptop": self.get_battery_status,
            "dashboard": self.ui.toggle_dashboard,
            "tampilkan dashboard": self.ui.toggle_dashboard,
            "tutup dashboard": self.ui.toggle_dashboard,
            "hologram": self.ui.toggle_dashboard,
            "matikan laptop": self.handle_shutdown_logic,
            "matikan pc": self.handle_shutdown_logic,
            "restart laptop": self.system_restart,
            "mode mini": lambda: self.ui.toggle_mini_mode(True) if self.ui else "Gagal mengaktifkan mode mini.",
            "mode normal": lambda: self.ui.toggle_mini_mode(False) if self.ui else "Gagal mengaktifkan mode normal.",
            "tampilkan jarvis": lambda: self.ui.toggle_mini_mode(False) if self.ui else "Gagal menampilkan Jarvis.",
            "sembunyikan jarvis": lambda: self.ui.toggle_mini_mode(True) if self.ui else "Gagal menyembunyikan Jarvis.",
            "vision": self.ocular_vision,
            "analisis layar": self.ocular_vision,
            "lihat monitor": self.ocular_vision,
            "perbaiki sistem": lambda: self.initiate_self_repair("Cek status sistem secara menyeluruh"),
            "sambungkan whatsapp": self.handle_wa_twin_start,
            "konek wa": self.handle_wa_twin_start,
            "connect wa": self.handle_wa_twin_start,
            "konek whatsapp": self.handle_wa_twin_start,
            "connect whatsapp": self.handle_wa_twin_start,
            "hubungkan wa": self.handle_wa_twin_start,
            "aktifkan sekretaris": lambda: self.handle_wa_twin_toggle(True),
            "nyalakan sekretaris": lambda: self.handle_wa_twin_toggle(True),
            "aktifkan sekretaris wa": lambda: self.handle_wa_twin_toggle(True),
            "matikan sekretaris": lambda: self.handle_wa_twin_toggle(False),
            "nonaktifkan sekretaris": lambda: self.handle_wa_twin_toggle(False),
            "startup": self.set_persistence_protocol,
            "otomatis jalan": self.set_persistence_protocol,
            "tertanam": self.set_persistence_protocol,
            "tidur": self.hibernate_systems,
            "istirahat": self.hibernate_systems,
            "hibernasi": self.hibernate_systems,
            "kirim file": self.handle_send_file,
            "cari file": self.handle_send_file,
            "ingatkan": self.handle_reminder,
            "pengingat": self.handle_reminder,
            "jadwal sholat": self.sync_prayer_times,
            "bangun": self.wake_up_protocol,
            "bangunkan": self.wake_up_protocol,
            "halo jarvis": self.wake_up_protocol,
            "cuaca": self.get_weather_report,
            "kondisi hari ini": self.get_weather_report,
            "ramalan cuaca": self.get_weather_report,
            "daftar perintah": lambda: self.app.show_vocal_help() if self.app else "Sistem UI belum siap.",
            "bantuan": lambda: self.app.show_vocal_help() if self.app else "Sistem UI belum siap.",
            "help": lambda: self.app.show_vocal_help() if self.app else "Sistem UI belum siap.",
            "tutup daftar perintah": lambda: self.app.show_vocal_help() if self.app else "Sistem UI belum siap.",
            "tutup bantuan": lambda: self.app.show_vocal_help() if self.app else "Sistem UI belum siap.",
            "tutup dashboard": lambda: self.ui.toggle_dashboard() if self.ui else "Dashboard tidak aktif.",
            "tutup hologram": lambda: self.close_all_holograms(),
        }

    def handle_state_with_ai(self, text):
        """Use AI to understand intent when in a specific state (WA Flow, etc.)"""
        raw_lower = text.lower()
        
        # 0. Manual Keywords (Fast cancellation)
        if any(k in raw_lower for k in ["batal", "tidak jadi", "ngga jadi", "ga jadi", "stop", "reset"]):
            self.state = "IDLE"
            return "Siap Pak, semua proses KITA BOT dibatalkan. Ada lagi yang lain?"

        prompt = f"""
        User is in state: {self.state}
        Target Contact: {self.wa_contact}, Current Message: {self.wa_msg}
        User said: "{text}"
        
        Intent Check:
        - Jika user ingin membatalkan (batal, stop, lupakan, gausah), return INTENT: CANCEL
        - Jika user ingin konfirmasi (ya, kirim, oke, sip, ok, gas), return INTENT: CONFIRM
        - Jika user ingin ralat isi pesan, return INTENT: EDIT_MESSAGE | VALUE: [isi pesan baru]
        - Jika user ingin ganti tujuan (sebut nama orang baru, misal 'kirim ke X saja'), return INTENT: EDIT_CONTACT | VALUE: [nama orang]
        - Jika user memberikan perintah BARU sama sekali (buka chrome, cari di google, matikan laptop), return INTENT: NEW_COMMAND
        
        Respond ONLY in format: INTENT: [Name] | VALUE: [Data or NONE]
        """
        try:
            ai_res = self.ai.chat(prompt).strip() # DON'T UPPER ALL HERE to keep message casing
            intent = ai_res.split("|")[0].replace("INTENT:", "").strip().upper() if "|" in ai_res else "NONE"
            value = ai_res.split("|")[1].replace("VALUE:", "").strip() if "|" in ai_res else "NONE"
            
            if "CANCEL" in intent:
                self.state = "IDLE"
                return "Siap Pak, sudah saya batalkan. Beres!"
            
            if "NEW_COMMAND" in intent:
                # Extra protection: only break flow if it's REALLY a command, 
                # not just saying "buka" (could be "berbuka")
                strong_commands = ["buka", "tutup", "cari", "putar", "setel", "jalankan", "matikan"]
                # Only break if it starts with these or is a clear short command
                is_clear_command = any(raw_lower.startswith(k) for k in strong_commands) or len(words) < 4
                
                if is_clear_command:
                    self.state = "IDLE"
                    return self.handle(text)

            # --- Contact Handling (Edit or Initial) ---
            if "EDIT_CONTACT" in intent or self.state in ["FONNTE_WAIT_NAME", "WA_WAIT_NAME", "FONNTE_WAIT_CONTACT", "WA_WAIT_CONTACT"]:
                name = self.find_contact(value if value != "NONE" else text)
                if name:
                    self.wa_contact = name
                    self.state = "FONNTE_WAIT_MSG"
                    return f"Siap Pak, target dialihkan ke {name}. Apa isi pesannya?"
                elif "EDIT_CONTACT" in intent:
                    # If AI thought it was an edit but find_contact failed
                    return f"Maaf Pak, kontak '{value if value != 'NONE' else text}' tidak terdaftar. Tetap ke {self.wa_contact} atau siapa?"

            # --- State Specific Logic ---
            if self.state == "FONNTE_CONFIRM":
                if "CONFIRM" in intent:
                    res = self.send_fonnte(self.wa_contact, self.wa_msg)
                    self.state = "IDLE"
                    return res
                if "EDIT_MESSAGE" in intent:
                    self.wa_msg = value if value != "NONE" else text
                    return f"Pesan diperbarui: '{self.wa_msg}'. Sudah oke Pak?"

            if self.state == "FONNTE_WAIT_MSG":
                # In this state, if it's not a clear command/edit_contact, it IS the message
                # PRO-TIP: We trust the AI more here to avoid looping on contact names
                if intent in ["NONE", "EDIT_MESSAGE", "EDIT_CONTACT"]:
                    # If AI thought it was an edit_contact but it was just a name in the sentence, 
                    # check if the user actually used an 'action' word like 'kirim ke' or 'ganti ke'
                    if intent == "EDIT_CONTACT" and not any(k in raw_lower for k in ["ganti", "pindah", "alihkan", "ke ", "sama "]):
                        # Just treat as message
                        pass
                    else:
                        self.wa_msg = value if value != "NONE" else text
                        self.state = "FONNTE_CONFIRM"
                        return f"Pesan dicatat: '{self.wa_msg}'. Sudah oke untuk {self.wa_contact}?"
                
                self.wa_msg = text
                self.state = "FONNTE_CONFIRM"
                return f"Pesan dicatat: '{self.wa_msg}'. Sudah oke untuk {self.wa_contact}?"

            # FALLBACK: If we are here, Jarvis didn't understand the "State" intent.
            # Let's see if it's a general command like "Buka Chrome" or "Putar Lagu"
            # we use skip_state=True to avoid recursion, and we skip WhatsApp triggers 
            # to avoid 'muter-muter' (re-starting flow while in flow)
            fallback_res = self.handle(text, skip_state=True)
            if fallback_res and "KITA BOT" not in fallback_res:
                self.state = "IDLE" # Break flow if a new command matches
                return fallback_res
                    
            return "Maaf Pak, saya kurang mengerti instruksinya. Mau dilanjut atau dibatalkan saja?"
        except:
            self.state = "IDLE"
            return "Koneksi terganggu. Saya reset ke mode standby ya Pak."

    def get_ai_query(self, text, intent="youtube"):
        """Use AI to extract the clean search query from natural speech"""
        prompt = f"Ekstrak judul lagu atau video atau kata kunci pencarian dari kalimat ini: '{text}'. Berikan HANYA hasil ekstraknya saja tanpa kata lain. Jika tidak ada, berikan 'NONE'."
        try:
            res = self.ai.chat(prompt).strip().replace('"', '').replace("'", "")
            return None if "NONE" in res.upper() else res
        except: return None

    def handle(self, text, skip_state=False, sender_jid=None):
        raw_text = text.lower().strip()
        clean_text = "".join([c for c in raw_text if c not in '.,!?'])
        words = clean_text.split()
        
        # 0. FILE SELECTION CHECK (If user sends just a number after a search)
        if sender_jid and len(words) == 1 and words[0].isdigit():
            idx = int(words[0])
            cache = self.wa_file_cache.get(str(sender_jid))
            if cache and 1 <= idx <= len(cache):
                file_path = cache[idx-1]
                # Clear cache after selection
                del self.wa_file_cache[str(sender_jid)]
                return self.wa_twin.send_document(sender_jid, file_path)
        
        # 0. Global Interrupts & Shutdown (Highest Priority)
        exit_keywords = ["keluar", "matikan", "shutdown", "shoot down", "exit", "matikan sistem"]
        if any(k in words for k in exit_keywords):
            return "EXIT_SIGNAL"

        # Movement Trigger (GUI Widget Position) - High Priority
        move_keywords = ["geser", "pindah", "taruh", "simpan", "pindah ke", "pindahin"]
        side_keywords = ["kiri", "kanan", "tengah", "atas", "bawah", "samping"]
        
        # Position Awareness check
        if any(k in clean_text for k in ["posisi", "di mana kamu", "kamu di mana"]):
            pos = self.ui.get_position_description()
            honorific = "Sayang" if self.romantic_mode else "Pak"
            return f"Aku sekarang sedang berada {pos}, {honorific}."

        if any(k in words for k in move_keywords) or any(k in words for k in side_keywords):
            if "tengah" in words: return self.ui.move_to_center()
            if "kiri" in words: return self.ui.move_to_side("left")
            if "kanan" in words: return self.ui.move_to_side("right")
            if "atas" in words: return self.ui.move_to_side("top")
            if "bawah" in words: return self.ui.move_to_side("bottom")

        interrupts = ["batal", "cancel", "tunda", "diam", "berhenti", "reset", "ngga jadi", "ga jadi"]
        if any(k in raw_text for k in interrupts):
            self.state = "IDLE"
            return "Siap Pak, semua proses dibatalkan."

        # If in flow, AI handles context (unless skipped)
        if self.state != "IDLE" and not skip_state:
            return self.handle_state_with_ai(text)

        # 1. INTELLIGENT ROUTING (Reordered Priority: Management -> Media -> Apps -> Search)
        
        # Priority A: Global Window Management (Tutup & Minimize)
        if "tutup" in words:
            # 1. Custom Hologram Priority (Prevent Jarvis from closing himself)
            if any(k in raw_text for k in ["hologram", "daftar", "perintah", "bantuan", "help", "dashboard", "panel"]):
                return self.close_all_holograms()
            
            if "tab" in words or "jendela" in words:
                # Check if a specific name is mentioned
                target_name = " ".join([w for w in words if w not in ["tutup", "tab", "jendela", "tolong", "si", "itu", "yang"]])
                if target_name and len(target_name) > 2:
                    return self.close_specific_window(target_name)
                
                # Fallback to current tab if no name
                pyautogui.hotkey('ctrl', 'w')
                return "Beres Pak, tab sudah saya tutup."
            for app_key in self.app_config:
                if app_key in words: return self.close_window(app_key)
            return self.close_window()

        if any(k in words for k in ["daftar tab", "jendela apa", "tab apa", "list tab"]):
            return self.list_open_windows()

        if any(k in words for k in ["minimize", "rapikan", "hilangkan", "sembunyikan"]):
            return self.minimize_all_windows()

        # Priority B+: Universal Media Control (Resume/Pause/Replay/Next/Prev)
        media_resume = ["lanjutkan", "lanjut", "play", "play lagi", "putar lagi", "mainkan lagi", "setel lagi"]
        media_pause = ["stop", "jeda", "pause", "berhenti", "matikan lagu", "hentikan", "diam"]
        media_replay = ["ulang", "ulangi", "dari awal"]
        
        if any(k in raw_text for k in media_resume + media_pause + media_replay):
            # Check if it's a simple command or has a title (like 'putar lagi lagu...' vs 'putar lagu...')
            is_simple_media = len(words) <= 4 # 'putar lagi lagunya jarvis' -> 4 words
            if is_simple_media:
                honorific = "sayang" if self.romantic_mode else "Pak"
                all_titles = gw.getAllTitles()
                yt_win = next((t for t in all_titles if "YouTube" in t), None)
                
                if yt_win:
                    try:
                        win = gw.getWindowsWithTitle(yt_win)[0]
                        if win.isMinimized: win.restore()
                        win.activate()
                        time.sleep(0.3)
                        
                        if any(k in raw_text for k in media_replay):
                            pyautogui.press('0') # Restart YouTube
                            return f"Siap {honorific}, lagunya sudah saya ulang dari awal."
                        else:
                            pyautogui.press('k') # Toggle Play/Pause
                            status = "lanjutkan" if any(k in raw_text for k in media_resume) else "hentikan"
                            return f"Beres {honorific}, videonya sudah saya {status}."
                    except: pass

                # Fallback to global media keys or Spotify
                if any(k in raw_text for k in media_resume + media_pause):
                    pyautogui.press('playpause')
                    return f"Sudah saya sesuaikan medianya, {honorific}."
                elif any(k in raw_text for k in media_replay):
                    pyautogui.press('prevtrack')
                    return f"Sudah saya coba ulang, {honorific}."

        # Volume Controls
        if "volume" in raw_text or "suara" in raw_text:
            if any(k in raw_text for k in ["maksimum", "full", "pol", "100"]):
                return self.adjust_volume("set", target_level=1.0)
            if any(k in raw_text for k in ["minimum", "paling kecil", "kecil sekali"]):
                return self.adjust_volume("set", target_level=0.2)
            if any(k in raw_text for k in ["naik", "tambah", "besarkan", "keras", "kencang"]):
                return self.adjust_volume("up")
            if any(k in raw_text for k in ["turun", "kurang", "kecilkan", "pelan"]):
                return self.adjust_volume("down")
            if any(k in raw_text for k in ["bisu", "mati", "mute"]):
                return self.adjust_volume("mute")

        # Priority C: Spotify (Strict check)
        if "spotify" in raw_text:
            return self.handle_spotify(raw_text)

        # Priority D: YouTube / Music
        music_keywords = ["putar", "setel", "lagu", "musik", "video", "youtube", "cari lagu", "ganti lagu"]
        if any(k in words for k in music_keywords) or any(k in raw_text for k in ["putar", "setel"]): 
            return self.handle_youtube_search(raw_text)

        # Priority E: Browser & Search
        search_keywords = ["cari", "google", "chrome", "browser", "internet", "temukan"]
        if any(k in words for k in search_keywords):
            if len(words) < 2 and "cari" in words: return "Mau cari apa, Pak?"
            return self.handle_chrome_search(raw_text)

        # Priority F: App Management (Buka)
        if "buka" in words:
            for app_key in self.app_config:
                if app_key in words: return self.activate_or_open(app_key)
            potential_app = words[-1] if len(words) > 1 else ""
            if potential_app and potential_app not in ["buka", "tolong", "jarvis"]:
                return self.open_app(potential_app)

        # Priority G: WhatsApp TWIN (Local Secretary)
        twin_keywords = ["sekretaris", "konek", "connect", "sambung", "whatsapp", "twin", "hubungkan", "screenshot", "screenshoot", "file", "kirim"]
        if any(k in words for k in twin_keywords) or any(k in raw_text for k in ["kirim file", "cari file"]):
            for key, action in self.commands.items():
                # IMPROVED MATCHING: Whole word or specific phrase only
                is_match = False
                if key in words: # Whole word match
                    is_match = True
                elif len(key.split()) > 1 and key in raw_text: # Multi-word phrase match
                    is_match = True
                elif key == "kirim file" and ("kirim" in words or "#kirim" in raw_text):
                    is_match = True
                
                if is_match:
                    print(f"[DEBUG] Twin Logic Match: {key}")
                    if callable(action): 
                        if any(k in key for k in ["screenshot", "screenshoot", "file"]):
                            # Set typing indicator for remote
                            if self.wa_twin and sender_jid:
                                self.wa_twin.set_typing(sender_jid, True)
                            
                            q = raw_text.replace("kirim file", "").replace("kirim", "").replace("#", "").strip()
                            res = action(query=q, target=sender_jid)
                            
                            if self.wa_twin and sender_jid:
                                self.wa_twin.set_typing(sender_jid, False)
                            return res
                        else:
                            return action()

        # Priority H: WhatsApp KITA BOT (Fonnte)
        wa_triggers = ["kirim pesan", "kita bot", "pakai bot", "kirim wa"]
        # Explicitly avoid 'konek wa' or 'sambungkan' to prevent KITA BOT from intercepting
        if not any(k in raw_text for k in ["konek", "connect", "sambung"]):
            if any(k in raw_text for k in wa_triggers) or (words and words[0] == "wa" and len(words) > 1):
                return self.start_kita_bot(self.find_contact(text))
        
        # File Search & Send Logic
        if any(k in raw_text for k in ["kirim file", "cari file"]):
            query = raw_text.replace("kirim file", "").replace("cari file", "").replace("#", "").strip()
            return self.handle_send_file(query=query, target=sender_jid)

        # Mode Romantis Trigger
        if "mode romantis" in raw_text:
            return self.toggle_romantic_mode(raw_text)

        # Wallpaper Trigger
        if "ganti background" in raw_text or "wallpaper random" in raw_text:
            return self.change_random_wallpaper()

        # 2. Fallback to mapped commands
        for key, action in self.commands.items():
            # Check both for exact word and multi-word phrase
            # Using absolute word check to avoid 'kiri' matching 'kirim'
            if key in words or (len(key.split()) > 1 and key in raw_text):
                if callable(action):
                    if key in ["screenshot", "screenshoot"]:
                        return action(target=sender_jid)
                    if key in ["kirim file", "cari file"]:
                        query = raw_text.replace(key, "").replace("#", "").strip()
                        return action(query=query, target=sender_jid)
                    return action()
        
        return None

    def handle_youtube_search(self, text=""):
        raw_text = text.lower()
        
        # DEFENSIVE: If user mentioned Spotify, they definitely don't want YouTube
        if "spotify" in raw_text:
            return self.handle_spotify(text)

        # AI Judul Extraction (More context aware)
        context_prompt = ""
        if self.last_query and any(k in raw_text for k in ["ganti", "bukan", "tapi", "maksudnya", "lainnya", "lain", "bawa"]):
            context_prompt = f" Sebelumnya user mencari: '{self.last_query}'."
            
        prompt = f"Ekstrak judul lagu/video inti dari: '{text}'.{context_prompt} Berikan HANYA judulnya saja."
        try:
            query = self.ai.chat(prompt).strip().replace('"', '').replace("'", "")
            if "NONE" in query.upper() or len(query) < 2: query = None
        except: query = None
        
        if query: self.last_query = query # Store for next time
            
        # SPECIAL: 'Bebas' input
        if not query and any(kw in raw_text for kw in ["bebas", "apa aja", "random", "musik"]):
            query = "Lagu Populer Indonesia Terbaru"
            
        if not query:
            return "Mau putar apa di YouTube, Pak? Sebutkan judulnya agar saya carikan."

        # Status Feedback
        res_msg = f"Siap Pak, mohon tunggu sebentar... Jarvis sedang mencarikan {query} di YouTube."

        # Context Check
        all_windows = gw.getAllTitles()
        yt_win = next((t for t in all_windows if "YouTube" in t), None)
        
        if yt_win:
            try:
                win = gw.getWindowsWithTitle(yt_win)[0]
                if win.isMinimized: win.restore()
                win.activate()
                time.sleep(1)
                
                # Search
                pyautogui.press('/')
                time.sleep(0.5)
                pyautogui.hotkey('ctrl', 'a')
                pyautogui.press('backspace')
                pyautogui.write(query, interval=0.03)
                pyautogui.press('enter')
                
                def _wait_and_click():
                    time.sleep(5)
                    sw, sh = pyautogui.size()
                    pyautogui.click(sw // 3 + 100, sh // 2)
                    if self.tts: self.tts.speak(f"Pencarian {query} di YouTube selesai, Pak.")
                import threading
                threading.Thread(target=_wait_and_click, daemon=True).start()
                return res_msg
            except: pass

        # Fresh Search
        search_url = f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}"
        subprocess.Popen(['start', 'chrome', search_url], shell=True)
        
        def _auto_click_new():
            time.sleep(8) 
            sw, sh = pyautogui.size()
            pyautogui.click(sw // 3 + 150, sh // 2)
            if self.tts: self.tts.speak(f"Sudah selesai Pak, {query} sekarang sedang diputar di YouTube.")
            
        import threading
        threading.Thread(target=_auto_click_new, daemon=True).start()
        return res_msg

    def handle_chrome_search(self, text=""):
        garbage = ["chrome", "cari", "di", "google", "tolong", "oke", "jarvis"]
        words = text.lower().split()
        query = " ".join([w for w in words if w not in garbage]).strip()
        
        self.activate_or_open("chrome")
        if query:
            time.sleep(1)
            pyautogui.hotkey('ctrl', 'l')
            time.sleep(0.5)
            pyautogui.write(query)
            pyautogui.press('enter')
            return f"Mohon tunggu sebentar Pak, sedang saya carikan {query} di Google Chrome."
        return "Browser Google Chrome sudah siap, Pak."

    def handle_spotify(self, text=""):
        raw_text = text.lower()
        
        # 1. AI Extraction for the song title
        prompt = f"Hanya berikan judul lagu/artis dari kalimat ini: '{text}'. Abaikan kata 'spotify', 'putar', 'setel'. Jika tidak ada, berikan 'NONE'."
        try:
            query_ai = self.ai.chat(prompt).strip().replace('"', '').replace("'", "")
            if "NONE" in query_ai.upper() or len(query_ai) < 2: query_ai = None
        except: query_ai = None

        # SPECIAL: 'Bebas' mode
        if not query_ai and any(kw in raw_text for kw in ["bebas", "apa aja", "musik", "random"]):
            query_ai = "Daily Mix 1"

        # 2. Control Commands (Next/Pause/Play)
        controls = {
            "next": ["next", "berikutnya", "skip", "lewat"],
            "prev": ["sebelumnya", "back", "kembali", "balik"],
            "pause": ["jeda", "pause", "berhenti", "stop", "hentikan"],
            "play": ["putar", "mainkan", "lanjut", "setel"],
        }
        
        # Pull Spotify to front
        self.activate_or_open("spotify")
        time.sleep(1)

        words = raw_text.split()
        if any(k in words for k in controls["next"]):
            pyautogui.hotkey('ctrl', 'right')
            return "Siap Pak, lagu berikutnya di Spotify."
        
        if any(k in words for k in controls["prev"]):
            pyautogui.hotkey('ctrl', 'left')
            return "Balik ke lagu sebelumnya, Pak."
            
        if any(k in words for k in controls["pause"]) and not query_ai:
            pyautogui.press('space')
            return "Musik Spotify sudah saya jeda, Pak."
            
        if ("lanjut" in words or "putar" in words) and not query_ai:
            pyautogui.press('space')
            return "Melanjutkan musik di Spotify, Pak."

        # 3. Search & Play
        if not query_ai:
            return "Spotify sudah siap, Pak. Mau putar lagu apa?"

        # Search flow using Ctrl+L (Universal Spotify Search Shortcut)
        pyautogui.hotkey('ctrl', 'l')
        time.sleep(0.5)
        pyautogui.hotkey('ctrl', 'a')
        pyautogui.press('backspace')
        pyautogui.write(query_ai, interval=0.04)
        time.sleep(1)
        pyautogui.press('enter')
        time.sleep(0.5)
        # Sequence to ensure the first result is selected and played
        pyautogui.press('down')
        time.sleep(0.2)
        pyautogui.press('enter')
        
        if self.tts:
            def _notify_done():
                time.sleep(2)
                self.tts.speak(f"Sudah saya cari di Spotify Pak, selamat mendengarkan.")
            import threading
            threading.Thread(target=_notify_done, daemon=True).start()

        return f"Siap Pak, mohon menunggu sebentar... Jarvis sedang mencarikan {query_ai} di aplikasi Spotify."

    def activate_or_open(self, app_key):
        config = self.app_config.get(app_key)
        if not config: return self.open_app(app_key)
        
        # Try finding window first
        windows = gw.getWindowsWithTitle(config["title"])
        if windows:
            try:
                win = windows[0]
                if win.isMinimized: win.restore()
                win.activate()
                return f"{app_key.capitalize()} sudah aktif, Pak."
            except: pass
        
        # Launch if not found or failed to activate
        if "action" in config: config["action"]()
        elif "path" in config and os.path.exists(config["path"]): subprocess.Popen(config["path"])
        elif "exec" in config:
            try: subprocess.Popen(config["exec"])
            except: self.open_app(app_key)
        
        return f"Membuka {app_key}, Pak."

    def open_app(self, app_name):
        try:
            pyautogui.press('win')
            time.sleep(0.5)
            pyautogui.write(app_name)
            time.sleep(0.5)
            pyautogui.press('enter')
            return f"Proses membuka {app_name}, Pak."
        except: return f"Maaf Pak, saya gagal membuka {app_name}."

    def find_contact(self, text):
        raw_text = text.lower().replace(".", " ").replace(",", " ")
        if not raw_text.strip(): return None
        
        # 1. Exact Match Check (Words)
        words = raw_text.split()
        for name in self.contacts:
            if name in raw_text:
                # Extra check to avoid "kita" matching "saya sendiri"
                if len(name) > 3 or name in words:
                    return name

        # 2. AI Intelligence (Strict)
        if self.ai:
            try:
                prompt = f"Daftar kontak: {list(self.contacts.keys())}. Siapa nama kontak yang disebutkan secara EKSPLISIT dalam: '{text}'? Jika tidak ada nama yang disebutkan dengan jelas, jawab 'NONE'. Jangan menebak."
                ai_choice = self.ai.chat(prompt).lower().strip().replace('"', '').replace("'", "")
                for name in self.contacts:
                    if name == ai_choice or (len(ai_choice) > 3 and ai_choice in name):
                        return name
            except: pass
        return None

    def start_wa_flow(self, text=None):
        self.state = "WA_WAIT_CONTACT"
        return "Beres Pak. Mau kirim pesan ke nomor mana atau atas nama siapa?"

    def start_kita_bot(self, target=None):
        if target:
            self.wa_contact = target
            self.state = "FONNTE_WAIT_MSG"
            return f"KITA BOT aktif untuk {target}. Apa pesannya, Pak?"
        self.state = "FONNTE_WAIT_NAME"
        return "KITA BOT siaga. Kirim ke siapa, Pak?"

    def start_remote_listener(self):
        """Initialize the background thread for WhatsApp Remote Control"""
        if self.is_remote_active: return
        self.is_remote_active = True
        
        # Unauthorized check helper
        boss_numbers = [self.contacts["boss"], self.contacts["saya sendiri"], self.contacts["irpansyah"]]
        
        def _poll_whatsapp():
            import requests
            print("[REMOTE] WhatsApp Remote Control active.")
            
            # Initial fetch to avoid processing old commands
            try:
                url = "https://api.fonnte.com/get-messages"
                headers = {'Authorization': self.fonnte_token}
                res = requests.post(url, headers=headers, timeout=10).json()
                if res.get('status') and res.get('data'):
                    self.last_wa_id = res['data'][0].get('id')
            except: pass

            while self.is_remote_active:
                time.sleep(15) 
                try:
                    # Test multiple possible endpoints if the first one fails
                    endpoints = ["https://api.fonnte.com/get-inbox", "https://api.fonnte.com/inbox"]
                    headers = {'Authorization': self.fonnte_token}
                    
                    res_data = None
                    for url in endpoints:
                        response = requests.post(url, headers=headers, timeout=10)
                        if response.status_code == 200 and "status" in response.text:
                            try:
                                temp_data = response.json()
                                if temp_data.get('status'):
                                    res_data = temp_data
                                    break
                                else:
                                    # Silently ignore the 'reason' unless it's a new unknown fatal error
                                    pass
                            except: continue

                    if res_data and res_data.get('status'):
                        messages = res_data.get('data', [])
                        if not messages: continue

                        new_commands = []
                        for m in messages:
                            mid = m.get('id')
                            if mid == self.last_wa_id: break 
                            
                            sender = m.get('sender', '')
                            m_type = m.get('message_type', '')
                            content = m.get('message', '').strip() if m.get('message') else ""

                            # Debug: Print incoming to terminal
                            print(f"[REMOTE DEBUG] Pesan dari {sender}: {content}")

                            if m_type != 'outgoing' and any(num in sender for num in boss_numbers):
                                new_commands.append({
                                    'id': mid,
                                    'sender': sender,
                                    'text': content
                                })
                        
                        for cmd in reversed(new_commands):
                            print(f"[REMOTE] Executing: {cmd['text']}")
                            res = self.handle(cmd['text'])
                            if res == "EXIT_SIGNAL":
                                self.send_fonnte("boss", "Siap Pak, sistem Jarvis saya matikan sekarang.")
                                os._exit(0)
                            if not res:
                                res = self.ai.chat(cmd['text'], context="Remote WhatsApp Command")
                            
                            self.send_fonnte("boss", f"Siap Pak Irpan. {res}")
                            self.last_wa_id = cmd['id']
                            
                except Exception as e:
                    # SILENT FAIL for timeouts to avoid terminal spam
                    if "timed out" in str(e).lower() or "connection" in str(e).lower():
                        pass 
                    else:
                        print(f"[REMOTE ERROR] {e}")

        import threading
        threading.Thread(target=_poll_whatsapp, daemon=True).start()

    def send_fonnte(self, target_name, message):
        import requests
        target_number = self.contacts.get(target_name.lower())
        if not target_number: return f"Nomor {target_name} tidak ditemukan."
        url = "https://api.fonnte.com/send"
        payload = {'target': target_number, 'message': message}
        headers = {'Authorization': self.fonnte_token}
        try:
            response = requests.post(url, data=payload, headers=headers, timeout=8)
            res_data = response.json()
            if res_data.get('status'): return f"Beres Pak! Pesan terkirim ke {target_name}."
            return f"Gagal mengirim pesan: {res_data.get('reason')}."
        except: return "Gagal menghubungi server kiriman pesan."

    def read_wa_messages(self):
        """Fetch and read the latest incoming WhatsApp messages using Fonnte"""
        import requests
        if not self.fonnte_token:
            return "Maaf Pak, token Fonnte tidak ditemukan di pengaturan sistem."

        url = "https://api.fonnte.com/get-messages"
        headers = {'Authorization': self.fonnte_token}
        
        try:
            # We want to show progress
            if self.ui: self.ui.update_status("Mengecek WA...", "#00ff00")
            
            response = requests.post(url, headers=headers, timeout=10)
            res_data = response.json()
            
            if not res_data.get('status'):
                return f"Gagal mengambil pesan, Pak. Alasan: {res_data.get('reason', 'Koneksi API error')}."

            messages = res_data.get('data', [])
            if not messages:
                return "Tidak ada pesan baru yang masuk di WhatsApp Bapak."

            # Filter for INCOMING messages only (Fonnte API returns both usually)
            # Fonnte 'message' type is typically used for incoming if 'sender' exists
            incoming = [m for m in messages if m.get('message_type') != 'outgoing'][:3] # Top 3 for brevity

            if not incoming:
                return "Semua pesan sudah terbaca atau belum ada pesan masuk baru, Pak."

            msg_list = []
            for m in incoming:
                sender = m.get('sender', 'Nomor Tidak Dikenal')
                # Try to find name in our contacts
                for name, num in self.contacts.items():
                    if num in sender or sender in num:
                        sender = name
                        break
                
                content = m.get('message', '')
                msg_list.append(f"Dari {sender.capitalize()}: {content}")

            intro = f"Ada {len(incoming)} pesan terbaru yang saya temukan, Pak. "
            full_text = intro + ". ".join(msg_list)
            
            # Use AI to summarize or clean up for better voice
            summary_prompt = f"Ringkas daftar pesan WA ini agar enak didengar saat dibacakan (format: [Pengirim] bilang [Isi]): {full_text}"
            try:
                clean_speech = self.ai.chat(summary_prompt, context="Membaca pesan WhatsApp").strip()
                return clean_speech
            except:
                return full_text

        except Exception as e:
            print(f"Read WA Error: {e}")
            return "Maaf Pak, saya kesulitan mengakses server pesan WhatsApp saat ini."

    def read_wa_screen(self):
        """Read WhatsApp messages directly from the active window screen"""
        honorific = "sayang" if self.romantic_mode else "Pak"
        
        # 1. Check if WA is active
        all_titles = gw.getAllTitles()
        wa_win = next((t for t in all_titles if "WhatsApp" in t), None)
        
        if not wa_win:
            return f"Maaf {honorific}, aplikasi WhatsApp sepertinya tidak terbuka di layar. Silakan buka dulu ya."

        try:
            win = gw.getWindowsWithTitle(wa_win)[0]
            if win.isMinimized: win.restore()
            win.activate()
            time.sleep(1) # Wait for focus
            
            # Use OCR/Screen reading logic
            self.ui.update_status("Membaca Layar...", "#00ff00")
            
            # Simple approach: Screenshot the area and let AI 'see' it
            # Since we don't have a vision-capable AI tool here, we'll use a trick:
            # Copy text using CTRL+A CTRL+C (if user allows) or use a basic UI text extractor
            # For now, let's use the 'Context' method we have
            
            # Optimization: Try to get text from clipboard as a fallback for 'Reading'
            pyautogui.click(win.left + 200, win.top + 200) # Click inside
            pyautogui.hotkey('ctrl', 'a')
            time.sleep(0.2)
            pyautogui.hotkey('ctrl', 'c')
            time.sleep(0.5)
            
            import pyperclip
            text_context = pyperclip.paste()
            
            if len(text_context) < 10:
                return f"Wah, saya tidak menemukan teks pesan yang jelas di layar WhatsApp {honorific}. Pastikan chat-nya sudah terbuka ya."

            # Use AI to clean up the messy clipboard text
            prompt = f"Bersihkan teks dari layar WhatsApp ini dan ceritakan apa isi pesan terbarunya: '{text_context[:2000]}'. Berikan ringkasan singkat siapa yang kirim dan apa intinya."
            res = self.ai.chat(prompt, context="Membaca Layar WhatsApp")
            return f"Berdasarkan tampilan layar WhatsApp Bapak: {res}"
            
        except Exception as e:
            return f"Error saat membaca layar: {str(e)}"

    def handle_brightness(self, action="set", value=None):
        """Control laptop screen brightness"""
        try:
            current = sbc.get_brightness()[0]
            if action == "naik":
                new_val = min(100, current + 20)
            elif action == "turun":
                new_val = max(0, current - 20)
            elif value:
                new_val = int(value)
            else:
                new_val = 70 # Default bright
                
            sbc.set_brightness(new_val)
            return f"Kecerahan layar sudah saya atur ke {new_val} persen, Pak."
        except:
            return "Maaf Pak, sistem saya tidak bisa mengubah kecerahan di laptop ini."

    def get_battery_status(self):
        """Check laptop battery and charging status"""
        import psutil
        battery = psutil.sensors_battery()
        if not battery:
            return "Saya tidak bisa mendeteksi baterai, Pak. Mungkin ini komputer desktop?"
            
        percent = battery.percent
        charging = "sedang dicas" if battery.power_plugged else "menggunakan sisa daya"
        
        msg = f"Status baterai laptop Bapak saat ini {percent} persen dan {charging}."
        if percent < 20 and not battery.power_plugged:
            msg += " Sebaiknya segera dicas ya Pak agar saya tidak mati mendadak."
        return msg

    def minimize_all_windows(self):
        pyautogui.hotkey('win', 'd')
        return "Semua jendela sudah saya rapikan, Pak."

    def handle_shutdown_logic(self, text=""):
        """Handle both immediate and timed forced shutdown"""
        text = text.lower()
        import re
        
        # Look for numbers (minutes)
        minutes_match = re.search(r'(\d+)', text)
        if minutes_match:
            minutes = int(minutes_match.group(1))
            seconds = minutes * 60
            honorific = "sayang" if self.romantic_mode else "Pak"
            self.send_fonnte("boss", f"Shutdown dijadwalkan dalam {minutes} menit, {honorific}. Semua aplikasi akan ditutup paksa.")
            os.system(f"shutdown /s /f /t {seconds}")
            return f"Siap {honorific}, sistem akan mati otomatis dalam {minutes} menit. Semua program akan saya tutup paksa agar kondisi laptop kembali fresh."
        
        # Immediate
        return self.system_shutdown()

    def system_shutdown(self):
        """Real Windows Shutdown (Forced)"""
        self.send_fonnte("boss", "Melaksanakan protokol shutdown sistem segera. Sampai jumpa Pak.")
        os.system("shutdown /s /f /t 1")
        return "EXIT_SIGNAL"

    def system_restart(self):
        """Real Windows Restart"""
        self.send_fonnte("boss", "Laptop akan segera saya restart, Pak.")
        os.system("shutdown /r /t 5")
        return "EXIT_SIGNAL"

    def open_whatsapp(self):
        webbrowser.open("https://web.whatsapp.com")
        return "Membuka WhatsApp Web, Pak."

    def get_time(self):
        now = datetime.datetime.now()
        hour = now.hour
        if 5 <= hour < 11: period = "pagi"
        elif 11 <= hour < 15: period = "siang"
        elif 15 <= hour < 18: period = "sore"
        else: period = "malam"
        return f"Sekarang jam {now.strftime('%H:%M')} {period}, Pak."

    def get_date(self):
        now = datetime.datetime.now()
        days = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
        months = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]
        day_name = days[now.weekday()]
        month_name = months[now.month - 1]
        return f"Sesuai kalender WIB, sekarang hari {day_name}, {now.day} {month_name} {now.year}."

    def get_active_window(self):
        try:
            window = gw.getActiveWindow()
            if window and window.title:
                return f"Window aktif: {window.title}"
            return "Layar desktop utama."
        except: return "Layar tidak terdeteksi."

    def handle_screen_context(self):
        ctx = self.get_active_window()
        return self.ai.chat("Apa yang sedang saya buka di layar?", context=ctx)

    def close_window(self, target_app=None):
        try:
            if target_app:
                config = self.app_config.get(target_app)
                if config:
                    # Special case for Explorer
                    if target_app == "explorer":
                        windows = [w for w in gw.getWindowsWithTitle("File Explorer") or gw.getWindowsWithTitle("Explorer")]
                        if windows: 
                            windows[0].close()
                            return "Beres Pak, Explorer ditutup."
                    
                    windows = gw.getWindowsWithTitle(config["title"])
                    if windows: 
                        windows[0].close()
                        return f"Beres, {target_app} ditutup."
                        
            window = gw.getActiveWindow()
            if window:
                # PROTEKSI: Jangan tutup jendela Jarvis sendiri
                if "JARVIS" in window.title.upper() or "main.py" in window.title:
                    return "Maaf Pak, saya tidak bisa menutup diri saya sendiri melalui perintah ini. Gunakan 'Keluar' untuk mematikan sistem."
                
                window.close()
                return f"Sudah saya tutup, Pak."
            return "Gak ada window aktif."
        except Exception as e:
            print(f"Close Error: {e}")
            pyautogui.hotkey('alt', 'f4')
            return "Sudah saya paksa tutup."

    def switch_window(self):
        pyautogui.hotkey('alt', 'tab')
        return "Sudah beralih, Pak."

    def list_open_windows(self):
        """List all meaningful open windows/tabs"""
        titles = gw.getAllTitles()
        # Filter out empty or system-like titles
        clean_titles = []
        for t in titles:
            t = t.strip()
            if not t: continue
            if any(x in t.lower() for x in ["program manager", "settings", "jarvis", "taskbar", "overlay"]): continue
            clean_titles.append(t)
        
        if not clean_titles:
            return "Sepertinya tidak ada aplikasi atau tab yang terbuka selain sistem saya, Pak."
        
        # Format for voice
        msg = "Berikut adalah tab atau jendela yang sedang terbuka: "
        # Clean up titles for better speech (e.g., remove ' - Google Chrome')
        short_titles = []
        for t in clean_titles:
            short = t.split(" - ")[0] if " - " in t else t
            if short not in short_titles:
                short_titles.append(short)
        
        msg += ", ".join(short_titles[:8]) # Limit to 8 for brevity
        if len(short_titles) > 8: msg += ", dan beberapa lainnya."
        return msg + ". Ada yang ingin Bapak tutup?"

    def close_specific_window(self, target_query):
        """Close a window by matching its title using AI/Fuzzy matching"""
        all_titles = [t for t in gw.getAllTitles() if t.strip()]
        
        if not all_titles:
            return "Saya tidak menemukan jendela aktif untuk ditutup."

        prompt = f"""
        Daftar semua judul jendela terbuka: {all_titles}
        User ingin menutup: "{target_query}"
        
        Tentukan judul jendela mana yang paling cocok untuk ditutup.
        Berikan HANYA judul persisnya atau 'NONE' jika tidak ada yang cocok.
        """
        try:
            match = self.ai.chat(prompt).strip().replace('"', '').replace("'", "")
            if "NONE" in match.upper():
                # Try a simple keyword match as fallback
                for t in all_titles:
                    if target_query.lower() in t.lower():
                        match = t
                        break
            
            if match and "NONE" not in match.upper():
                windows = gw.getWindowsWithTitle(match)
                if windows:
                    windows[0].close()
                    return f"Siap Pak, jendela {match.split(' - ')[0]} sudah saya tutup."
        except: pass
        
        return f"Maaf Pak, saya tidak bisa menemukan tab atau jendela dengan nama '{target_query}'."

    def take_screenshot(self, target=None):
        if not os.path.exists("screenshots"): os.makedirs("screenshots")
        path = f"screenshots/ss_{int(time.time())}.png"
        pyautogui.screenshot(path)
        
        msg = "Screenshot sudah saya simpan."
        
        # Auto-send to WhatsApp if Twin is active
        if self.wa_twin and self.wa_twin.is_running:
            # If no specific target, use boss number
            recipient = target if target else self.contacts.get("boss")
            if recipient:
                send_res = self.wa_twin.send_image(recipient, path, caption="Ini hasil screenshot yang Bapak minta.")
                msg += f" {send_res}"
        
        return msg

    def handle_typing(self, text=""):
        content = text.replace("tulis", "").replace("ketik", "").strip()
        if content:
            pyautogui.write(content, interval=0.05)
            return f"Sudah saya ketik: {content}"
        return "Mau ketik apa, Pak?"

    def handle_key_press(self, text=""):
        key = text.replace("tekan", "").strip().lower()
        if "enter" in key: pyautogui.press("enter")
        elif "spasi" in key: pyautogui.press("space")
        elif "hapus" in key: pyautogui.press("backspace")
        return f"Sudah saya tekan tombol {key}."

    def handle_scroll(self, text=""):
        if "atas" in text: pyautogui.scroll(500)
        else: pyautogui.scroll(-500)
        return "Beres, sudah saya scroll."

    def adjust_volume(self, direction, target_level=None):
        """System volume control with specific steps and min/max logic"""
        honorific = "sayang" if self.romantic_mode else "Pak"
        step = 0.15 # 15% as requested
        
        try:
            pythoncom.CoInitialize()
            devices = AudioUtilities.GetSpeakers()
            if hasattr(devices, 'Activate'):
                try:
                    interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
                    volume = cast(interface, POINTER(IAudioEndpointVolume))
                    current_volume = volume.GetMasterVolumeLevelScalar()
                    
                    if direction == "set" and target_level is not None:
                        new_vol = target_level
                    elif direction == "up":
                        new_vol = min(1.0, current_volume + step)
                    elif direction == "down":
                        new_vol = max(0.0, current_volume - step)
                    elif direction == "mute":
                        is_muted = volume.GetMute()
                        volume.SetMute(not is_muted, None)
                        return f"Suara sudah aku {'matikan' if not is_muted else 'nyalakan kembali'}, {honorific}."
                    else:
                        return None
                        
                    volume.SetMasterVolumeLevelScalar(new_vol, None)
                    level_pct = int(new_vol * 100)
                    return f"Volume sudah aku atur ke {level_pct} persen, {honorific}."
                except:
                    # If Activate fails specifically
                    raise Exception("API Activation failed")
            else:
                raise Exception("No Activate method")
                
        except Exception:
            # SILENT FALLBACK: Use keyboard keys without error spam
            if direction == "set" and target_level is not None:
                if target_level >= 0.9: 
                    for _ in range(30): pyautogui.press('volumeup') # Fast max
                    return f"Volume sudah aku buat maksimal, {honorific}."
                else:
                    for _ in range(30): pyautogui.press('volumedown') # Fast min
                    for _ in range(5): pyautogui.press('volumeup') # Back to ~10-20%
                    return f"Volume sudah aku turunkan ke minimum, {honorific}."
            
            if direction == "up":
                for _ in range(7): pyautogui.press('volumeup') # ~14-15%
            elif direction == "down":
                for _ in range(7): pyautogui.press('volumedown')
            elif direction == "mute":
                pyautogui.press('volumemute')
                
            return f"Volume sudah aku sesuaikan melalui sistem, {honorific}."
        finally:
            pythoncom.CoUninitialize()

    def change_random_wallpaper(self):
        """Change desktop wallpaper to a random image from assets folder"""
        honorific = "sayang" if self.romantic_mode else "Pak"
        try:
            assets_dir = os.path.abspath("assets")
            if not os.path.exists(assets_dir):
                return f"Folder assets tidak ditemukan, {honorific}."
            
            files = [f for f in os.listdir(assets_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
            if not files:
                return f"Tidak ada gambar di folder assets, {honorific}."
            
            random_bg = random.choice(files)
            bg_path = os.path.join(assets_dir, random_bg)
            
            ctypes.windll.user32.SystemParametersInfoW(20, 0, bg_path, 3)
            return f"Sudah aku ganti backgroundnya ke {random_bg}, {honorific}. Apakah sudah sesuai?"
        except Exception as e:
            print(f"Wallpaper Error: {e}")
            return f"Gagal mengganti background, {honorific}."

    def toggle_romantic_mode(self, text=""):
        if any(k in text for k in ["mati", "nonaktif", "berhenti", "normal", "awal"]):
            self.romantic_mode = False
            self.tts.voice = "id-ID-ArdiNeural"
            self.tts.rate = "+50%" # Snappier response
            return "Mode romantis dimatikan, Pak. Kembali ke protokol standar."
        
        self.romantic_mode = True
        self.tts.voice = "id-ID-GadisNeural"
        self.tts.rate = "+25%" # Still soft but faster
        return "Mode romantis diaktifkan, sayang. Aku akan menemanimu dengan penuh kasih hari ini. Ada yang kamu inginkan?"

    def setup_jarvis_env(self):
        """Theatrical Jarvis Startup sequence"""
        self.minimize_all_windows()
        time.sleep(1)
        
        # Change Wallpaper
        bg_path = os.path.abspath("assets/jarvis_bg.jpg")
        if os.path.exists(bg_path):
            ctypes.windll.user32.SystemParametersInfoW(20, 0, bg_path, 3)
            
        # Dim Display Gradually to 0%
        try:
            current = sbc.get_brightness(display=0)[0]
            def _dim():
                for b in range(current, -1, -5):
                    sbc.set_brightness(b, display=0)
                    time.sleep(0.1)
            import threading
            threading.Thread(target=_dim, daemon=True).start()
        except: pass

        # Determine greeting
        hour = datetime.datetime.now().hour
        if 5 <= hour < 11: period = "Pagi"
        elif 11 <= hour < 15: period = "Siang"
        elif 15 <= hour < 18: period = "Sore"
        else: period = "Malam"
        
        honorific = "sayang" if self.romantic_mode else "Pak"
        return f"Sistem diaktifkan. WhatsApp terhubung. Selamat {period}, {honorific}. Ada yang perlu saya kerjakan?"

    def restore_system_state(self):
        """Reset everything back to normal on exit"""
        # Restore Wallpaper (Prefer Masjid Nabawi file provided by user)
        try:
            backup_bg = os.path.abspath("assets/masjid-nabawi.jpg")
            if os.path.exists(backup_bg):
                ctypes.windll.user32.SystemParametersInfoW(20, 0, backup_bg, 3)
            elif hasattr(self, 'original_wallpaper') and self.original_wallpaper:
                ctypes.windll.user32.SystemParametersInfoW(20, 0, self.original_wallpaper, 3)
        except: pass
        
        # Restore Brightness (Set to 50% as requested)
        try:
            sbc.set_brightness(50, display=0)
        except: pass
        return "Sistem telah dikembalikan ke kondisi semula."
    def ocular_vision(self, custom_prompt=None):
        """Jarvis 'Vision Mode' - Captures screen and analyzes with Llama 3.2 Vision"""
        self.tts.speak("Mengaktifkan Ocular Vision. Mengamati layar Anda, Pak.")
        self.ui.set_status("VISIONING")
        
        # Take a hidden screenshot (save to temp)
        temp_path = os.path.join(os.getcwd(), "temp_vision.jpg")
        screenshot = pyautogui.screenshot()
        screenshot.save(temp_path)
        
        prompt = custom_prompt if custom_prompt else "Apa yang kamu lihat di layar ini? Jelaskan konteksnya dan jika ada error berikan solusinya."
        analysis = self.ai.analyze_image(temp_path, prompt)
        
        # Clean up
        try: os.remove(temp_path)
        except: pass
        
        self.ui.set_status("ACTING")
        return f"Analisis Visual: {analysis}"

    def initiate_self_repair(self, error_msg):
        """Protocol Sigma: Delegate repair to the IDE AI Assistant (Antigravity)"""
        report_path = os.path.join(os.getcwd(), "PROTOCOL_SIGMA.md")
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        report_content = f"""# 🚨 PROTOCOL SIGMA: CRITICAL SYSTEM DIAGNOSTIC
**Timestamp:** {timestamp}
**Target:** AI Assistant (Antigravity)

## System State
Jarvis has encountered a technical anomaly or a request beyond its current logic capacity.

## Diagnostic Data
```log
{error_msg}
```

## Request
Please perform a core system update or bug fix to address this issue. Jarvis is currently in a safe-state awaiting your intervention.

---
*Generated by J.A.R.V.I.S Diagnostic Sub-routine*
"""
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(report_content)
            
        print(f"\n[SYSTEM] PROTOCOL SIGMA INITIALIZED. Report saved to {report_path}")
        self.tts.speak("Protokol Sigma aktif. Saya telah mengirimkan laporan diagnostik ke asisten AI koding Anda. Menunggu perbaikan sistem, Pak.")
        return "Protokol Sigma diaktifkan. Laporan siap di editor Anda."

    def set_persistence_protocol(self):
        """Make Jarvis run at startup via Windows Registry"""
        import sys
        import winreg
        
        # 1. Create a hidden launcher batch file
        project_dir = os.path.abspath(os.getcwd())
        # USE PYTHONW.EXE for background execution (Ninja Mode)
        pythonw_exe = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
        main_script = os.path.join(project_dir, "main.py")
        
        bat_content = f'@echo off\ncd /d "{project_dir}"\nstart "" "{pythonw_exe}" "{main_script}"\nexit'
        bat_path = os.path.join(project_dir, "jarvis_autostart.bat")
        
        try:
            with open(bat_path, "w") as f:
                f.write(bat_content)
                
            # 2. Add to Registry (Current User Run)
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run", 0, winreg.KEY_SET_VALUE)
            winreg.SetValueEx(key, "JarvisAI", 0, winreg.REG_SZ, f'"{bat_path}"')
            winreg.CloseKey(key)
            
            self.tts.speak("Protokol Persistensi Aktif. Saya akan selalu ada untuk Bapak setiap kali laptop dinyalakan.")
            return "Protokol Persistensi diaktifkan. Sekarang saya akan otomatis aktif setiap kali laptop Bapak dinyalakan."
        except Exception as e:
            return f"Maaf Pak, saya gagal mengakses protokol startup: {e}"

    def hibernate_systems(self):
        """Software Sleep Mode: Jarvis 'sleeps' but laptop stays on"""
        self.minimize_all_windows()
        # os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0") # Disabled per user request
        return "HIBERNATE_SIGNAL"

    def handle_wa_twin_start(self):
        """Handler to start the WhatsApp local terminal client (Silent)"""
        return self.wa_twin.start()

    def handle_wa_twin_toggle(self, status: bool):
        """Handler to toggle the busy/secretary response mode"""
        # If toggling on, clarify the status via AI or default
        msg = self.wa_twin.set_active(status)
        if self.tts: self.tts.speak(msg)
        return msg

    def handle_wa_twin_send_message(self, recipient: str, message: str):
        """Handler to send a WhatsApp message"""
        if self.tts: self.tts.speak(f"Mengirim pesan ke {recipient}.")
        return self.wa_twin.send_message(recipient, message)

    def handle_send_file(self, query=None, target=None):
        """Search for a file and send it via WhatsApp Twin"""
        if not query:
            # Fallback to UI text if query not passed directly
            raw_input = self.ui.last_user_text.lower() if hasattr(self.ui, "last_user_text") else ""
            query = raw_input.replace("kirim file", "").replace("cari file", "").replace("#", "").strip()
        
        if not query:
            return "File apa yang ingin Bapak kirim? Sebutkan nama filenya, Pak."

        # Immediate feedback
        msg_wait = f"Siap Pak! Sedang saya carikan file {query} di seluruh folder utama Bapak. Mohon tunggu sebentar."
        if self.tts: self.tts.speak(msg_wait)

        if not self.wa_twin or not self.wa_twin.is_running:
            return "Sistem WhatsApp Twin belum aktif, Pak."

        # Search paths: Project folder, Documents, Desktop, Downloads, and OneDrive variants
        home = os.path.expanduser("~")
        search_dirs = [
            ".", # Current Project
            os.path.join(home, "Documents"),
            os.path.join(home, "Desktop"),
            os.path.join(home, "Downloads"),
            os.path.join(home, "OneDrive", "Dokumen"),
            os.path.join(home, "OneDrive", "Desktop"),
            os.path.join(home, "OneDrive", "Documents")
        ]
        
        # Prepare query: split into words and remove common fillers
        query_words = [w for w in query.split() if len(w) > 1]
        if not query_words: query_words = [query] # Fallback if single char or something

        found_files = []
        for start_dir in search_dirs:
            if not os.path.exists(start_dir): continue
            
            for root, dirs, files in os.walk(start_dir):
                # Exclude heavy or system folders
                if any(exc in root.lower() for exc in [".git", "__pycache__", "node_modules", "appdata", "windows", "program files"]):
                    continue
                
                # Depth limit for speed
                depth = root.count(os.sep) - start_dir.count(os.sep)
                if start_dir != "." and depth > 4:
                    continue

                for f in files:
                    f_lower = f.lower()
                    f_norm = f_lower.replace("_", " ").replace("-", " ")
                    
                    # Match if ALL query words are in the normalized filename
                    if all(word in f_norm for word in query_words):
                        found_files.append(os.path.join(root, f))
                
                if len(found_files) > 40: break
            if len(found_files) > 40: break

        # Sort found files by length (shorter names usually more relevant)
        found_files.sort(key=lambda x: len(os.path.basename(x)))
        
        if not found_files:
            return f"Maaf Pak, saya tidak bisa menemukan file dengan nama '{query}' di project ini."

        # Determine recipient: prioritize current sender (for remote) or Boss (for voice)
        recipient = target if target else self.contacts.get("boss")
        if not recipient:
            return "Saya tidak tahu harus kirim ke mana, Pak. Mohon daftarkan kontak utama Bapak."

        if len(found_files) == 1:
            file_path = found_files[0]
            if self.tts: self.tts.speak(f"Mengirim file {os.path.basename(file_path)} ke WhatsApp.")
            return self.wa_twin.send_document(recipient, file_path)
        else:
            # Store found files in cache for number selection
            self.wa_file_cache[str(recipient)] = found_files
            
            # More than one file found
            list_msg = f"Saya menemukan {len(found_files)} file yang cocok, Pak:\n"
            for i, f in enumerate(found_files[:10], 1): # Limit list for chat readability
                list_msg += f"{i}. {os.path.basename(f)} (di ...\\{os.path.basename(os.path.dirname(f))})\n"
            
            if len(found_files) > 10:
                list_msg += f"...dan {len(found_files)-10} file lainnya.\n"
            
            list_msg += "\nSilakan balas dengan *ANGKA* file yang ingin Bapak kirim."
            if self.tts: self.tts.speak(f"Saya menemukan beberapa file. Silakan pilih nomor filenya lewat WhatsApp, Pak.")
            return list_msg

    def handle_reminder(self, text=None):
        """Handle setting reminders via natural language"""
        if not text:
            text = self.ui.last_user_text if hasattr(self.ui, "last_user_text") else ""
        
        prompt = f"""
        User wants to set a reminder.
        Input: "{text}"
        Current Time: {datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
        
        Extract:
        1. Task/Activity (e.g., 'Beli susu', 'Sholat Dhuha')
        2. Time (HH:MM format, 24h)
        3. Category (SHOLAT, IBADAH, or GENERAL)
        
        Respond ONLY in format: TASK: [name] | TIME: [HH:MM] | CAT: [category]
        If time is not clear, respond 'NONE'.
        """
        try:
            res = self.ai.chat(prompt).strip()
            if "NONE" in res.upper():
                return "Kapan pengingatnya mau disetel, Pak? (Sebutkan jamnya, misal: jam 10 pagi)"
            
            parts = res.split("|")
            task = parts[0].replace("TASK:", "").strip()
            time_str = parts[1].replace("TIME:", "").strip()
            cat = parts[2].replace("CAT:", "").strip()
            
            # Convert time_str to datetime today
            now = datetime.datetime.now()
            target_time = datetime.datetime.strptime(time_str, "%H:%M").replace(
                year=now.year, month=now.month, day=now.day
            )
            
            # If time already passed today, assume tomorrow
            if target_time < now:
                target_time += datetime.timedelta(days=1)
            
            return self.memory.add_reminder(task, target_time, cat)
        except Exception as e:
            return f"Maaf Pak, saya gagal memproses pengingat itu. Bisa diulangi?"

    def sync_prayer_times(self, city="Jakarta"):
        """Fetch and set prayer times for today as reminders"""
        # For Indonesian users, we can use Aladhan API or similar. 
        # For simplicity and reliability, we use a simple fetch.
        import requests
        try:
            # We use Aladhan API (free, no key needed)
            date_str = datetime.datetime.now().strftime("%d-%m-%Y")
            url = f"http://api.aladhan.com/v1/timingsByCity/{date_str}?city={city}&country=Indonesia&method=11"
            res = requests.get(url).json()
            
            if res['code'] == 200:
                timings = res['data']['timings']
                # Subuh, Dhuha (manual calc), Dzuhur, Ashar, Maghrib, Isya
                prayers = {
                    "Sholat Subuh": timings['Fajr'],
                    "Sholat Dzuhur": timings['Dhuhr'],
                    "Sholat Ashar": timings['Asr'],
                    "Sholat Maghrib": timings['Maghrib'],
                    "Sholat Isya": timings['Isha'],
                }
                
                # Add Dhuha (usually ~20 mins after Sunrise)
                sunrise = timings['Sunrise']
                h, m = map(int, sunrise.split(":"))
                dhuha_time = (datetime.datetime.now().replace(hour=h, minute=m) + datetime.timedelta(minutes=20)).strftime("%H:%M")
                prayers["Sholat Dhuha"] = dhuha_time
                prayers["Baca Al-Quran"] = timings['Maghrib'] # Suggested routine
                
                added = []
                for name, t_str in prayers.items():
                    target_time = datetime.datetime.strptime(t_str, "%H:%M").replace(
                        year=datetime.datetime.now().year, 
                        month=datetime.datetime.now().month, 
                        day=datetime.datetime.now().day
                    )
                    if target_time > datetime.datetime.now():
                        self.memory.add_reminder(name, target_time, "SHOLAT")
                        added.append(name)
                
                return f"Jadwal sholat untuk {city} sudah saya sinkronkan. Saya akan ingatkan 15 menit sebelum waktunya, Pak."
            return "Gagal mengambil jadwal sholat dari server."
        except:
            return "Koneksi ke server jadwal sholat terputus."

    def get_weather_report(self):
        """Fetch real-time weather from OpenWeather API"""
        import requests
        api_key = os.getenv("OPENWEATHER_API_KEY")
        city = os.getenv("WEATHER_CITY", "Jakarta")
        honorific = "sayang" if self.romantic_mode else "Pak"

        if not api_key or "your_" in api_key:
            return f"Maaf {honorific}, API Key OpenWeather belum dimasukkan ke file konfignya."

        try:
            # 1. Get Current Weather
            url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric&lang=id"
            res = requests.get(url).json()

            if res.get("cod") != 200:
                return f"Gagal mengambil data cuaca, {honorific}. Pastikan nama kota '{city}' sudah benar."

            temp = res["main"]["temp"]
            desc = res["weather"][0]["description"]
            humidity = res["main"]["humidity"]
            wind_speed = res["wind"]["speed"]

            # 2. Use AI to generate a smart 'Outing Suggestion'
            prompt = f"""
            Data Cuaca {city}: {temp}°C, {desc}, Kelembapan {humidity}%, Kecepatan Angin {wind_speed}m/s.
            Berikan laporan cuaca singkat dan saran apakah aman untuk keluar rumah atau harus sedia payung.
            Gunakan gaya bicara Jarvis yang profesional dan perhatian. 
            Panggil user dengan sebutan '{honorific}'.
            """
            
            ai_suggestion = self.ai.chat(prompt, context="Weather Analysis")
            return f"Laporan Cuaca untuk {city}: {ai_suggestion}"

        except Exception as e:
            print(f"Weather Error: {e}")
            return f"Maaf {honorific}, saya kesulitan menghubungi server cuaca saat ini."

    def wake_up_protocol(self):
        """Wake up Jarvis from software sleep mode via command"""
        if self.app:
            self.app.is_sleeping = False
        return "Sistem sudah terbangun dan siap menerima perintah Bapak."

    def close_all_holograms(self):
        """Close help, dashboard or any other holographic UI"""
        closed_any = False
        if hasattr(self.ui, 'help_window') and self.ui.help_window:
            self.ui.show_help_hologram()
            closed_any = True
        if hasattr(self.ui, 'dashboard_window') and self.ui.dashboard_window:
            self.ui.toggle_dashboard()
            closed_any = True
        
        if closed_any:
            return "Semua hologram sudah saya tutup, Pak."
        return "Tidak ada hologram yang sedang aktif, Pak."

