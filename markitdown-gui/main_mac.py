#!/usr/bin/env python3
"""MarkItDown GUI - macOS"""

import tkinter as tk
from tkinter import filedialog, scrolledtext, ttk
import threading, os, sys

BG     = "#18181B"
SURF   = "#27272A"
SURF2  = "#3F3F46"
ACCENT = "#7C3AED"
TEXT   = "#FAFAFA"
TSEC   = "#A1A1AA"
TERT   = "#71717A"
OK     = "#22C55E"
WARN   = "#F59E0B"
ERR    = "#EF4444"
BORDER = "#3F3F46"

SUPPORTED_EXT = {
    ".pdf", ".docx", ".doc", ".pptx", ".ppt", ".xlsx", ".xls",
    ".html", ".htm", ".csv", ".json", ".xml",
    ".jpg", ".jpeg", ".png", ".gif", ".webp",
    ".mp3", ".wav", ".epub", ".zip"
}

def _find_poppler():
    for p in ["/opt/homebrew/bin", "/usr/local/bin",
               "/opt/homebrew/opt/poppler/bin", "/usr/local/opt/poppler/bin"]:
        if os.path.isfile(os.path.join(p, "pdftoppm")):
            return p
    return None

def is_scanned_pdf(path):
    try:
        from pdfminer.high_level import extract_text
        return len(extract_text(path).strip()) < 50
    except Exception:
        return False

def ocr_pdf(path, lang="chi_sim+eng", log_cb=None):
    import pytesseract
    from pdf2image import convert_from_path
    if log_cb: log_cb("  🔍 扫描版 PDF，启动 OCR 识别...\n")
    kwargs = {"dpi": 300}
    p = _find_poppler()
    if p: kwargs["poppler_path"] = p
    pages = convert_from_path(path, **kwargs)
    results = []
    for i, page in enumerate(pages, 1):
        if log_cb: log_cb(f"  📄 OCR 第 {i}/{len(pages)} 页...\n")
        results.append(pytesseract.image_to_string(page, lang=lang))
    return "\n\n---\n\n".join(results)

def check_ocr():
    try:
        import pytesseract, pdf2image
        pytesseract.get_tesseract_version()
        return True
    except Exception:
        return False

def scan_folder(folder):
    """递归扫描文件夹，返回所有支持的文件路径"""
    found = []
    for root, dirs, files in os.walk(folder):
        dirs[:] = sorted(d for d in dirs if not d.startswith('.'))
        for f in sorted(files):
            if not f.startswith('.') and os.path.splitext(f)[1].lower() in SUPPORTED_EXT:
                found.append(os.path.join(root, f))
    return found


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("MarkItDown")
        self.geometry("1060x720")
        self.minsize(780, 560)
        self.configure(bg=BG)
        self.files = []
        self.converting = False
        self.ocr_ok = False
        self.lang_map = {
            "中文简体 + 英文": "chi_sim+eng",
            "中文繁体 + 英文": "chi_tra+eng",
            "仅英文":          "eng",
            "日文 + 英文":     "jpn+eng",
        }
        self.lang_var = tk.StringVar(value="中文简体 + 英文")
        self.folder_mode = tk.StringVar(value="single")
        self._style()
        self._build()
        threading.Thread(target=self._init_check, daemon=True).start()

    def _style(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        defs = [
            ("Accent",  TEXT,  ACCENT,    (20,10), True),
            ("Pick",    TEXT,  ACCENT,    (20, 9), True),
            ("Ghost",   TSEC,  SURF2,     (16,10), False),
            ("Small",   TSEC,  SURF2,     (12, 6), False),
            ("Folder",  TEXT,  "#065F46", (16, 9), True),
        ]
        hovers = {"Accent":"#6D28D9","Pick":"#6D28D9","Ghost":"#52525B",
                  "Small":"#52525B","Folder":"#047857"}
        for name, fg, bg_, pad, bold in defs:
            size = 12 if name in ("Accent","Pick") else 11
            weight = "bold" if bold else "normal"
            s.configure(f"{name}.TButton",
                font=("SF Pro Display", size, weight),
                foreground=fg, background=bg_,
                borderwidth=0, focusthickness=0, padding=pad)
            s.map(f"{name}.TButton",
                background=[("active", hovers[name]), ("disabled", SURF2)],
                foreground=[("disabled", TERT)])
        s.configure("Dark.TCombobox",
            fieldbackground=SURF2, background=SURF2, foreground=TEXT,
            selectbackground=ACCENT, selectforeground=TEXT,
            borderwidth=0, arrowcolor=TSEC, padding=(6,4))
        s.map("Dark.TCombobox",
            fieldbackground=[("readonly", SURF2)],
            foreground=[("readonly", TEXT)])

    def _build(self):
        bar = tk.Frame(self, bg=BG, height=62); bar.pack(fill="x"); bar.pack_propagate(False)
        pad = tk.Frame(bar, bg=BG); pad.pack(fill="both", expand=True, padx=26)
        tk.Label(pad, text="MarkItDown", font=("SF Pro Display",21,"bold"), bg=BG, fg=TEXT).pack(side="left", pady=14)
        tk.Label(pad, text="文件转 Markdown 工具", font=("SF Pro Display",11), bg=BG, fg=TSEC).pack(side="left", padx=10)
        rbar = tk.Frame(pad, bg=BG); rbar.pack(side="right", pady=14)
        self.dot = tk.Label(rbar, text="●", font=("SF Pro Display",13), bg=BG, fg=TSEC); self.dot.pack(side="right")
        self.status_lbl = tk.Label(rbar, text="初始化...", font=("SF Pro Display",11), bg=BG, fg=TSEC)
        self.status_lbl.pack(side="right", padx=6)
        tk.Frame(self, bg=BORDER, height=1).pack(fill="x")

        body = tk.Frame(self, bg=BG); body.pack(fill="both", expand=True, padx=26, pady=18)
        left = tk.Frame(body, bg=BG, width=348); left.pack(side="left", fill="y", padx=(0,18)); left.pack_propagate(False)
        self._drop_zone(left)
        self._ocr_panel(left)
        self._file_list(left)
        self._action_row(left)
        right = tk.Frame(body, bg=BG); right.pack(side="right", fill="both", expand=True)
        self._output_panel(right)

        tk.Frame(self, bg=BORDER, height=1).pack(fill="x")
        lw = tk.Frame(self, bg="#0F0F11"); lw.pack(fill="x")
        self.log = tk.Text(lw, font=("SF Mono",10), bg="#0F0F11", fg="#666",
                           bd=0, highlightthickness=0, height=3,
                           state="disabled", padx=26, pady=8)
        self.log.pack(fill="x")

    def _drop_zone(self, p):
        outer = tk.Frame(p, bg=SURF, highlightthickness=2,
                         highlightbackground=BORDER, highlightcolor=ACCENT)
        outer.pack(fill="x", pady=(0,12))
        inner = tk.Frame(outer, bg=SURF, pady=14); inner.pack(fill="x")
        tk.Label(inner, text="📂", font=("SF Pro Display",26), bg=SURF).pack()
        tk.Label(inner, text="拖放文件或文件夹到此处",
                 font=("SF Pro Display",13,"bold"), bg=SURF, fg=TEXT).pack(pady=(5,2))
        tk.Label(inner, text="PDF · Word · Excel · PPT · 图片 · HTML 等",
                 font=("SF Pro Display",11), bg=SURF, fg=TSEC).pack()
        btn_row = tk.Frame(inner, bg=SURF); btn_row.pack(pady=(12,0))
        ttk.Button(btn_row, text="选 择 文 件", style="Pick.TButton",
                   command=self._pick_files).pack(side="left", padx=(0,8))
        ttk.Button(btn_row, text="📁  选择文件夹", style="Folder.TButton",
                   command=self._pick_folder).pack(side="left")
        for w in (outer, inner):
            try:
                w.drop_target_register("DND_Files")
                w.dnd_bind("<<Drop>>", self._on_drop)
            except Exception:
                pass

    def _on_drop(self, event):
        for p in self.tk.splitlist(event.data):
            p = p.strip().strip("{}")
            if os.path.isdir(p):
                self._add_folder(p)
            elif os.path.isfile(p):
                self._add_files([p])

    def _ocr_panel(self, p):
        frame = tk.Frame(p, bg=SURF2, highlightthickness=1, highlightbackground=BORDER)
        frame.pack(fill="x", pady=(0,12))
        inner = tk.Frame(frame, bg=SURF2, padx=14, pady=10); inner.pack(fill="x")
        r1 = tk.Frame(inner, bg=SURF2); r1.pack(fill="x")
        tk.Label(r1, text="扫描版 PDF 识别 (OCR)",
                 font=("SF Pro Display",11,"bold"), bg=SURF2, fg=TEXT).pack(side="left")
        self.ocr_badge = tk.Label(r1, text="检测中…",
                                   font=("SF Pro Display",11), bg=SURF2, fg=TSEC)
        self.ocr_badge.pack(side="right")
        r2 = tk.Frame(inner, bg=SURF2); r2.pack(fill="x", pady=(8,0))
        tk.Label(r2, text="识别语言", font=("SF Pro Display",11), bg=SURF2, fg=TSEC).pack(side="left")
        self.lang_cb = ttk.Combobox(r2, textvariable=self.lang_var,
                                     values=list(self.lang_map.keys()),
                                     state="readonly", width=15,
                                     style="Dark.TCombobox", font=("SF Pro Display",11))
        self.lang_cb.pack(side="left", padx=8)
        self.ocr_hint = tk.Label(inner, text="", font=("SF Pro Display",10),
                                  bg=SURF2, fg=TSEC, wraplength=295, justify="left")
        self.ocr_hint.pack(fill="x", pady=(6,0))

    def _file_list(self, p):
        hdr = tk.Frame(p, bg=BG); hdr.pack(fill="x", pady=(0,4))
        tk.Label(hdr, text="待转换文件", font=("SF Pro Display",11), bg=BG, fg=TSEC).pack(side="left")
        self.count_lbl = tk.Label(hdr, text="0 个文件",
                                   font=("SF Pro Display",11), bg=BG, fg=TERT)
        self.count_lbl.pack(side="right")
        wrap = tk.Frame(p, bg=SURF, highlightthickness=1, highlightbackground=BORDER)
        wrap.pack(fill="both", expand=True)
        self.lb = tk.Listbox(wrap, font=("SF Pro Display",11), bg=SURF, fg=TEXT,
                             selectbackground=ACCENT, selectforeground=TEXT,
                             bd=0, highlightthickness=0, activestyle="none", height=8)
        sb = tk.Scrollbar(wrap, orient="vertical", command=self.lb.yview)
        self.lb.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y"); self.lb.pack(fill="both", expand=True, padx=6, pady=6)
        menu = tk.Menu(self, tearoff=0, bg=SURF2, fg=TEXT,
                       activebackground=ACCENT, activeforeground=TEXT)
        menu.add_command(label="移除此项", command=self._rm)
        menu.add_separator()
        menu.add_command(label="清空全部", command=self._clear)
        self.lb.bind("<Button-2>", lambda e: menu.post(e.x_root, e.y_root))
        self.lb.bind("<BackSpace>", lambda e: self._rm())

    def _action_row(self, p):
        mode_frame = tk.Frame(p, bg=BG); mode_frame.pack(fill="x", pady=(8,0))
        tk.Label(mode_frame, text="输出方式：",
                 font=("SF Pro Display",11), bg=BG, fg=TSEC).pack(side="left")
        for txt, val in [("合并为一个文件","single"), ("每个文件单独保存","separate")]:
            tk.Radiobutton(mode_frame, text=txt, variable=self.folder_mode, value=val,
                           font=("SF Pro Display",10), bg=BG, fg=TSEC,
                           selectcolor=BG, activebackground=BG,
                           activeforeground=TEXT).pack(side="left", padx=4)
        row = tk.Frame(p, bg=BG); row.pack(fill="x", pady=(8,0))
        self.conv_btn = ttk.Button(row, text="▶   开始转换", style="Accent.TButton",
                                    state="disabled", command=self._start)
        self.conv_btn.pack(side="left", fill="x", expand=True, padx=(0,8))
        ttk.Button(row, text="清  空", style="Ghost.TButton", command=self._clear).pack(side="right")

    def _output_panel(self, p):
        hdr = tk.Frame(p, bg=BG); hdr.pack(fill="x", pady=(0,8))
        tk.Label(hdr, text="Markdown 输出",
                 font=("SF Pro Display",14,"bold"), bg=BG, fg=TEXT).pack(side="left")
        brow = tk.Frame(hdr, bg=BG); brow.pack(side="right")
        self.copy_btn = ttk.Button(brow, text="复  制", style="Small.TButton",
                                    state="disabled", command=self._copy)
        self.copy_btn.pack(side="left", padx=(0,8))
        self.save_btn = ttk.Button(brow, text="保存文件", style="Small.TButton",
                                    state="disabled", command=self._save)
        self.save_btn.pack(side="left")
        out_wrap = tk.Frame(p, bg="#13131A", highlightthickness=1, highlightbackground=BORDER)
        out_wrap.pack(fill="both", expand=True)
        self.out = scrolledtext.ScrolledText(
            out_wrap, font=("SF Mono",12), bg="#13131A", fg="#E4E4E7",
            insertbackground=TEXT, selectbackground=ACCENT,
            bd=0, highlightthickness=0, wrap="word", padx=14, pady=12)
        self.out.pack(fill="both", expand=True); self.out.configure(state="disabled")
        self.stats = tk.Label(p, text="", font=("SF Pro Display",11), bg=BG, fg=TERT)
        self.stats.pack(anchor="e", pady=(4,0))

    # ── Logic ──

    def _init_check(self):
        try:
            import markitdown; self._setstatus("就绪", OK)
        except ImportError:
            self._setstatus("缺少依赖", ERR)
            self._log("❌ 请先安装：pip install 'markitdown[all]'\n")
        self.ocr_ok = check_ocr()
        def upd():
            if self.ocr_ok:
                self.ocr_badge.configure(text="✅ 已就绪", fg=OK)
                self.ocr_hint.configure(text="自动检测扫描版 PDF，无文字时启动 OCR 识别", fg=TSEC)
            else:
                self.ocr_badge.configure(text="未安装", fg=WARN)
                self.ocr_hint.configure(
                    text="安装：brew install tesseract tesseract-lang poppler\npip install pytesseract pdf2image pillow",
                    fg=WARN)
        self.after(0, upd)

    def _pick_files(self):
        paths = filedialog.askopenfilenames(title="选择要转换的文件",
            filetypes=[("支持的格式",
                " ".join(f"*{e}" for e in sorted(SUPPORTED_EXT))),
                ("所有文件","*.*")])
        if paths: self._add_files(list(paths))

    def _pick_folder(self):
        folder = filedialog.askdirectory(title="选择要批量转换的文件夹")
        if folder: self._add_folder(folder)

    def _add_folder(self, folder):
        found = scan_folder(folder)
        if not found:
            self._log(f"⚠️  文件夹中未找到支持的文件\n"); return
        added = 0
        parent = os.path.dirname(folder)
        for path in found:
            if path not in self.files:
                self.files.append(path)
                rel = os.path.relpath(path, parent)
                self.lb.insert("end", f"  {rel}")
                added += 1
        self._log(f"📁 [{os.path.basename(folder)}] 添加 {added} 个文件\n")
        self._upd_count()

    def _add_files(self, paths):
        for p in paths:
            p = p.strip().strip("{}")
            if p and p not in self.files:
                self.files.append(p)
                self.lb.insert("end", "  " + os.path.basename(p))
        self._upd_count()

    def _rm(self):
        for i in reversed(self.lb.curselection()):
            self.files.pop(i); self.lb.delete(i)
        self._upd_count()

    def _upd_count(self):
        n = len(self.files)
        self.count_lbl.configure(text=f"{n} 个文件")
        self.conv_btn.configure(state="normal" if n else "disabled")

    def _clear(self):
        self.files.clear(); self.lb.delete(0,"end")
        self._upd_count(); self._set_out(""); self.stats.configure(text="")

    def _start(self):
        if self.converting or not self.files: return
        self.converting = True
        self.conv_btn.configure(state="disabled", text="转换中…")
        self._set_out(""); self.stats.configure(text="")
        threading.Thread(target=self._convert, daemon=True).start()

    def _convert(self):
        try:
            from markitdown import MarkItDown
        except ImportError:
            self._log("❌ markitdown 未安装\n"); self._done(); return

        md_tool = MarkItDown()
        total = len(self.files)
        mode = self.folder_mode.get()
        lang = self.lang_map.get(self.lang_var.get(), "chi_sim+eng")

        def convert_one(path):
            ext = os.path.splitext(path)[1].lower()
            if ext == ".pdf" and self.ocr_ok and is_scanned_pdf(path):
                return ocr_pdf(path, lang=lang, log_cb=self._log)
            return md_tool.convert(path).text_content

        if mode == "separate":
            ok = 0
            for i, path in enumerate(self.files, 1):
                name = os.path.basename(path)
                out_path = os.path.splitext(path)[0] + ".md"
                self._log(f"[{i}/{total}] {name}\n")
                try:
                    content = convert_one(path)
                    with open(out_path, "w", encoding="utf-8") as f:
                        f.write(content)
                    self._log(f"  ✅ → {os.path.basename(out_path)}\n")
                    ok += 1
                except Exception as e:
                    self._log(f"  ❌ {e}\n")
            summary = f"✅ 批量转换完成\n\n共处理 {total} 个文件，成功 {ok} 个。\n每个 .md 文件已保存在源文件的同一目录中。"
            self._set_out(summary)
            self.after(0, lambda: self.stats.configure(text=f"成功 {ok} / {total} 个文件"))
        else:
            results = []
            for i, path in enumerate(self.files, 1):
                name = os.path.basename(path)
                self._log(f"[{i}/{total}] {name}\n")
                try:
                    content = convert_one(path)
                    if total > 1: content = f"# {name}\n\n{content}"
                    results.append(content)
                    self._log(f"  ✅ {len(content)} 字符\n")
                except Exception as e:
                    self._log(f"  ❌ {e}\n")
            combined = "\n\n---\n\n".join(results)
            self._set_out(combined)
            if combined:
                ln = combined.count("\n")+1; wd = len(combined.split())
                self.after(0, lambda: self.stats.configure(
                    text=f"{ln} 行 · {wd} 词 · {len(combined)} 字符"))

        self._done()

    def _done(self):
        def d():
            self.converting = False
            self.conv_btn.configure(state="normal" if self.files else "disabled",
                                    text="▶   开始转换")
        self.after(0, d)

    def _set_out(self, text):
        def d():
            self.out.configure(state="normal")
            self.out.delete("1.0","end")
            if text: self.out.insert("1.0", text)
            self.out.configure(state="disabled" if not text else "normal")
            s = "normal" if text else "disabled"
            self.copy_btn.configure(state=s); self.save_btn.configure(state=s)
        self.after(0, d)

    def _copy(self):
        self.clipboard_clear()
        self.clipboard_append(self.out.get("1.0","end").strip())
        self._log("✅ 已复制到剪贴板\n")

    def _save(self):
        p = filedialog.asksaveasfilename(defaultextension=".md",
            filetypes=[("Markdown","*.md"),("文本","*.txt"),("所有","*.*")],
            initialfile="output.md")
        if p:
            with open(p,"w",encoding="utf-8") as f:
                f.write(self.out.get("1.0","end").strip())
            self._log(f"✅ 已保存：{p}\n")

    def _setstatus(self, t, c):
        self.after(0, lambda: self.status_lbl.configure(text=t))
        self.after(0, lambda: self.dot.configure(fg=c))

    def _log(self, msg):
        def d():
            self.log.configure(state="normal")
            self.log.insert("end", msg); self.log.see("end")
            self.log.configure(state="disabled")
        self.after(0, d)


if __name__ == "__main__":
    try:
        import tkinterdnd2
        app = tkinterdnd2.Tk(); app.__class__ = App; App.__init__(app)
    except ImportError:
        app = App()
    app.mainloop()
