import os
import asyncio
import edge_tts
import pygame
import time
import uuid
import threading
from dotenv import load_dotenv

load_dotenv()

class VoiceEngine:
    def __init__(self):
        self.voice = "id-ID-ArdiNeural"
        self.rate = "+0%"
        pygame.mixer.init()
        # Use absolute path to prevent "File not found" errors
        self.tmp_dir = os.path.abspath("temp_voice")
        if not os.path.exists(self.tmp_dir):
            os.makedirs(self.tmp_dir)
        
        self.is_speaking = False
        
        # PERSISTENT LOOP OPTIMIZATION
        self.loop = asyncio.new_event_loop()
        self.thread = threading.Thread(target=self._run_loop, daemon=True)
        self.thread.start()

    def _run_loop(self):
        asyncio.set_event_loop(self.loop)
        self.loop.run_forever()

    async def _generate_audio_coro(self, text, file_path):
        communicate = edge_tts.Communicate(text, self.voice, rate=self.rate)
        await communicate.save(file_path)

    def speak(self, text, on_start=None):
        if not text: return
        self.is_speaking = True
        
        file_name = f"{uuid.uuid4()}.mp3"
        file_path = os.path.join(self.tmp_dir, file_name)
        
        try:
            # Submit to persistent loop
            max_retries = 2
            generate_success = False
            
            for attempt in range(max_retries + 1):
                try:
                    future = asyncio.run_coroutine_threadsafe(
                        self._generate_audio_coro(str(text), file_path), 
                        self.loop
                    )
                    # Smaller initial timeout for faster retries on stall
                    timeout = 15 if attempt == 0 else 30
                    future.result(timeout=timeout)
                    
                    if os.path.exists(file_path) and os.path.getsize(file_path) > 0:
                        generate_success = True
                        break
                except Exception as e:
                    if attempt == max_retries: raise e
                    print(f"[TTS] Generation Stall. Retrying... ({attempt+1})")
                    time.sleep(0.5)
            
            if not generate_success:
                print("[TTS] Failed to generate audio after retries.")
                return False

            # PLAYBACK
            if not os.path.exists(file_path):
                print(f"[TTS] Missing file: {file_path}")
                return False

            # Small delay for Windows file system synchronization
            time.sleep(0.3)
            
            # Sub-retry for loading (in case of lock)
            load_success = False
            for load_attempt in range(5):
                try:
                    pygame.mixer.music.load(file_path)
                    load_success = True
                    break
                except:
                    time.sleep(0.1)
            
            if not load_success:
                print(f"[TTS] Pygame failed to load {file_path}")
                return False
            
            # TRIGGER CALLBACK (e.g. show hologram exactly when audio starts)
            if on_start:
                on_start()
                
            pygame.mixer.music.play()
            
            was_interrupted = False
            while pygame.mixer.music.get_busy():
                if not self.is_speaking: # Set to False by stop()
                    was_interrupted = True
                    break
                time.sleep(0.05) 
                
            pygame.mixer.music.unload()
            # Fast cleanup
            threading.Thread(target=self._safe_remove, args=(file_path,), daemon=True).start()
            return not was_interrupted
            
        except Exception as e:
            import traceback
            error_details = traceback.format_exc()
            print(f"TTS Error [Detail]: {error_details}")
            if "Permission denied" in str(e):
                self._emergency_cleanup()
            return False
        finally:
            self.is_speaking = False

    def _emergency_cleanup(self):
        import shutil
        try:
            shutil.rmtree(self.tmp_dir)
            os.makedirs(self.tmp_dir)
        except: pass

    def _safe_remove(self, path):
        try:
            time.sleep(1.5)
            if os.path.exists(path):
                os.remove(path)
        except: pass

    def stop(self):
        try:
            self.is_speaking = False # Immediately trigger loop break
            if pygame.mixer.music.get_busy():
                pygame.mixer.music.stop()
                pygame.mixer.music.unload()
        except: pass

if __name__ == "__main__":
    v = VoiceEngine()
    v.speak("Tes suara satu dua tiga.")
