import customtkinter as ctk
import tkinter as tk
import threading
import time

class JarvisUI:
    def __init__(self, app_instance):
        self.app = app_instance
        self.root = ctk.CTk()
        self.root.title("JARVIS Widget")
        
        # Transparent background and always on top
        self.root.attributes("-topmost", True)
        self.root.overrideredirect(True)
        self.root.attributes("-transparentcolor", "black") 
        
        # Set larger size
        self.width = 400
        self.height = 250
        
        # Calculate center position
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        center_x = int((screen_width - self.width) / 2)
        center_y = int((screen_height - self.height) / 2)
        
        self.root.geometry(f"{self.width}x{self.height}+{center_x}+{center_y}")

        # Design colors
        self.bg_color = "#1a1a1a"
        self.accent_color = "#00d2ff"
        
        self.frame = ctk.CTkFrame(self.root, fg_color=self.bg_color, corner_radius=25, border_width=3, border_color=self.accent_color)
        self.frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        # FACE SECTION (Eyes & Title)
        self.face_frame = ctk.CTkFrame(self.frame, fg_color="transparent", height=80)
        self.face_frame.pack(fill="x", pady=(10, 0))
        
        self.title_label = ctk.CTkLabel(self.face_frame, text="J.A.R.V.I.S V5", font=("Orbitron", 22, "bold"), text_color=self.accent_color)
        self.title_label.place(relx=0.5, rely=0.4, anchor="center")

        # REALISTIC EYES (Left and Right)
        # Eyebrows
        self.brow_left = ctk.CTkFrame(self.face_frame, width=35, height=4, fg_color=self.accent_color, corner_radius=2)
        self.brow_left.place(x=40, y=15)
        self.brow_right = ctk.CTkFrame(self.face_frame, width=35, height=4, fg_color=self.accent_color, corner_radius=2)
        self.brow_right.place(x=315, y=15)

        # Eye Outers
        self.eye_left = ctk.CTkFrame(self.face_frame, width=28, height=28, fg_color="#ffffff", corner_radius=14, border_width=2, border_color=self.accent_color)
        self.eye_left.place(x=43, y=25)
        self.eye_right = ctk.CTkFrame(self.face_frame, width=28, height=28, fg_color="#ffffff", corner_radius=14, border_width=2, border_color=self.accent_color)
        self.eye_right.place(x=318, y=25)

        # Pupils
        self.pupil_left = ctk.CTkFrame(self.eye_left, width=12, height=12, fg_color="#111111", corner_radius=6)
        self.pupil_left.place(relx=0.5, rely=0.5, anchor="center")
        self.pupil_right = ctk.CTkFrame(self.eye_right, width=12, height=12, fg_color="#111111", corner_radius=6)
        self.pupil_right.place(relx=0.5, rely=0.5, anchor="center")

        self.status_label = ctk.CTkLabel(self.frame, text="Sistem Inisialisasi Opsir...", font=("Roboto", 14), text_color="#aaaaaa")
        self.status_label.pack(pady=(5, 0))
        
        self.user_label = ctk.CTkLabel(self.frame, text="", font=("Roboto", 12, "italic"), text_color="#00d2ff", wraplength=350)
        self.user_label.pack(pady=(2, 0))
        
        self.jarvis_label = ctk.CTkLabel(self.frame, text="", font=("Roboto", 13, "bold"), text_color="#ffffff", wraplength=350)
        self.jarvis_label.pack(pady=(2, 5))
        
        # FREQUENCY VISUALIZER
        self.viz_container = ctk.CTkFrame(self.frame, width=320, height=50, fg_color="transparent")
        self.viz_container.pack(pady=5)
        self.bars = []
        for i in range(16):
            bar = ctk.CTkFrame(self.viz_container, width=12, height=6, fg_color=self.accent_color, corner_radius=3)
            bar.place(x=i*20 + 5, y=22)
            self.bars.append(bar)

        # Drag movement
        self.frame.bind("<ButtonPress-1>", self.start_move)
        self.frame.bind("<B1-Motion>", self.do_move)
        self.frame.bind("<ButtonRelease-1>", self.stop_move)
        
        self.is_running = True
        self.is_centered = True
        self.is_dragging = False
        import random
        self.random = random
        self.is_mini = False
        self.look_offset_x = 0
        self.look_offset_y = 0
        self.hologram_offset_x = 0
        self.hologram_offset_y = 0
        self.last_user_text = ""
        self.bar_heights = [6] * 16 
        self.current_status = "" 
        self.dashboard_window = None
        self.help_window = None

    def toggle_mini_mode(self, force_mini=None):
        """Transform Jarvis into a small circle in the corner or restore him"""
        if force_mini is not None:
            self.is_mini = force_mini
        else:
            self.is_mini = not self.is_mini

        def _apply_mini():
            sw = self.root.winfo_screenwidth()
            sh = self.root.winfo_screenheight()
            
            if self.is_mini:
                # MINI MODE: Small circle in corner
                self.width, self.height = 120, 120
                mx, my = sw - 140, sh - 140
                
                # Hide elements
                self.title_label.place_forget()
                self.brow_left.place_forget()
                self.brow_right.place_forget()
                self.eye_left.place(x=20, y=15)
                self.eye_right.place(x=70, y=15)
                self.status_label.pack_forget()
                self.user_label.pack_forget()
                self.jarvis_label.pack_forget()
                
                # Simplify visualizer
                self.viz_container.configure(width=100)
                for i, bar in enumerate(self.bars):
                    if i >= 6: bar.place_forget()
                    else: bar.place(x=i*15 + 5, y=10)
                
                self.frame.configure(corner_radius=60) # Circle
                self.root.geometry(f"120x120+{mx}+{my}")
                # Clean up holograms when hiding
                self.close_info_hologram()
            else:
                # NORMAL MODE: Restore
                self.width, self.height = 400, 250
                # Move to bottom right area but not extreme corner
                mx, my = sw - 450, sh - 350
                
                # Restore elements
                self.title_label.place(relx=0.5, rely=0.4, anchor="center")
                self.brow_left.place(x=40, y=15)
                self.brow_right.place(x=315, y=15)
                self.eye_left.place(x=43, y=25)
                self.eye_right.place(x=318, y=25)
                
                # Reset packing order
                self.viz_container.pack_forget()
                self.status_label.pack(pady=(5, 0))
                self.user_label.pack(pady=(2, 0))
                self.jarvis_label.pack(pady=(2, 5))
                
                # Restore visualizer (at bottom)
                self.viz_container.configure(width=320)
                self.viz_container.pack(pady=5)
                for i, bar in enumerate(self.bars):
                    bar.place(x=i*20 + 5, y=22)
                
                self.frame.configure(corner_radius=25)
                self.root.geometry(f"400x250+{mx}+{my}")
                
        self.root.after(0, _apply_mini)
        honorific = "sayang" if self.app.actions.romantic_mode else "Pak"
        if self.is_mini:
            return f"Siap {honorific}, saya standby di mode mini di pojok layar."
        return f"Saya kembali ke mode penuh, {honorific}."

    def get_position_description(self):
        """Know exactly where Jarvis is on the screen"""
        curr_x = self.root.winfo_x()
        curr_y = self.root.winfo_y()
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        
        # Tolerance for 'center'
        cx, cy = int((sw - self.width) / 2), int((sh - self.height) / 2)
        if abs(curr_x - cx) < 100 and abs(curr_y - cy) < 100:
            return "di tengah layar"
        
        # Borders
        if curr_x < 100: return "di sisi kiri layar"
        if curr_x > (sw - self.width - 100): return "di sisi kanan layar"
        if curr_y < 100: return "di bagian atas layar"
        if curr_y > (sh - self.height - 100): return "di bagian bawah layar"
        
        return "di posisi khusus pada layar"

    def move_to_center(self):
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = int((screen_width - self.width) / 2)
        y = int((screen_height - self.height) / 2)
        
        # Thread-safe UI update
        self.root.after(0, lambda: self.root.geometry(f"{self.width}x{self.height}+{x}+{y}"))
        
        self.is_centered = True
        honorific = "sayang" if self.app.actions.romantic_mode else "Pak"
        return f"Baik {honorific}, aku sudah pindah ke tengah layar."

    def move_to_side(self, side):
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        margin = 50
        
        if side == "left":
            x, y = margin, int((screen_height - self.height) / 2)
        elif side == "right":
            x, y = screen_width - self.width - margin, int((screen_height - self.height) / 2)
        elif side == "top":
            x, y = int((screen_width - self.width) / 2), margin
        elif side == "bottom":
            x, y = int((screen_width - self.width) / 2), screen_height - self.height - margin
        else:
            return "Sisi tidak dikenal."

        # Thread-safe UI update
        self.root.after(0, lambda: self.root.geometry(f"{self.width}x{self.height}+{x}+{y}"))
        
        self.is_centered = False
        honorific = "sayang" if self.app.actions.romantic_mode else "Pak"
        return f"Sudah aku geser ke {side}, {honorific}."

    def move_to_corner(self):
        return self.move_to_side("right") # Default behavior for opening apps

    def start_move(self, event):
        self.x = event.x
        self.y = event.y
        self.is_centered = False
        self.app.reset_interaction_timer()
        
        # Trigger response only once per drag start
        if not self.is_dragging:
            self.is_dragging = True
            honorific = "sayang" if self.app.actions.romantic_mode else "Pak"
            def _speak_move():
                if not self.app.tts.is_speaking:
                    self.app.tts.speak(f"Mau aku dipindah ke mana {honorific}?")
            threading.Thread(target=_speak_move, daemon=True).start()

    def do_move(self, event):
        deltax = event.x - self.x
        deltay = event.y - self.y
        x = self.root.winfo_x() + deltax
        y = self.root.winfo_y() + deltay
        # Keep geometry consistent during drag using thread-safe method
        self.root.after(0, lambda: self.root.geometry(f"{self.width}x{self.height}+{x}+{y}"))
        
        # STICKY HOLOGRAM: Keep hologram attached to Jarvis
        if hasattr(self, 'help_window') and self.help_window and self.help_window.winfo_exists():
            hx = x + self.hologram_offset_x
            hy = y + self.hologram_offset_y
            self.root.after(0, lambda hx=hx, hy=hy: self.help_window.geometry(f"+{hx}+{hy}") if self.help_window and self.help_window.winfo_exists() else None)

        self.app.reset_interaction_timer()

    def stop_move(self, event):
        self.is_dragging = False
        self.app.reset_interaction_timer()

    def update_status(self, text, color=None):
        self.current_status = text.lower() # Sync status to local cache
        def _update():
            self.status_label.configure(text=text)
            if color:
                self.status_label.configure(text_color=color)
        self.root.after(0, _update)

    def set_status(self, mode):
        """Predefined status modes with colors"""
        if mode == "LISTENING":
            self.update_status("Mendengarkan Pak...", "#00d2ff")
        elif mode == "THINKING":
            self.update_status("Memproses...", "#ffa500")
        elif mode == "SPEAKING":
            self.update_status("Berbicara...", "#ff00ff")
        elif mode == "ACTING":
            self.update_status("Melaksanakan...", "#00d2ff")
        elif mode == "VISIONING":
            self.update_status("Ocular Vision Aktif...", "#ffc300") # Gold for vision
        elif mode == "REPAIRING":
            self.update_status("Protokol Sigma: Perbaikan...", "#ff0000") # Red for repair
        elif mode == "READY":
            self.update_status("Mendengarkan Pak...", "#00d2ff")
        else:
            self.update_status("Standby", "#aaaaaa")

    def update_user_text(self, text):
        self.last_user_text = text # Store for contextual actions
        def _update():
            display_text = f"Anda: \"{text}\"" if text else ""
            self.user_label.configure(text=display_text)
        self.root.after(0, _update)

    def update_jarvis_text(self, text):
        def _update():
            display_text = f"Jarvis: {text}" if text else ""
            self.jarvis_label.configure(text=display_text)
        self.root.after(0, _update)

    def animate_visualizer(self):
        if not self.is_running: return
        
        # Check status from cache safely
        status = self.current_status
        is_speaking = "berbicara" in status
        is_thinking = any(x in status for x in ["memproses", "berpikir"])
        
        # Power of pulsation
        activity = 4.0 if is_speaking else (1.5 if is_thinking else 0)
            
        for i, bar in enumerate(self.bars):
            if activity > 0:
                # Target height based on activity (Center bars are usually more active)
                # distance from center (7.5)
                dist = abs(i - 7.5)
                multiplier = activity * (1.2 if dist < 3 else 0.8)
                target_h = self.random.randint(8, int(15 * multiplier))
                
                # Interpolate for smoothness
                self.bar_heights[i] = self.bar_heights[i] + (target_h - self.bar_heights[i]) * 0.4
            else:
                # Calm state (flat line breathing)
                import math
                t = time.time() * 2
                self.bar_heights[i] = 6 + math.sin(t + i*0.5) * 2
            
            h = int(self.bar_heights[i])
            y_pos = (50 - h) / 2
            bar.configure(height=h)
            bar.place(y=y_pos)
        
        # Reduced refresh rate to 100ms to save CPU for core logic
        self.root.after(100, self.animate_visualizer)

    def animate_eyes(self):
        if not self.is_running: return
        
        status = self.current_status
        is_listening = any(x in status for x in ["mendengar", "mendikte"])
        
        # Random Blink (Higher chance when active)
        blink_chance = 0.90 if is_listening else 0.96
        if self.random.random() > blink_chance: 
            self.eye_left.configure(height=2, corner_radius=1)
            self.eye_right.configure(height=2, corner_radius=1)
            self.pupil_left.place_forget()
            self.pupil_right.place_forget()
            self.brow_left.place(y=28)
            self.brow_right.place(y=28)
            self.root.after(120, self.open_eyes)
            next_delay = 100
        else:
            # Look Around Movement
            if self.random.random() > 0.8:
                self.look_offset_x = self.random.choice([-4, -2, 0, 2, 4])
                self.look_offset_y = self.random.choice([-3, 0, 3])
                self.pupil_left.place(relx=0.5, rely=0.5, x=self.look_offset_x, y=self.look_offset_y, anchor="center")
                self.pupil_right.place(relx=0.5, rely=0.5, x=self.look_offset_x, y=self.look_offset_y, anchor="center")
            
            # Brow Dynamics
            if is_listening:
                target_y = 10 + self.random.randint(-2, 2)
            else:
                target_y = 15 + self.random.randint(-1, 1)
                
            self.brow_left.place(y=target_y)
            self.brow_right.place(y=target_y)
            next_delay = self.random.randint(400, 1500)

        self.root.after(next_delay, self.animate_eyes)

    def open_eyes(self):
        if not self.is_running: return
        self.eye_left.configure(height=28, corner_radius=14)
        self.eye_right.configure(height=28, corner_radius=14)
        self.pupil_left.place(relx=0.5, rely=0.5, x=self.look_offset_x, y=self.look_offset_y, anchor="center")
        self.pupil_right.place(relx=0.5, rely=0.5, x=self.look_offset_x, y=self.look_offset_y, anchor="center")
        self.brow_left.place(y=15)
        self.brow_right.place(y=15)

    def run(self):
        self.animate_visualizer()
        self.animate_eyes()
        self.root.mainloop()

    def toggle_dashboard(self):
        """Show or hide the holographic dashboard"""
        if self.dashboard_window and self.dashboard_window.winfo_exists():
            try:
                # Clear all callbacks first
                self.root.after_cancel(self.dash_update_id) if hasattr(self, 'dash_update_id') else None
                self.dashboard_window.destroy()
            except: pass
            self.dashboard_window = None
            return "Hologram Dashboard dinonaktifkan, Pak."
        
        self.show_dashboard()
        return "Mengaktifkan protokol Hologram Dashboard. Semua sistem terpantau normal, Pak."

    def show_dashboard(self):
        """Massive IRON MAN Style HUD - Stable implementation using standard TK parts"""
        import psutil
        import datetime
        import platform
        import random
        import tkinter as tk
        
        # Dashboard Size & Position: FULL SCREEN
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        
        # Using tk.Toplevel for STABILITY
        dash = tk.Toplevel(self.root)
        dash.title("JARVIS HUD")
        dash.overrideredirect(True)
        dash.attributes("-topmost", True)
        
        # Black is the transparency color
        dash.configure(bg="black")
        try:
            dash.attributes("-transparentcolor", "black")
        except: pass
            
        dash.geometry(f"{sw}x{sh}+0+0")
        
        # Main Canvas for effects
        canvas = tk.Canvas(dash, bg="black", highlightthickness=0)
        canvas.pack(fill="both", expand=True)

        # Move Jarvis to Center
        self.move_to_center()

        # Design Language
        f_font = ("Orbitron", 10, "bold")
        d_font = ("Consolas", 8)
        cyan = self.accent_color
        
        def draw_hud_box(x, y, w, h, title):
            # Outer Frame
            canvas.create_rectangle(x, y, x+w, y+h, outline=cyan, width=1)
            # Title Bar
            canvas.create_rectangle(x, y-20, x+w, y, fill=cyan)
            canvas.create_text(x+5, y-10, text=title, fill="black", font=f_font, anchor="w")
            # Corner accents
            canvas.create_line(x-5, y-25, x+15, y-25, fill=cyan, width=2)
            canvas.create_line(x-5, y-25, x-5, y+5, fill=cyan, width=2)
            
            # Content Text Holder
            txt_box = tk.Text(dash, bg="#050505", fg=cyan, font=d_font, borderwidth=0, highlightthickness=0)
            txt_box.place(x=x+2, y=y+2, width=w-4, height=h-4)
            return txt_box

        # --- PANELS DISTRIBUTION (Filling 4 Corners) ---
        # 1. TOP LEFT: System Monitor
        p_sys = draw_hud_box(50, 70, 250, 200, "CORE MONITOR")
        # 2. TOP RIGHT: Env Data
        p_env = draw_hud_box(sw-300, 70, 250, 200, "ENV_PROTOCOL")
        # 3. BOTTOM LEFT: Network Stream
        p_net = draw_hud_box(50, sh-270, 250, 200, "NETWORK_LOG")
        # 4. BOTTOM RIGHT: Security Scanning
        p_sec = draw_hud_box(sw-300, sh-270, 250, 200, "SENTINEL_SCAN")

        # --- Center Clock ---
        c_time = canvas.create_text(sw//2, 120, text="00:00:00", fill=cyan, font=("Orbitron", 80, "bold"))
        c_date = canvas.create_text(sw//2, 190, text="---", fill="#777777", font=("Orbitron", 20))

        # Data Pool
        code_pool = [
            "0x7FFD2B84", "LINK_ACTIVE", "SCAN_PORT:80", "ENCRYPT:RSA",
            "THREAD_V5_RUN", "RAM_PAGE_WRITE", "UDP_PACKET_RECV", "SYS_ALIVE",
            "SBC_BRIGHT_CTL", "TTS_GEN_START", "AI_QUERY_FETCH", "HUD_UPDATE_OK"
        ]

        def update():
            if not dash.winfo_exists(): return
            now = datetime.datetime.now()
            
            # Update Clock
            canvas.itemconfig(c_time, text=now.strftime("%H:%M:%S"))
            canvas.itemconfig(c_date, text=now.strftime("%A, %d %B %Y").upper())
            
            # 1. System Info
            cpu = psutil.cpu_percent()
            bat_sensor = psutil.sensors_battery()
            bat = bat_sensor.percent if bat_sensor else 100
            ram = psutil.virtual_memory().percent
            sys_text = f"CPU LOAD: {cpu}%\nRAM LOAD: {ram}%\nBATTERY : {bat}%\n\nSTATUS  : OPTIMIZED\nCORE    : V5_HUD\nUPTIME  : STABLE"
            p_sys.delete("1.0", "end")
            p_sys.insert("1.0", sys_text)
            
            # 2. Env Data (Simulated for HUD look)
            env_text = f"ZONE: WIB+7\nLOC: {platform.node()}\nOS: {platform.system()}\nREL: {platform.release()}\n\nSCANNING ENVIRONMENT...\nSIGNAL: 100%"
            p_env.delete("1.0", "end")
            p_env.insert("1.0", env_text)

            # 3 & 4. Scrolling Effects
            for p in [p_net, p_sec]:
                if random.random() > 0.4:
                    p.insert("end", f"> {random.choice(code_pool)}\n")
                    p.see("end")
                    if float(p.index("end-1c")) > 15: p.delete("1.0", "2.0")

            # Matrix Background Rain
            canvas.delete("rain")
            for _ in range(30):
                rx, ry = random.randint(0, sw), random.randint(0, sh)
                canvas.create_text(rx, ry, text=random.choice(code_pool), fill="#001a1a", font=d_font, tags="rain")

            self.dash_update_id = dash.after(500, update)
            
        self.dashboard_window = dash
        update()

    def close_info_hologram(self):
        """Programmatic way to hide the hologram from other actions"""
        if self.help_window and self.help_window.winfo_exists():
            self.help_window.destroy()
            self.help_window = None
            return True
        return False

    def show_info_hologram(self, title="KNOWLEDGE BASE", text="", typing=True):
        """Dynamic hologram to display either commands or AI knowledge with typing effect"""
        if self.help_window and self.help_window.winfo_exists() and not text:
            self.close_info_hologram()
            return "Hologram saya tutup, Pak."

        if not text:
            # Default to command list
            title = "SYSTEM COMMANDS"
            text = (
                "[SISTEM]\n> Buka [Aplikasi]\n> Tutup / Minimize\n> Layar\n\n"
                "[MEDIA]\n> Putar [Lagu]\n> Spotify\n> Volume +/- / Bisu\n\n"
                "[CERDAS]\n> Screenshot\n> Baca Layar\n> Vision\n> Dashboard\n\n"
                "[MEMORI]\n> Ingatkan [Jam]\n> Jadwal Sholat\n> Cuaca\n\n"
                "[KONTROL]\n> Geser Kiri/Kanan\n> Tidur / Keluar"
            )

        # 1. POSITIONING LOGIC
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        jx, jy = self.root.winfo_x(), self.root.winfo_y()
        
        card_w = 420
        # Adaptive Height: Shrinks for short text, grows for long ones
        # Estimate height: Line breaks + char wrap count
        content_lines = text.count('\n') + (len(text) // 38) + 2
        card_h = min(sh - 150, max(220, (content_lines * 19) + 110))
        
        gap = 120
        total_hw = card_w + gap
        
        # Determine side (Right priority)
        if jx + self.width + total_hw < sw - 50:
            side, hx, hy = "right", jx + self.width, jy - 150
        elif jx - total_hw > 50:
            side, hx, hy = "left", jx - total_hw, jy - 150
        else:
            jx, jy = 50, int((sh - self.height) / 2)
            self.root.geometry(f"{self.width}x{self.height}+{jx}+{jy}")
            self.root.update()
            side, hx, hy = "right", jx + self.width, jy - 150
            self.is_centered = False
        
        # Calculate and store offsets for sticky movement
        self.hologram_offset_x = hx - jx
        self.hologram_offset_y = hy - jy

        # 2. WINDOW INITIALIZATION
        if self.help_window and self.help_window.winfo_exists():
            help_win = self.help_window
            for child in help_win.winfo_children(): child.destroy()
        else:
            help_win = tk.Toplevel(self.root)
            help_win.overrideredirect(True)
            help_win.attributes("-topmost", True)
            self.help_window = help_win

        trans_color = "#000001"
        help_win.configure(bg=trans_color)
        try: help_win.attributes("-transparentcolor", trans_color)
        except: pass
        help_win.geometry(f"{total_hw}x{card_h + 100}+{hx}+{hy}")

        canvas = tk.Canvas(help_win, bg=trans_color, highlightthickness=0)
        canvas.pack(fill="both", expand=True)

        cyan, card_bg = self.accent_color, "#111111"

        # 3. PROJECTION BEAM (Relative to Side)
        if side == "right":
            # Start from Bottom-Right corner area of Jarvis
            start_x, start_y = 0, 150 + self.height - 40
            dest_x, dest_top, dest_bottom = gap, 50, card_h + 50
        else:
            # Start from Bottom-Left corner area of Jarvis
            start_x, start_y = total_hw, 150 + self.height - 40
            dest_x, dest_top, dest_bottom = card_w, 50, card_h + 50

        canvas.create_polygon(start_x, start_y, dest_x, dest_top, dest_x, dest_bottom, fill="#002233", stipple="gray25")
        canvas.create_line(start_x, start_y, dest_x, dest_top, fill=cyan, width=1, dash=(4, 2))
        canvas.create_line(start_x, start_y, dest_x, dest_bottom, fill=cyan, width=1, dash=(4, 2))

        # 4. CARD FRAME
        card_start_x = gap if side == "right" else 0
        canvas.create_rectangle(card_start_x, 50, card_start_x + card_w, card_h + 50, fill=card_bg, outline=cyan, width=2)
        canvas.create_rectangle(card_start_x+5, 55, card_start_x+card_w-5, 85, fill="#1a1a1a", outline="")
        canvas.create_text(card_start_x + (card_w//2), 70, text=title, fill=cyan, font=("Orbitron", 12, "bold"))
        
        # 5. TYPING ANIMATION ENGINE
        # Calculate optimal font size based on text length
        f_size = 10
        if len(text) > 700: f_size = 9
        if len(text) > 1200: f_size = 8
        
        text_id = canvas.create_text(
            card_start_x + 25, 110, 
            text="", fill="#00d2ff", 
            font=("Consolas", f_size), 
            anchor="nw", 
            width=card_w-50
        )

        def _type_writer(full_text, current_idx=0):
            if not help_win.winfo_exists() or self.help_window != help_win: return
            if current_idx <= len(full_text):
                canvas.itemconfig(text_id, text=full_text[:current_idx] + "█")
                # Scale speed: ultra fast for massive data
                speed = 5 if len(full_text) < 400 else (2 if len(full_text) < 1200 else 1)
                help_win.after(speed, lambda: _type_writer(full_text, current_idx + 1))
            else:
                canvas.itemconfig(text_id, text=full_text)

        if typing:
            _type_writer(text)
        else:
            canvas.itemconfig(text_id, text=text)

        # Force focus back to main JARVIS to ensure responsiveness
        # And ensure the help window doesn't take focus
        self.root.after(100, self.root.focus_force)
        
        # Footer & Decoration
        footer_y = card_h + 35
        canvas.create_text(card_start_x + (card_w//2), footer_y, text="NEURAL DATA STREAM ACTIVE", fill="#444444", font=("Orbitron", 7))
        
        return f"Proyeksi data informasi aktif, Pak."

    def show_help_hologram(self):
        """Compatibility wrapper"""
        return self.show_info_hologram()

    def close(self):
        self.is_running = False
        if self.dashboard_window: self.dashboard_window.destroy()
        self.root.destroy()
