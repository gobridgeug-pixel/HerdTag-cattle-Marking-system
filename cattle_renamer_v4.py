import os
import shutil
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path

SUPPORTED_EXTS = {".jpg", ".jpeg", ".png", ".webp"}

class CattleRenamer(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Cattle Photo Renamer v4")
        self.geometry("800x600")
        self.configure(bg="#1a1a2e")
        self.resizable(True, True)

        self.wa_folder     = tk.StringVar()
        self.output_folder = tk.StringVar()
        self.num_kraals    = tk.IntVar(value=1)
        self.photos        = []
        self.current_idx   = 0
        self.pairs         = []
        self.current_pair  = {"ear": None, "body": None, "tag": None}
        self.mode          = "ear"
        self.tag_var       = tk.StringVar()

        self._build_ui()

    def _build_ui(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TLabel",  background="#1a1a2e", foreground="#e0e0e0", font=("Segoe UI", 10))
        style.configure("TFrame",  background="#1a1a2e")
        style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=6)
        style.configure("TEntry",  font=("Segoe UI", 10))
        style.configure("TLabelframe", background="#1a1a2e", foreground="#00d4aa")
        style.configure("TLabelframe.Label", background="#1a1a2e", foreground="#00d4aa", font=("Segoe UI", 10, "bold"))

        tk.Label(self, text="Cattle Photo Renamer", bg="#1a1a2e",
                 fg="#00d4aa", font=("Segoe UI", 15, "bold")).pack(pady=(12,2))
        tk.Label(self, text="Manual mode — type the ear tag number for each cow",
                 bg="#1a1a2e", fg="#888", font=("Segoe UI", 9)).pack(pady=(0,8))

        # Setup
        c1 = ttk.LabelFrame(self, text=" Step 1 — Setup ", padding=10)
        c1.pack(fill="x", padx=20, pady=4)

        ttk.Label(c1, text="Photos Folder:").grid(row=0, column=0, sticky="w", pady=3)
        ttk.Entry(c1, textvariable=self.wa_folder, width=42).grid(row=0, column=1, sticky="ew", padx=(8,4), pady=3)
        ttk.Button(c1, text="Browse", command=self._browse_wa).grid(row=0, column=2)

        ttk.Label(c1, text="Output Folder:").grid(row=1, column=0, sticky="w", pady=3)
        ttk.Entry(c1, textvariable=self.output_folder, width=42).grid(row=1, column=1, sticky="ew", padx=(8,4), pady=3)
        ttk.Button(c1, text="Browse", command=self._browse_out).grid(row=1, column=2)

        ttk.Label(c1, text="Number of Kraals:").grid(row=2, column=0, sticky="w", pady=3)
        ttk.Spinbox(c1, from_=1, to=10, textvariable=self.num_kraals, width=5).grid(row=2, column=1, sticky="w", padx=(8,0))
        c1.columnconfigure(1, weight=1)

        ttk.Button(c1, text="▶  Start Tagging", command=self._start).grid(
            row=3, column=0, columnspan=3, pady=(8,0))

        # Tagging area
        c2 = ttk.LabelFrame(self, text=" Step 2 — Tag Photos ", padding=10)
        c2.pack(fill="both", expand=True, padx=20, pady=4)

        # Progress and mode
        top = tk.Frame(c2, bg="#1a1a2e")
        top.pack(fill="x", pady=(0,8))

        self.progress_label = tk.Label(top, text="Load photos to begin",
                                        bg="#1a1a2e", fg="#00d4aa", font=("Segoe UI", 12, "bold"))
        self.progress_label.pack(side="left")

        self.pairs_label = tk.Label(top, text="Pairs saved: 0",
                                     bg="#1a1a2e", fg="#888", font=("Segoe UI", 10))
        self.pairs_label.pack(side="right")

        self.mode_label = tk.Label(c2, text="",
                                    bg="#1a1a2e", fg="#ffaa00", font=("Segoe UI", 11, "bold"))
        self.mode_label.pack(pady=4)

        self.filename_label = tk.Label(c2, text="",
                                        bg="#1a1a2e", fg="#aaaaaa", font=("Segoe UI", 9))
        self.filename_label.pack(pady=2)

        # Big instruction box
        self.instruction_box = tk.Label(c2, text="",
                                         bg="#0f3460", fg="#ffffff",
                                         font=("Segoe UI", 12), wraplength=600,
                                         justify="center", pady=20, padx=20)
        self.instruction_box.pack(fill="x", pady=8)

        # Tag entry
        entry_frame = tk.Frame(c2, bg="#1a1a2e")
        entry_frame.pack(pady=8)

        tk.Label(entry_frame, text="Ear Tag Number:", bg="#1a1a2e",
                 fg="#e0e0e0", font=("Segoe UI", 11)).pack(side="left", padx=(0,8))

        self.tag_entry = ttk.Entry(entry_frame, textvariable=self.tag_var,
                                    font=("Segoe UI", 16), width=10, justify="center")
        self.tag_entry.pack(side="left")
        self.tag_entry.bind("<Return>", lambda e: self._next_photo())

        # Buttons
        btn_frame = tk.Frame(c2, bg="#1a1a2e")
        btn_frame.pack(pady=8)

        self.next_btn = ttk.Button(btn_frame, text="Next ▶  (or press Enter)",
                                    command=self._next_photo, state="disabled")
        self.next_btn.pack(side="left", padx=4)

        self.skip_btn = ttk.Button(btn_frame, text="Skip this photo",
                                    command=self._skip, state="disabled")
        self.skip_btn.pack(side="left", padx=4)

        self.save_btn = ttk.Button(btn_frame, text="💾 Save & Finish",
                                    command=self._save_all, state="disabled")
        self.save_btn.pack(side="left", padx=4)

        # Log
        self.log = tk.Text(c2, height=4, bg="#0f3460", fg="#e0e0e0",
                           font=("Consolas", 9), relief="flat")
        self.log.pack(fill="x", pady=(8,0))

    def _browse_wa(self):
        d = filedialog.askdirectory()
        if d: self.wa_folder.set(d)

    def _browse_out(self):
        d = filedialog.askdirectory()
        if d: self.output_folder.set(d)

    def _start(self):
        folder = self.wa_folder.get().strip()
        if not folder or not os.path.isdir(folder):
            messagebox.showerror("Error", "Choose a valid photos folder.")
            return
        if not self.output_folder.get().strip():
            messagebox.showerror("Error", "Choose an output folder.")
            return

        all_files = sorted(
            [os.path.join(folder, f) for f in os.listdir(folder)
             if Path(f).suffix.lower() in SUPPORTED_EXTS],
            key=lambda p: os.path.basename(p)
        )
        if not all_files:
            messagebox.showinfo("No Photos", "No images found in that folder.")
            return

        self.photos = all_files
        self.current_idx = 0
        self.pairs = []
        self.current_pair = {"ear": None, "body": None, "tag": None}
        self.mode = "ear"
        self.next_btn.config(state="normal")
        self.skip_btn.config(state="normal")
        self.save_btn.config(state="normal")
        self._log(f"Loaded {len(all_files)} photos. Starting...\n")
        self._show_current()

    def _show_current(self):
        if self.current_idx >= len(self.photos):
            self.progress_label.config(text="All photos reviewed!")
            self.mode_label.config(text="")
            self.filename_label.config(text="")
            self.instruction_box.config(
                text="All photos done!\nClick Save & Finish to create your renamed folders.")
            self.tag_entry.config(state="disabled")
            return

        path = self.photos[self.current_idx]
        total = len(self.photos)
        fname = os.path.basename(path)

        self.progress_label.config(text=f"Photo {self.current_idx+1} of {total}")
        self.filename_label.config(text=fname)

        if self.mode == "ear":
            self.mode_label.config(text="👂  EAR PHOTO", fg="#ffaa00")
            self.instruction_box.config(
                bg="#2d1a00",
                text=f"Open this photo on your phone or in File Explorer:\n\n{fname}\n\nLook at the ear tag and type the number below, then press Enter.")
            self.tag_entry.config(state="normal")
            self.tag_var.set("")
            self.tag_entry.focus()
        else:
            tag = self.current_pair.get("tag", "")
            self.mode_label.config(text="🐄  BODY PHOTO", fg="#44bbff")
            self.instruction_box.config(
                bg="#001a2d",
                text=f"This is the BODY photo for cow [{tag}]\n\n{fname}\n\nPress Enter or Next to confirm this pair.")
            self.tag_entry.config(state="disabled")

    def _next_photo(self):
        if self.current_idx >= len(self.photos):
            return

        path = self.photos[self.current_idx]

        if self.mode == "ear":
            tag = self.tag_var.get().strip().upper()
            if not tag:
                messagebox.showwarning("Tag needed",
                    "Please type the ear tag number first!\nOr click Skip if you can't see it.")
                return
            self.current_pair["ear"] = path
            self.current_pair["tag"] = tag
            self.mode = "body"
            self.current_idx += 1
            self._show_current()
        else:
            self.current_pair["body"] = path
            self.pairs.append(dict(self.current_pair))
            self._log(f"✔ Pair saved: Tag [{self.current_pair['tag']}]\n")
            self.pairs_label.config(text=f"Pairs saved: {len(self.pairs)}")
            self.current_pair = {"ear": None, "body": None, "tag": None}
            self.mode = "ear"
            self.current_idx += 1
            self._show_current()

    def _skip(self):
        fname = os.path.basename(self.photos[self.current_idx])
        self._log(f"⚠ Skipped: {fname}\n")
        if self.mode == "body":
            self.current_pair = {"ear": None, "body": None, "tag": None}
            self.mode = "ear"
        self.current_idx += 1
        self._show_current()

    def _save_all(self):
        if not self.pairs:
            messagebox.showinfo("Nothing to save", "No pairs tagged yet.")
            return

        out_root = self.output_folder.get().strip()
        n = self.num_kraals.get()
        total = len(self.pairs)
        chunk = max(total // n, 1)

        saved = 0
        for i, pair in enumerate(self.pairs):
            kraal_num = min(i // chunk + 1, n) if n > 1 else 1
            kraal_dir = os.path.join(out_root, f"Kraal_{kraal_num}")
            os.makedirs(kraal_dir, exist_ok=True)

            tag      = pair["tag"]
            ear_ext  = Path(pair["ear"]).suffix
            body_ext = Path(pair["body"]).suffix

            shutil.copy2(pair["ear"],  os.path.join(kraal_dir, f"{tag}_ear{ear_ext}"))
            shutil.copy2(pair["body"], os.path.join(kraal_dir, f"{tag}_body{body_ext}"))
            saved += 1

        messagebox.showinfo("Done!", f"Saved {saved} pairs to:\n{out_root}")
        self._log(f"\n✅ Done! {saved} pairs saved to {out_root}\n")

    def _log(self, msg):
        self.log.insert("end", msg)
        self.log.see("end")

if __name__ == "__main__":
    app = CattleRenamer()
    app.mainloop()
