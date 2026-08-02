#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Red Hole - Multi-Platform Video Downloader
YouTube, VK, OK, X, Facebook və başqa platformalardan MP4 videonları yükləyir
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import os
import subprocess
import sys
from pathlib import Path

# yt-dlp quraşdırmaq
try:
    import yt_dlp
except ImportError:
    print("yt-dlp quraşdırılır...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "yt-dlp", "-q"])
    import yt_dlp


class VideoDownloader:
    def __init__(self, root):
        self.root = root
        self.root.title("Red Hole - Video Downloader")
        self.root.geometry("700x500")
        self.root.resizable(True, True)
        
        # Rəng şeması
        self.bg_color = "#1a1a1a"
        self.fg_color = "#ffffff"
        self.accent_color = "#ff0000"
        
        self.root.configure(bg=self.bg_color)
        
        # Stillar
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TLabel', background=self.bg_color, foreground=self.fg_color)
        style.configure('TButton', background=self.bg_color, foreground=self.fg_color)
        style.configure('TEntry', fieldbackground="#2a2a2a", foreground=self.fg_color)
        
        self.downloading = False
        self.download_folder = str(Path.home() / "Downloads")
        
        self.create_widgets()
        self.check_dependencies()
    
    def create_widgets(self):
        """UI Elementlərini yarat"""
        
        # Başlıq
        title_label = ttk.Label(
            self.root, 
            text="🎥 RED HOLE - Video Downloader",
            font=("Arial", 16, "bold")
        )
        title_label.pack(pady=10)
        
        # Video Linki Frame
        link_frame = ttk.Frame(self.root)
        link_frame.pack(padx=20, pady=10, fill="x")
        
        ttk.Label(link_frame, text="Video Linki:").pack(anchor="w")
        self.url_entry = ttk.Entry(link_frame, width=60)
        self.url_entry.pack(fill="x", pady=5)
        self.url_entry.insert(0, "https://")
        
        # Qeyd
        note_label = ttk.Label(
            link_frame,
            text="Dəstəklənən: YouTube, TikTok, Instagram, Facebook, VK, OK, X, və s.",
            font=("Arial", 8),
            foreground="#888888"
        )
        note_label.pack(anchor="w")
        
        # Yüklə Qovluğu Frame
        folder_frame = ttk.Frame(self.root)
        folder_frame.pack(padx=20, pady=10, fill="x")
        
        ttk.Label(folder_frame, text="Yüklə Qovluğu:").pack(anchor="w")
        
        folder_subframe = ttk.Frame(folder_frame)
        folder_subframe.pack(fill="x", pady=5)
        
        self.folder_entry = ttk.Entry(folder_subframe, width=50)
        self.folder_entry.pack(side="left", fill="x", expand=True)
        self.folder_entry.insert(0, self.download_folder)
        
        browse_btn = ttk.Button(folder_subframe, text="Seç", command=self.browse_folder)
        browse_btn.pack(side="left", padx=5)
        
        # Seçeneklər Frame
        options_frame = ttk.Frame(self.root)
        options_frame.pack(padx=20, pady=10, fill="x")
        
        self.audio_var = tk.BooleanVar()
        audio_check = ttk.Checkbutton(
            options_frame,
            text="Yalnız Səsi Yüklə (MP3)",
            variable=self.audio_var
        )
        audio_check.pack(anchor="w")
        
        self.best_var = tk.BooleanVar(value=True)
        best_check = ttk.Checkbutton(
            options_frame,
            text="Ən Yaxşı Keyfiyyət",
            variable=self.best_var
        )
        best_check.pack(anchor="w")
        
        # Status Frame
        status_frame = ttk.Frame(self.root)
        status_frame.pack(padx=20, pady=10, fill="x")
        
        self.status_label = ttk.Label(status_frame, text="Hazır", foreground="#00ff00")
        self.status_label.pack(anchor="w")
        
        # Progress Bar
        self.progress = ttk.Progressbar(
            self.root,
            mode='indeterminate',
            length=400
        )
        self.progress.pack(padx=20, pady=5, fill="x")
        
        # Düymələr Frame
        button_frame = ttk.Frame(self.root)
        button_frame.pack(pady=20)
        
        self.download_btn = ttk.Button(
            button_frame,
            text="📥 Yükləməni Başlat",
            command=self.start_download
        )
        self.download_btn.pack(side="left", padx=5)
        
        cancel_btn = ttk.Button(
            button_frame,
            text="❌ Ləğv Et",
            command=self.cancel_download
        )
        cancel_btn.pack(side="left", padx=5)
        
        # Log Area
        log_frame = ttk.Frame(self.root)
        log_frame.pack(padx=20, pady=10, fill="both", expand=True)
        
        ttk.Label(log_frame, text="Yüklə Tarixçəsi:").pack(anchor="w")
        
        self.log_text = tk.Text(
            log_frame,
            height=8,
            width=70,
            bg="#2a2a2a",
            fg="#00ff00",
            font=("Courier", 9)
        )
        self.log_text.pack(fill="both", expand=True, pady=5)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(log_frame, orient="vertical", command=self.log_text.yview)
        scrollbar.pack(side="right", fill="y")
        self.log_text.config(yscrollcommand=scrollbar.set)
    
    def log(self, message):
        """Log mesajı əlavə et"""
        self.log_text.insert("end", message + "\n")
        self.log_text.see("end")
        self.root.update()
    
    def browse_folder(self):
        """Qovluq seçim dialoqu"""
        folder = filedialog.askdirectory(initialdir=self.download_folder)
        if folder:
            self.download_folder = folder
            self.folder_entry.delete(0, "end")
            self.folder_entry.insert(0, folder)
    
    def check_dependencies(self):
        """yt-dlp quraşdırılıb yoxla"""
        try:
            import yt_dlp
            self.log("✅ yt-dlp hazır!")
        except ImportError:
            self.log("⚠️ yt-dlp quraşdırılır...")
            messagebox.showinfo("Quraşdırma", "Birinci istifadə üçün yt-dlp quraşdırılır. Gözləyin...")
    
    def start_download(self):
        """Yükləməni başlat"""
        url = self.url_entry.get().strip()
        
        if not url or url == "https://":
            messagebox.showwarning("Xəta", "Lütfən video linkini daxil edin!")
            return
        
        if not os.path.exists(self.download_folder):
            messagebox.showerror("Xəta", "Qovluq mövcud deyil!")
            return
        
        self.downloading = True
        self.download_btn.config(state="disabled")
        self.progress.start()
        
        # Ayrı thread-də yüklə
        thread = threading.Thread(target=self.download_video, args=(url,), daemon=True)
        thread.start()
    
    def download_video(self, url):
        """Video yüklə (thread-də işləyir)"""
        try:
            self.status_label.config(text="⏳ Yüklənir...", foreground="#ffff00")
            self.log(f"📥 Yüklənməyə başlanıldı: {url}")
            
            # yt-dlp parametrləri
            ydl_opts = {
                'format': 'best[ext=mp4]/best',
                'outtmpl': os.path.join(self.download_folder, '%(title)s.%(ext)s'),
                'quiet': False,
                'no_warnings': False,
            }
            
            # Seçənəklər
            if self.audio_var.get():
                ydl_opts['format'] = 'bestaudio/best'
                ydl_opts['postprocessors'] = [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }]
                self.log("🔊 Səs-yalnız mod aktiv")
            
            # Yüklənmə funksiyası
            def log_hook(d):
                if d['status'] == 'downloading':
                    percent = d.get('_percent_str', 'N/A')
                    speed = d.get('_speed_str', 'N/A')
                    eta = d.get('_eta_str', 'N/A')
                    self.log(f"⬇️ {percent} - Sürət: {speed} - ETA: {eta}")
                elif d['status'] == 'finished':
                    self.log("✅ Yüklənmə tamamlandı, emal edilir...")
            
            ydl_opts['progress_hooks'] = [log_hook]
            
            # Video yüklə
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                video_title = info.get('title', 'Video')
            
            self.status_label.config(text="✅ Tamamlandı!", foreground="#00ff00")
            self.log(f"✅ '{video_title}' uğurla yükləndi!")
            messagebox.showinfo("Uğur", f"Video yüklənməsi tamamlandı!\n\n{video_title}")
        
        except Exception as e:
            error_msg = str(e)
            self.status_label.config(text="❌ Xəta baş verdi", foreground="#ff0000")
            self.log(f"❌ Xəta: {error_msg}")
            messagebox.showerror("Xəta", f"Yüklənmə uğursuz:\n{error_msg}")
        
        finally:
            self.downloading = False
            self.progress.stop()
            self.download_btn.config(state="normal")
    
    def cancel_download(self):
        """Yükləməni ləğv et"""
        if self.downloading:
            self.downloading = False
            self.status_label.config(text="❌ Ləğv edildi", foreground="#ff0000")
            self.log("⚠️ Yüklənmə ləğv edildi")
        else:
            self.root.quit()


def main():
    root = tk.Tk()
    app = VideoDownloader(root)
    root.mainloop()


if __name__ == "__main__":
    main()