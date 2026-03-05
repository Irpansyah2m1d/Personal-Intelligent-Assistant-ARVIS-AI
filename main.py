import os
import sys
import time
import threading
import datetime
import logging

# SILENCE HTTP SPAM LOGS
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from core.ai import GroqAI
from core.stt import SpeechToText
from core.tts import VoiceEngine
from core.actions import JarvisActions
from core.gui import JarvisUI

console = Console()

class JarvisApp:
    def __init__(self):
        self.ai = GroqAI()
        self.tts = VoiceEngine()
        self.stt = SpeechToText(
            self.ai,
            on_processing=lambda: self.ui.update_status("Memproses...", "#ffa500")
        )
        # Link TTS to STT for Aural Shield / Echo Suppression
        self.stt.tts_engine = self.tts
        
        self.ui = JarvisUI(self)
        self.actions = JarvisActions(self.ai, ui_instance=self.ui, tts_instance=self.tts, app_instance=self)
        self.is_running = True
        self.is_sleeping = False
        self.last_interact_time = time.time()
        self.sleep_timeout = 3 * 60  # 3 minutes to sleep
        self.shutdown_timeout = 10 * 60 # 10 minutes to auto-exit

    def display_banner(self):
        os.system('cls' if os.name == 'nt' else 'clear')
        banner = Text("J.A.R.V.I.S (V5 - Always Listening)", style="bold cyan")
        console.print(Panel(banner, subtitle="Widget System Active", border_style="blue"))
        console.print("[yellow]Protocol: [green]ALWAYS LISTENING - DIRECT COMMANDS ACTIVE[/green][/yellow]\n")

    def shutdown(self):
        self.is_running = False
        self.ui.update_status("Shutting Down...", "red")

        # Shutdown in main thread via UI.after to avoid 'thread not in main loop'
        def _final_shutdown():
            self.tts.speak("Sistem dimatikan. Sampai jumpa lagi, Pak.")
            time.sleep(1)
            # Restore system state (Wallpaper & Brightness)
            self.actions.restore_system_state()
            self.ui.close()
            sys.exit(0)

        self.ui.root.after(0, _final_shutdown)

    def reset_interaction_timer(self):
        """Reset the idle clock (called by STT or GUI touch)"""
        self.last_interact_time = time.time()

    def logic_loop(self):
        self.display_banner()
        self.ui.update_status("Sistem Online", "#00ff00")

        # JARVIS THEATRICAL STARTUP (Wallpaper, Brightness, Minimize)
        res_startup = self.actions.setup_jarvis_env()
        self.tts.speak(res_startup or "Sistem aktif, Pak.")

        # START REMOTE CONTROL LISTENER (WhatsApp)
        self.actions.start_remote_listener()
        self.actions.handle_wa_twin_start()

        # Start Reminder Watcher
        threading.Thread(target=self.reminder_loop, daemon=True).start()
        
        # Auto-sync prayer times once at start
        threading.Thread(target=self.actions.sync_prayer_times, daemon=True).start()

        while self.is_running:
            try:
                # 0. INACTIVITY & SLEEP CHECK
                idle_time = time.time() - self.last_interact_time

                if idle_time > self.shutdown_timeout:
                    self.shutdown()
                    break

                if idle_time > self.sleep_timeout and not self.is_sleeping:
                    self.is_sleeping = True
                    self.ui.update_status("Zzz Sleep Mode", "#888888")
                    console.print("[yellow]Jarvis masuk ke mode istirahat (3 menit tanpa aktivitas).[/yellow]")

                if idle_time > 60 and not self.ui.is_mini and not self.tts.is_speaking:
                    # AUTO MINI MODE: Shrink and hide holograms after 1 min idle
                    self.ui.toggle_mini_mode(True)
                    self.actions.close_all_holograms()
                    console.print("[cyan]Jarvis masuk ke mode mini (Pojok Layar).[/cyan]")

                # Dynamic State Management
                is_waiting_for_input = self.actions.state != "IDLE"
                is_dictating_msg = self.actions.state in ["FONNTE_WAIT_MSG", "WA_WAIT_MSG"]

                # RESTORE FROM MINI: If talking, waiting for input, or just interacted
                if (self.tts.is_speaking or is_waiting_for_input or idle_time < 5) and self.ui.is_mini:
                    self.ui.toggle_mini_mode(False)

                if self.is_sleeping:
                    self.ui.update_status("Zzz Sleep Mode", "#888888")
                else:
                    # STATUS LOGIC ENHANCEMENT:
                    # Only reset to 'Listening' if Jarvis is NOT already talking or thinking
                    if not self.tts.is_speaking and self.ui.current_status != "memproses...":
                        # Status color prep
                        st_color = "#ff0000" if is_dictating_msg else ("#ffa500" if is_waiting_for_input else "#00d2ff")
                        st_text = "Mendikte Pesan..." if is_dictating_msg else ("Menunggu..." if is_waiting_for_input else "Mendengarkan Pak...")

                        # Update UI to Listening state
                        if is_dictating_msg or is_waiting_for_input:
                            self.ui.update_status(st_text, st_color)
                        else:
                            self.ui.set_status("LISTENING")

                # 1. LISTEN (Optimized for Snappy Response)
                current_phrase_limit = 60 if is_dictating_msg else (30 if is_waiting_for_input else 15)
                current_pause_threshold = 1.2 if is_dictating_msg else (0.8 if is_waiting_for_input else 0.5)
                
                user_input = self.stt.listen(
                    phrase_limit=current_phrase_limit, 
                    pause_threshold=current_pause_threshold
                )
                
                if not user_input or len(user_input.strip()) < 3:
                    continue

                # SIGNAL IMMEDIATELY after listening ends
                self.ui.set_status("THINKING")
                raw_input = user_input.lower()
                console.print(f"[grey37]Terdeteksi: \"{user_input}\"[/grey37]")
                
                # HEARTBEAT: Any speech heard resets the idle timer
                self.last_interact_time = time.time()

                # 2. WAKE UP LOGIC
                if self.is_sleeping:
                    if "jarvis" in raw_input:
                        self.is_sleeping = False
                        self.last_interact_time = time.time()
                        self.ui.update_status("Membangunkan...", "#00ff00")
                        wake_msg = "Iya sayang, aku sudah bangun. Ada yang bisa aku bantu?" if self.actions.romantic_mode else "Saya bangun, Pak. Ada yang bisa saya bantu?"
                        self.tts.speak(wake_msg)
                        self.ui.update_user_text(user_input)
                        continue
                    else:
                        # Continue ignoring while sleeping
                        continue

                # 3. INTERACTION FEEDBACK & ECHO PROTECTION
                self.ui.update_status("Memproses...", "#ffa500") # Orange for thinking
                self.ui.update_user_text(user_input)
                self.ui.update_jarvis_text("") # Clear previous response

                if self.tts.is_speaking:
                    # Echo Protection: Only react if a clear wake-word or interruption is found
                    active_keywords = ["jarvis", "berhenti", "stop", "diam", "ok", "siap", "sip", "oke"]
                    if any(k in raw_input for k in active_keywords):
                        self.tts.stop()
                        self.last_interact_time = time.time()
                        
                        # GLOBAL DISMISSAL: If only says stop keywords, just stop and don't process further
                        temp_text = raw_input.lower()
                        for k in active_keywords:
                            temp_text = temp_text.replace(k, "")
                        
                        if not temp_text.strip():
                            # Clear UI and status back to listening
                            self.ui.update_jarvis_text("")
                            self.ui.set_status("LISTENING")
                            continue
                        else:
                            # User Interrupted AND said something else! (e.g. "Jarvis buka chrome")
                            self.ui.set_status("THINKING")
                    else:
                        # IT'S ECHO: Silent ignore
                        continue

                # 4. AUTO-UI & NAME VARIANTS
                moving_keywords = ["buka", "putar", "setel", "cari", "youtube", "google", "chrome", "spotify"]
                if self.ui.is_centered and any(k in raw_input for k in moving_keywords):
                    self.ui.move_to_corner()

                self.ui.update_user_text(user_input)
                self.ui.update_jarvis_text("") # Clear previous response

                name_variants = ["jarvis", "jervis", "servis", "zervis", "servis", "service"]
                if self.actions.romantic_mode:
                    name_variants.append("sayang")
                
                is_jarvis_mentioned = any(v in raw_input for v in name_variants)
                if is_jarvis_mentioned:
                    self.last_interact_time = time.time()

                clean_input = user_input
                for v in name_variants:
                    clean_input = clean_input.replace(v.capitalize(), "").replace(v, "")
                clean_input = clean_input.strip()

                # 4. COMMAND PROCESSING (PRIORITY: ACTION -> AI)
                final_response = None

                # Check for exit first
                if any(k in raw_input for k in ["keluar", "minta shutdown", "matikan sistem", "close jarvis"]):
                    # Protect against "matikan timer 30 menit" vs "matikan sistem"
                    if "menit" not in raw_input and "lagi" not in raw_input: 
                        self.shutdown()
                        break

                # Handle Actions (Window management, Apps, Search, Volume)
                action_response = self.actions.handle(clean_input if clean_input else raw_input)

                if action_response == "EXIT_SIGNAL":
                    self.shutdown()
                    break

                if action_response == "HIBERNATE_SIGNAL":
                    self.is_sleeping = True
                    self.last_interact_time = time.time() - (self.sleep_timeout + 1) # Force sleep state
                    self.ui.set_status("Zzz Sleep Mode")
                    final_response = "Sistem diistirahatkan."
                elif action_response:
                    final_response = action_response
                elif is_jarvis_mentioned or is_waiting_for_input:
                    # Fallback to AI for general conversation
                    self.ui.set_status("THINKING")
                    status_context = self.actions.get_active_window()
                    final_response = self.ai.chat(
                        clean_input if clean_input else raw_input,
                        context=f"Bapak lagi buka: {status_context}",
                        romantic_mode=self.actions.romantic_mode
                    )

                # 4.5 FALLBACK: Ask to repeat if explicitly called but failed
                if not final_response and is_jarvis_mentioned:
                    honorific = "sayang" if self.actions.romantic_mode else "Pak"
                    final_response = f"Maaf {honorific}, saya kurang menangkap perintahnya. Bisa tolong diulangi?"

                # 5. EXECUTION & AUDIO FEEDBACK
                if final_response:
                    console.print(f"[bold green]Anda:[/bold green] {user_input}")
                    self.last_interact_time = time.time()
                    
                    # Ensure system is ready for new speech (Stop previous if hanging)
                    if self.tts.is_speaking:
                        self.tts.stop()
                        time.sleep(0.1)
                    
                    # Tag Parsing Logic
                    voice_text = final_response
                    hologram_text = ""
                    
                    if "[HOLOGRAPHIC_DATA]" in final_response:
                        import re
                        h_match = re.search(r"\[HOLOGRAPHIC_DATA\](.*?)(\[VOICE_SUMMARY\]|$)", final_response, re.DOTALL)
                        v_match = re.search(r"\[VOICE_SUMMARY\](.*)", final_response, re.DOTALL)
                        
                        if h_match: 
                            hologram_text = h_match.group(1).strip()
                        if v_match: 
                            voice_text = v_match.group(1).strip()
                        else:
                            voice_text = "Data lengkap sudah saya tampilkan di hologram, Pak."

                    try:
                        import pygame
                        if not pygame.mixer.get_init(): pygame.mixer.init()
                    except: pass
                    
                    # SYNCHRONIZED EXECUTION
                    def _sync_hologram_visual():
                        self.ui.root.after(0, lambda: self.ui.set_status("SPEAKING"))
                        if hologram_text:
                            self.ui.root.after(0, lambda: self.ui.show_info_hologram(title="KNOWLEDGE BASE", text=hologram_text))
                            self.ui.root.after(0, lambda: self.ui.update_jarvis_text("Proyeksi data informasi aktif di hologram, Pak."))
                        else:
                            if action_response:
                                self.ui.root.after(0, lambda: self.ui.close_info_hologram())
                            self.ui.root.after(0, lambda: self.ui.update_jarvis_text(final_response))
                            
                            if final_response and len(final_response) > 80 and not action_response:
                                self.ui.root.after(0, lambda: self.ui.show_info_hologram(title="KNOWLEDGE BASE", text=final_response))

                    if not voice_text or len(voice_text.strip()) < 2:
                        voice_text = "Baik Pak."

                    def _speak_thread():
                        self.tts.speak(voice_text, on_start=_sync_hologram_visual)
                        if self.is_running:
                            self.ui.root.after(0, lambda: self.ui.set_status("READY"))
                    
                    threading.Thread(target=_speak_thread, daemon=True).start()

            except Exception as e:
                import traceback
                error_trace = traceback.format_exc()
                console.print(f"[red]Error Logic: {e}[/red]")
                
                # Prevent infinite loop if σ-Repair fails
                try:
                    repair_msg = self.actions.initiate_self_repair(f"LOGIC_LOOP_ERROR: {str(e)}\n{error_trace}")
                    self.ui.set_status("REPAIRING")
                    self.ui.update_jarvis_text(repair_msg)
                except:
                    console.print("[bold red]CRITICAL: PROTOCOL SIGMA FAILED.[/bold red]")
                
                time.sleep(5)
                # Restart loop instead of exiting if possible
                self.last_interact_time = time.time()
                continue

    def show_vocal_help(self):
        """Triggered via voice to show the help hologram"""
        return self.ui.show_help_hologram()

    def reminder_loop(self):
        """Background thread to monitor reminders"""
        while self.is_running:
            try:
                due_now, pre_due = self.actions.memory.get_pending_reminders()
                honorific = "sayang" if self.actions.romantic_mode else "Pak"
                
                for rid, task, cat in pre_due:
                    msg = f"Permisi {honorific}, sekedar mengingatkan 15 menit lagi masuk waktu {task}."
                    self.ui.update_jarvis_text(msg)
                    self.tts.speak(msg)
                    self.actions.memory.mark_as_notified(rid, pre=True)
                
                for rid, task, cat in due_now:
                    msg = f"Sudah waktunya {task}, {honorific}. Mari laksanakan sekarang."
                    self.ui.update_jarvis_text(msg)
                    self.tts.speak(msg)
                    self.actions.memory.mark_as_notified(rid)
                
                if datetime.datetime.now().minute == 0:
                    self.actions.memory.clear_past_reminders()
            except Exception as e:
                print(f"Reminder Loop Error: {e}")
            time.sleep(60)

    def run(self):
        logic_thread = threading.Thread(target=self.logic_loop, daemon=True)
        logic_thread.start()
        try:
            self.ui.run()
        except KeyboardInterrupt:
            self.shutdown()

if __name__ == "__main__":
    app = JarvisApp()
    app.run()
