import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import yt_dlp
import threading
import os
import sys

download_path = ""

def main():
    # ===== Get ffmpeg path =====
    def resource_path(relative_path):
        try:
            base_path = sys._MEIPASS  # PyInstaller temp folder
        except Exception:
            base_path = os.path.abspath(".")
        return os.path.join(base_path, relative_path)

    FFMPEG_PATH = resource_path("ffmpeg.exe")

    # ===== Select folder =====
    def select_folder():
        global download_path
        download_path = filedialog.askdirectory()
        folder_label.config(
            text=download_path if download_path else "No folder selected",
            fg="black" if download_path else "gray"
        )

    # ===== Progress hook =====
    def progress_hook(d):
        status = d.get('status', '')
        if status == 'downloading':
            percent_str = d.get('_percent_str', '0%').replace('%','').strip()
            try:
                progress['value'] = float(percent_str)
                percent_label.config(text=f"Downloading: {percent_str}%")
            except:
                pass
        elif status == 'finished':
            # Check for merging/converting
            info = d.get('info_dict', {})
            if info.get('format_id') and '+' in info['format_id']:
                percent_label.config(text="Merging video + audio...")
                progress['value'] = 100
            elif info.get('ext') == 'mp3':
                percent_label.config(text="Converting to MP3...")
                progress['value'] = 100
            else:
                percent_label.config(text="100%")
                progress['value'] = 100

    # ===== Thread =====
    def start_download():
        threading.Thread(target=download, daemon=True).start()

    # ===== Download Logic =====
    def download():
        url = url_entry.get().strip()
        option = format_var.get()
        resolution = res_var.get()
        playlist_mode = playlist_var.get()

        if not url:
            messagebox.showerror("Error", "Please enter video URL")
            return

        if not download_path:
            messagebox.showerror("Error", "Please select download folder")
            return

        ydl_opts = {
            'outtmpl': f'{download_path}/%(title)s.%(ext)s',
            'progress_hooks': [progress_hook],
            'ffmpeg_location': FFMPEG_PATH,
            'quiet': True,
            'no_warnings': True,
            'noplaylist': not playlist_mode,
            'merge_output_format': 'mp4',
        }

        # ========= FORMAT HANDLING =========
        if option == "Video":
            # Universal safe format (YouTube, Facebook, TikTok, IG)
            if option == "Video":
                ydl_opts.update({
                    'format': (
                        f'bestvideo[height<={resolution[:-1]}][ext=mp4]'
                        f'+bestaudio[ext=m4a]/best'
                    ),
                    'merge_output_format': 'mp4',
                    'prefer_ffmpeg': True,
                })


        # elif option == "MP4":
        #     ydl_opts.update({
        #         'format': 'best[ext=mp4]/best'
        #     })
        elif option == "MP4":
            ydl_opts.update({
                'format': 'best[ext=mp4]/best',
                'merge_output_format': 'mp4'
            })


        # elif option == "MP3":
        #     ydl_opts.update({
        #         'format': 'bestaudio/best',
        #         'postprocessors': [{
        #             'key': 'FFmpegExtractAudio',
        #             'preferredcodec': 'mp3',
        #             'preferredquality': '192'
        #         }]
        #     })
        elif option == "MP3":
            ydl_opts.update({
                'format': 'bestaudio[ext=m4a]/bestaudio',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
                'prefer_ffmpeg': True
            })
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])

            messagebox.showinfo("Success", "Download Completed ✅")
            progress['value'] = 0
            percent_label.config(text="0%")

        except Exception as e:
            messagebox.showerror("Error", str(e))
            progress['value'] = 0
            percent_label.config(text="0%")

    def detect_platform(url: str):
        url = url.lower()

        if "youtube.com" in url or "youtu.be" in url:
            return "YouTube", "#FF0000"
        elif "facebook.com" in url or "fb.watch" in url:
            return "Facebook", "#1877F2"
        elif "tiktok.com" in url:
            return "TikTok", "#000000"
        elif "instagram.com" in url:
            return "Instagram", "#C13584"
        elif "twitter.com" in url or "x.com" in url:
            return "X (Twitter)", "#1DA1F2"
        elif "vimeo.com" in url:
            return "Vimeo", "#1AB7EA"
        else:
            return "Unknown / Other", "gray"

    def on_url_change(event=None):
        url = url_entry.get().strip()
        if not url:
            platform_label.config(text="Platform: -", fg="gray")
            return

        name, color = detect_platform(url)
        platform_label.config(text=f"Platform: {name}", fg=color)

    def center_window(win, width=520, height=480):
        win.update_idletasks()
        screen_width = win.winfo_screenwidth()
        screen_height = win.winfo_screenheight()

        x = (screen_width // 2) - (width // 2)
        y = (screen_height // 2) - (height // 2)

        win.geometry(f"{width}x{height}+{x}+{y}")

    # ===== GUI =====
    # root = tk.Tk()
    # root.title("By-Sothun Downloader v2.0")
    # root.geometry("520x480")
    # root.resizable(False, False)
    root = tk.Tk()
    root.title("By-Sothun Downloader v2.0")
    root.resizable(False, False)
    root.withdraw()
    root.after(10, lambda: root.deiconify())

    center_window(root, 520, 480)

    tk.Label(root, text="URL YouTube, Facebook, TikTok, IG").pack(pady=5)
    # url_entry = tk.Entry(root, width=65)
    # url_entry.pack()
    url_entry = tk.Entry(root, width=65)
    url_entry.pack()
    url_entry.bind("<KeyRelease>", on_url_change)

    tk.Label(root, text="Format").pack(pady=5)
    format_var = tk.StringVar(value="Video")
    ttk.Combobox(
        root,
        textvariable=format_var,
        values=["Video", "MP4", "MP3"],
        state="readonly"
    ).pack()

    tk.Label(root, text="Resolution").pack(pady=5)
    res_var = tk.StringVar(value="720p")
    ttk.Combobox(
        root,
        textvariable=res_var,
        values=["720p", "1080p"],
        state="readonly"
    ).pack()

    platform_label = tk.Label(
        root,
        text="Platform: -",
        fg="gray",
        font=("Segoe UI", 10, "bold")
    )
    platform_label.pack(pady=5)

    # Playlist option
    playlist_var = tk.BooleanVar(value=False)
    tk.Checkbutton(root, text="Download entire playlist", variable=playlist_var).pack(pady=5)

    tk.Button(root, text="Select Download Folder", command=select_folder).pack(pady=10)
    folder_label = tk.Label(root, text="No folder selected", fg="gray")
    folder_label.pack()

    progress = ttk.Progressbar(root, length=400, mode="determinate")
    progress.pack(pady=15)

    percent_label = tk.Label(root, text="0%")
    percent_label.pack()

    tk.Button(
        root,
        text="Download",
        command=start_download,
        bg="green",
        fg="white",
        width=30
    ).pack(pady=20)

    root.mainloop()
if __name__ == "__main__":
    main()