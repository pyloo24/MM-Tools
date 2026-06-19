import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk
import os
import shutil
import subprocess
import threading
import yt_dlp
import whisper
import sys
from pathlib import Path

# --- CONFIGURATION ---
DOWNLOAD_FOLDER = str(Path.home() / "Downloads")


def find_ffmpeg():
    """Trouve automatiquement FFmpeg, sur Mac, Windows ou Linux.

    1) Cherche d'abord ffmpeg dans le PATH du système
       (cas normal après 'brew install ffmpeg' ou 'winget install ffmpeg').
    2) Sinon, essaie les emplacements les plus courants selon l'OS.
    3) En dernier recours, renvoie simplement 'ffmpeg' en espérant
       qu'il soit accessible.
    """
    # 1) Recherche dans le PATH (fonctionne sur tous les systèmes)
    path = shutil.which("ffmpeg")
    if path:
        return path

    # 2) Emplacements de secours fréquents
    candidats = [
        "/opt/homebrew/bin/ffmpeg",   # Mac Apple Silicon (Homebrew)
        "/usr/local/bin/ffmpeg",      # Mac Intel (Homebrew)
        "/usr/bin/ffmpeg",            # Linux
        "C:/ffmpeg/bin/ffmpeg.exe",   # Windows (emplacement courant)
    ]
    for c in candidats:
        if os.path.exists(c):
            return c

    # 3) Dernier recours
    return "ffmpeg"


FFMPEG_PATH = find_ffmpeg()
# ---------------------

class YDL_Logger:
    def __init__(self, text_widget, status_widget, root):
        self.text_widget = text_widget
        self.status_widget = status_widget
        self.root = root

    def debug(self, msg):
        if any(x in msg for x in ['[download]', '[Merger]', '[Extractors]', '[FFmpeg]']):
            self.report_status(msg)
            self.update_log(msg)

    def warning(self, msg):
        self.report_status(f"Avertissement: {msg}")
        self.update_log(f"Avertissement: {msg}")

    def error(self, msg):
        self.report_status(f"ERREUR: {msg}", fg="red")
        self.update_log(f"ERREUR: {msg}")
    
    def update_log(self, msg):
        self.root.after(0, self._insert_log, msg)

    def _insert_log(self, msg):
        self.text_widget.insert(tk.END, f"{msg}\n")
        self.text_widget.see(tk.END)

    def report_status(self, msg, fg="blue"):
        self.root.after(0, lambda: self.status_widget.config(text=msg, fg=fg))

class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Téléchargeur & Transcripteur Multimédia")
        self.downloaded_files = []
        self.create_widgets()

    def create_widgets(self):
        ## --- Téléchargement vidéo ---
        frame_dl = tk.LabelFrame(self.root, text="Téléchargement vidéo (YouTube, FB, Instagram)")
        frame_dl.pack(fill="x", padx=5, pady=5)
        
        self.url_entry = tk.Entry(frame_dl, width=60)
        self.url_entry.pack(side="left", padx=2, pady=2, expand=True, fill="x")
        
        self.add_url_btn = tk.Button(frame_dl, text="+", command=self.add_url)
        self.add_url_btn.pack(side="left", padx=2)
        
        self.download_btn = tk.Button(frame_dl, text="Télécharger", command=self.download_videos)
        self.download_btn.pack(side="left", padx=2)

        self.urlsbox = tk.Listbox(self.root, height=4, selectmode=tk.MULTIPLE)
        self.urlsbox.pack(fill="x", padx=5)
        
        self.clear_urls_btn = tk.Button(self.root, text="Vider la liste", command=self.clear_urls)
        self.clear_urls_btn.pack(pady=2)

        ## --- Conversion batch ---
        frame_conv = tk.LabelFrame(self.root, text="Conversion de fichiers (audio/vidéo)")
        frame_conv.pack(fill="x", padx=5, pady=5)
        
        self.files_entry = tk.Entry(frame_conv, width=60)
        self.files_entry.pack(side="left", padx=2, expand=True, fill="x")
        
        self.add_files_btn = tk.Button(frame_conv, text="Ajouter fichiers", command=self.browse_files)
        self.add_files_btn.pack(side="left", padx=2)
        
        tk.Label(frame_conv, text="Format :").pack(side="left", padx=2)
        self.format_entry = tk.Entry(frame_conv, width=8)
        self.format_entry.insert(0, "mp3") # Valeur par défaut
        self.format_entry.pack(side="left")
        
        self.convert_btn = tk.Button(frame_conv, text="Convertir batch", command=self.convert_files)
        self.convert_btn.pack(side="left", padx=2)

        self.filesbox = tk.Listbox(self.root, height=4, selectmode=tk.MULTIPLE)
        self.filesbox.pack(fill="x", padx=5)
        
        self.clear_files_btn = tk.Button(self.root, text="Vider la sélection", command=self.clear_files)
        self.clear_files_btn.pack(pady=2)

        ## --- Transcription batch ---
        frame_tr = tk.LabelFrame(self.root, text="Transcription + Sous-titres SRT (batch)")
        frame_tr.pack(fill="x", padx=5, pady=5)
        
        self.trans_files_entry = tk.Entry(frame_tr, width=60)
        self.trans_files_entry.pack(side="left", padx=2, expand=True, fill="x")
        
        self.add_trans_btn = tk.Button(frame_tr, text="Ajouter fichiers", command=self.browse_trans_files)
        self.add_trans_btn.pack(side="left", padx=2)
        
        tk.Label(frame_tr, text="Modèle :").pack(side="left")
        self.model_var = tk.StringVar(value="base")
        tk.OptionMenu(frame_tr, self.model_var, "tiny", "base", "small", "medium", "large").pack(side="left", padx=2)
        
        self.trans_btn = tk.Button(frame_tr, text="Transcrire batch", command=self.transcribe_files)
        self.trans_btn.pack(side="left", padx=2)

        self.transbox = tk.Listbox(self.root, height=4, selectmode=tk.MULTIPLE)
        self.transbox.pack(fill="x", padx=5)
        
        self.clear_trans_btn = tk.Button(self.root, text="Vider transcription", command=self.clear_trans_files)
        self.clear_trans_btn.pack(pady=2)

        ## --- Barre de progression ---
        self.progress = ttk.Progressbar(self.root, orient="horizontal", length=450, mode="determinate")
        self.progress.pack(padx=5, pady=8, fill="x")

        ## --- Logs et Textes ---
        self.trans_text = scrolledtext.ScrolledText(self.root, height=10, wrap=tk.WORD)
        self.trans_text.pack(fill="both", padx=5, pady=2, expand=True)

        self.status = tk.Label(self.root, text="Prêt", fg="blue")
        self.status.pack(pady=2)

    ### ---- Utilitaires ----
    def add_url(self):
        url = self.url_entry.get()
        if url.strip():
            self.urlsbox.insert(tk.END, url)
            self.url_entry.delete(0, tk.END)

    def clear_urls(self): self.urlsbox.delete(0, tk.END)

    def browse_files(self):
        files = filedialog.askopenfilenames()
        for f in files: self.filesbox.insert(tk.END, f)

    def clear_files(self): self.filesbox.delete(0, tk.END)

    def browse_trans_files(self):
        files = filedialog.askopenfilenames()
        for f in files: self.transbox.insert(tk.END, f)

    def clear_trans_files(self): self.transbox.delete(0, tk.END)

    def format_timestamp(self, seconds):
        """Formate les secondes pour le standard SRT (HH:MM:SS,mmm)"""
        td_hours = int(seconds // 3600)
        td_minutes = int((seconds % 3600) // 60)
        td_seconds = int(seconds % 60)
        td_milliseconds = int((seconds - int(seconds)) * 1000)
        return f"{td_hours:02}:{td_minutes:02}:{td_seconds:02},{td_milliseconds:03}"

    ### ---- Actions ----
    def download_videos(self):
        urls = [self.urlsbox.get(i) for i in range(self.urlsbox.size())]
        if not urls: return
        
        def run():
            self.progress["value"] = 0
            self.progress["maximum"] = len(urls)
            self.trans_text.delete("1.0", tk.END)
            
            for i, url in enumerate(urls, 1):
                logger = YDL_Logger(self.trans_text, self.status, self.root)
                opts = {
                    'outtmpl': os.path.join(DOWNLOAD_FOLDER, '%(title)s.%(ext)s'),
                    'format': 'bestvideo+bestaudio/best',
                    'ffmpeg_location': FFMPEG_PATH,
                    'logger': logger,
                    'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36',
                    'postprocessors': [{'key': 'FFmpegVideoConvertor', 'preferedformat': 'mp4'}],
                }
                try:
                    with yt_dlp.YoutubeDL(opts) as ydl:
                        ydl.extract_info(url, download=True)
                    self.progress["value"] = i
                except Exception as e:
                    self.update_log(f"Erreur téléchargement {url}: {e}")
            
            self.status.config(text="Téléchargements terminés", fg="green")
            self.open_folder(DOWNLOAD_FOLDER)

        threading.Thread(target=run).start()

    def convert_files(self):
        """Méthode de conversion batch restaurée"""
        files = [self.filesbox.get(i) for i in range(self.filesbox.size())]
        fmt = self.format_entry.get().strip()
        if not files or not fmt:
            messagebox.showwarning("Erreur", "Fichiers ou format manquants.")
            return

        def run():
            self.progress["value"] = 0
            self.progress["maximum"] = len(files)
            self.status.config(text="Conversion en cours...")
            
            for i, f in enumerate(files, 1):
                out = os.path.splitext(f)[0] + "." + fmt
                try:
                    cmd = [FFMPEG_PATH, "-y", "-i", f, out]
                    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    self.progress["value"] = i
                except Exception as e:
                    self.root.after(0, lambda m=f: self.trans_text.insert(tk.END, f"Erreur sur {m}: {e}\n"))
            
            self.status.config(text="Conversion terminée !", fg="green")
            messagebox.showinfo("Succès", "Fichiers convertis.")

        threading.Thread(target=run).start()

    def transcribe_files(self):
        files = [self.transbox.get(i) for i in range(self.transbox.size())]
        model_name = self.model_var.get()
        if not files: return

        def run():
            self.progress["value"] = 0
            self.progress["maximum"] = len(files)
            self.status.config(text="Chargement du modèle Whisper...")
            try:
                model = whisper.load_model(model_name)
                for i, f in enumerate(files, 1):
                    self.status.config(text=f"Transcription : {os.path.basename(f)}")
                    result = model.transcribe(f)
                    
                    # Sauvegarde TXT
                    with open(f + ".txt", "w", encoding="utf-8") as out:
                        out.write(result["text"])
                    
                    # Sauvegarde SRT
                    with open(f + ".srt", "w", encoding="utf-8") as srt:
                        for idx, seg in enumerate(result["segments"], 1):
                            start = self.format_timestamp(seg['start'])
                            end = self.format_timestamp(seg['end'])
                            srt.write(f"{idx}\n{start} --> {end}\n{seg['text'].strip()}\n\n")
                    
                    self.root.after(0, lambda m=f: self.trans_text.insert(tk.END, f"✅ Terminé (TXT+SRT) : {os.path.basename(m)}\n"))
                    self.progress["value"] = i
                
                self.status.config(text="Transcription terminée !", fg="green")
            except Exception as e:
                self.status.config(text="Erreur transcription", fg="red")
                messagebox.showerror("Erreur", str(e))

        threading.Thread(target=run).start()

    def open_folder(self, path):
        if sys.platform == "darwin": subprocess.call(["open", path])
        elif sys.platform == "win32": os.startfile(path)
        else: subprocess.call(["xdg-open", path])

    def update_log(self, msg):
        self.root.after(0, lambda: self.trans_text.insert(tk.END, f"{msg}\n"))

if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()
