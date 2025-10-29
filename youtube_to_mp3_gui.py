import os
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import yt_dlp
import time

APP_TITLE = "YouTube Downloader (MP3 / MP4)"

class YTDLGui:
    def __init__(self, root):
        self.root = root
        root.title(APP_TITLE)
        root.geometry("650x500")
        root.resizable(False, False)

        frm = ttk.Frame(root, padding=10)
        frm.pack(fill="both", expand=True)

        # URL
        ttk.Label(frm, text="วางลิงก์ YouTube:").grid(column=0, row=0, sticky="w")
        self.url_var = tk.StringVar()
        ttk.Entry(frm, textvariable=self.url_var, width=75).grid(column=0, row=1, columnspan=3, sticky="w")

        # Output folder
        ttk.Label(frm, text="โฟลเดอร์ปลายทาง:").grid(column=0, row=2, sticky="w", pady=(8,0))
        self.outdir_var = tk.StringVar(value=os.path.expanduser("~"))
        ttk.Entry(frm, textvariable=self.outdir_var, width=56).grid(column=0, row=3, sticky="w")
        ttk.Button(frm, text="เลือก...", command=self.choose_folder).grid(column=1, row=3, sticky="w", padx=5)

        # Format selection
        ttk.Label(frm, text="เลือกประเภทไฟล์:").grid(column=0, row=4, sticky="w", pady=(8,0))
        self.format_var = tk.StringVar(value="mp3")
        ttk.Combobox(frm, textvariable=self.format_var, values=["mp3", "mp4"], width=10, state="readonly")\
            .grid(column=0, row=5, sticky="w")

        # Quality selection
        ttk.Label(frm, text="เลือกคุณภาพวีดีโอ:").grid(column=1, row=4, sticky="w", pady=(8,0))
        self.quality_var = tk.StringVar(value="max")
        ttk.Combobox(frm, textvariable=self.quality_var, values=["max", "1080p", "720p", "480p", "360p"], width=10, state="readonly")\
            .grid(column=1, row=5, sticky="w")

        # Download button
        self.download_btn = ttk.Button(frm, text="ดาวน์โหลด", command=self.start_download_thread)
        self.download_btn.grid(column=0, row=6, pady=12, sticky="w")

        # Progress bar
        self.progress = ttk.Progressbar(frm, orient="horizontal", length=560, mode="determinate")
        self.progress.grid(column=0, row=7, columnspan=3, pady=6)

        self.status_var = tk.StringVar(value="พร้อม")
        ttk.Label(frm, textvariable=self.status_var).grid(column=0, row=8, sticky="w")

        # Log area
        ttk.Label(frm, text="Log:").grid(column=0, row=9, sticky="w")
        self.log_box = scrolledtext.ScrolledText(frm, width=76, height=10, state="disabled", wrap="word")
        self.log_box.grid(column=0, row=10, columnspan=3)

    def choose_folder(self):
        d = filedialog.askdirectory(initialdir=self.outdir_var.get())
        if d:
            self.outdir_var.set(d)

    def log(self, text):
        self.log_box.configure(state="normal")
        self.log_box.insert("end", f"[{time.strftime('%H:%M:%S')}] {text}\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")

    def start_download_thread(self):
        url = self.url_var.get().strip()
        if not url:
            messagebox.showwarning("ไม่มี URL", "กรุณาวางลิงก์ YouTube ก่อน")
            return

        threading.Thread(target=self.download_worker, args=(url,), daemon=True).start()

    def download_worker(self, url):
        self.progress["value"] = 0
        self.status_var.set("กำลังดาวน์โหลด...")
        self.log(f"เริ่มดาวน์โหลด: {url}")

        outdir = self.outdir_var.get()
        file_format = self.format_var.get()
        quality = self.quality_var.get()

        # Format settings
        postprocessors = []
        if file_format == "mp3":
            postprocessors = [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }]
            ytd_format = "bestaudio/best"
        else:
            # Video MP4 quality selector
            quality_map = {
                "max": "bestvideo+bestaudio/best",
                "1080p": "bestvideo[height<=1080]+bestaudio/best",
                "720p": "bestvideo[height<=720]+bestaudio/best",
                "480p": "bestvideo[height<=480]+bestaudio/best",
                "360p": "bestvideo[height<=360]+bestaudio/best",
            }
            ytd_format = quality_map.get(quality, "bestvideo+bestaudio/best")

        opts = {
            "format": ytd_format,
            "outtmpl": os.path.join(outdir, "%(title)s.%(ext)s"),
            "noplaylist": True,
            "postprocessors": postprocessors,
            "progress_hooks": [self.hook],
            "quiet": True
        }

        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                ydl.download([url])

            self.progress["value"] = 100
            self.status_var.set("เสร็จสิ้น ✅")
            self.log("ดาวน์โหลดเสร็จสิ้น")
            messagebox.showinfo("สำเร็จ", "ดาวน์โหลดเสร็จสิ้น!")

        except Exception as e:
            self.status_var.set("เกิดข้อผิดพลาด ❌")
            self.log(str(e))
            messagebox.showerror("Error", str(e))

    def hook(self, d):
        if d['status'] == 'downloading':
            try:
                percent = d['downloaded_bytes'] / d['total_bytes'] * 100
                self.progress["value"] = percent
                self.status_var.set(f"กำลังดาวน์โหลด... {percent:.1f}%")
            except:
                pass
        elif d['status'] == 'finished':
            self.status_var.set("กำลังแปลงไฟล์...")

def main():
    root = tk.Tk()
    app = YTDLGui(root)
    root.mainloop()

if __name__ == "__main__":
    main()
