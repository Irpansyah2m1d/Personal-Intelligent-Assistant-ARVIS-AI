import speech_recognition as sr
import os
import tempfile
from core.ai import GroqAI

class SpeechToText:
    def __init__(self, ai_engine: GroqAI, on_processing=None):
        self.recognizer = sr.Recognizer()
        self.ai = ai_engine
        self.on_processing = on_processing
        self.mic_index = self._find_mic_index()
        
        # Adjust for ambient noise once
        try:
            with sr.Microphone(device_index=self.mic_index) as source:
                print(f"System Warming Up (Mic: {self.mic_index})...")
                self.recognizer.adjust_for_ambient_noise(source, duration=0.8)
        except:
            print("Warning: Could not adjust for ambient noise.")

    def _find_mic_index(self):
        """Try to find a real microphone and avoid system loopbacks like 'Stereo Mix'"""
        import pyaudio
        p = pyaudio.PyAudio()
        try:
            device_count = p.get_device_count()
            # Priority 1: Specifically named microphones
            for i in range(device_count):
                info = p.get_device_info_by_index(i)
                name = info.get('name', '').lower()
                if info.get('maxInputChannels') > 0:
                    # Avoid loopbacks
                    if any(x in name for x in ['stereo mix', 'wave out', 'what u hear', 'loopback', 'monitor']):
                        continue
                    # Prefer dedicated mics
                    if any(x in name for x in ['mic', 'micro', 'audio input', 'han-free']):
                        return i
            
            # Priority 2: First device with input
            for i in range(device_count):
                if p.get_device_info_by_index(i).get('maxInputChannels') > 0:
                    return i
        except:
            pass
        finally:
            p.terminate()
        return None # Default to sr.Microphone() default

    def listen(self, phrase_limit=15, pause_threshold=1.5):
        """
        phrase_limit: Max duration of a single phrase in seconds
        pause_threshold: Seconds of silence after speech to consider it finished
        """
        
        with sr.Microphone(device_index=self.mic_index) as source:
            try:
                # AURAL SHIELD: If Jarvis is speaking, the mic should be much less sensitive 
                # to prevent picking up its own voice (Echo Suppression)
                if hasattr(self, 'tts_engine') and self.tts_engine.is_speaking:
                    # MODERATE ECHO SUPPRESSION: Allow hearing mid-speech
                    self.recognizer.energy_threshold = 4000 
                    self.recognizer.dynamic_energy_threshold = False
                else:
                    self.recognizer.energy_threshold = 300
                    self.recognizer.dynamic_energy_threshold = True
                
                self.recognizer.dynamic_energy_ratio = 1.5
                
                # TIMING: Ultra-snappy mode (0.5s corresponds to human conversation gaps)
                self.recognizer.pause_threshold = 0.5 
                self.recognizer.non_speaking_duration = 0.1 
                self.recognizer.phrase_threshold = 0.1 
                
                # LISTEN
                audio = self.recognizer.listen(source, timeout=None, phrase_time_limit=phrase_limit)
                
                # SIGNAL: Immediately show 'Processing' so user knows we heard them
                if self.on_processing:
                    self.on_processing()
                
                with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp_file:
                    tmp_file.write(audio.get_wav_data())
                    tmp_path = tmp_file.name
                
                # TRANSCRIBE (The "Thinking" part)
                text = self.ai.transcribe(tmp_path)
                
                if os.path.exists(tmp_path):
                    os.remove(tmp_path)
                    
                return text.strip()
            except Exception as e:
                return ""

if __name__ == "__main__":
    ai = GroqAI()
    stt = SpeechToText(ai)
    print(f"Hasil: {stt.listen()}")
