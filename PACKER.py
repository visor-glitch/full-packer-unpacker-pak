import os
import sys
import tempfile
import traceback
import zlib
import tkinter as tk
from tkinter import filedialog, messagebox, ttk


APP_TITLE = "Dragon Nest PAK Packer"
APP_WIDTH = 600
APP_HEIGHT = 300


class PakPackerApp:
    def __init__(self, master: tk.Tk):
        self.master = master
        master.title(APP_TITLE)

        # מרכז את החלון על המסך
        self.center_window(APP_WIDTH, APP_HEIGHT)

        # ---- שורות בחלון ----
        # שורה 1 – בחירת תיקיית מקור
        src_frame = ttk.Frame(master, padding=(10, 10, 10, 5))
        src_frame.pack(fill="x")

        ttk.Label(src_frame, text="Source folder:").pack(side="left")

        self.src_path_var = tk.StringVar()
        self.src_entry = ttk.Entry(src_frame, textvariable=self.src_path_var)
        self.src_entry.pack(side="left", fill="x", expand=True, padx=(5, 5))

        ttk.Button(
            src_frame,
            text="Browse...",
            command=self.browse_src
        ).pack(side="left")

        ref_frame = ttk.Frame(master, padding=(10, 0, 10, 5))
        ref_frame.pack(fill="x")

        ttk.Label(ref_frame, text="Reference PAK (optional):").pack(side="left")

        self.ref_pak_path_var = tk.StringVar()
        self.ref_pak_entry = ttk.Entry(ref_frame, textvariable=self.ref_pak_path_var)
        self.ref_pak_entry.pack(side="left", fill="x", expand=True, padx=(5, 5))

        ttk.Button(
            ref_frame,
            text="Browse...",
            command=self.browse_ref_pak
        ).pack(side="left")

        # שורה 2 – בחירת תיקיית יעד
        out_frame = ttk.Frame(master, padding=(10, 0, 10, 5))
        out_frame.pack(fill="x")

        ttk.Label(out_frame, text="Destination folder:").pack(side="left")

        self.out_path_var = tk.StringVar()
        self.out_entry = ttk.Entry(out_frame, textvariable=self.out_path_var)
        self.out_entry.pack(side="left", fill="x", expand=True, padx=(5, 5))

        ttk.Button(
            out_frame,
            text="Browse...",
            command=self.browse_output
        ).pack(side="left")

        # שורה 3 – כפתור PACK
        button_frame = ttk.Frame(master, padding=(10, 5, 10, 5))
        button_frame.pack(fill="x")

        self.pack_button = ttk.Button(
            button_frame,
            text="Create PAK",
            command=self.pack_pak
        )
        self.pack_button.pack(side="left")

        # שורה 4 – סטטוס
        status_frame = ttk.Frame(master, padding=(10, 5, 10, 10))
        status_frame.pack(fill="both", expand=True)

        ttk.Label(status_frame, text="Status:").pack(anchor="w")

        self.status_var = tk.StringVar(value="Idle.")
        self.status_label = ttk.Label(
            status_frame,
            textvariable=self.status_var,
            foreground="gray"
        )
        self.status_label.pack(anchor="w", pady=(2, 4))

        # תיבת לוג
        self.log_text = tk.Text(
            status_frame,
            height=6,
            state="disabled",
            wrap="word"
        )
        self.log_text.pack(fill="both", expand=True)

    # ------- עזרי GUI -------

    def center_window(self, width: int, height: int):
        self.master.update_idletasks()
        screen_w = self.master.winfo_screenwidth()
        screen_h = self.master.winfo_screenheight()
        x = int((screen_w - width) / 2)
        y = int((screen_h - height) / 2)
        self.master.geometry(f"{width}x{height}+{x}+{y}")

    def log(self, text: str):
        self.log_text.configure(state="normal")
        self.log_text.insert("end", text + "\n")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")

    def set_status(self, text: str):
        self.status_var.set(text)

    # ------- כפתורי בחירה -------

    def browse_src(self):
        path = filedialog.askdirectory(
            title="Select source folder (content will be packed into PAK)"
        )
        if path:
            self.src_path_var.set(path)

    def browse_ref_pak(self):
        path = filedialog.askopenfilename(
            title="Select reference PAK (optional)",
            filetypes=[("PAK files", "*.pak"), ("All files", "*.*")]
        )
        if path:
            self.ref_pak_path_var.set(path)

    def browse_output(self):
        path = filedialog.askdirectory(
            title="Select destination folder (PAK will be created here)"
        )
        if path:
            self.out_path_var.set(path)

    # ------- פונקציית ה־PACK -------

    def pack_pak(self):
        src_dir = self.src_path_var.get().strip()
        dest_dir = self.out_path_var.get().strip()
        ref_pak_path = self.ref_pak_path_var.get().strip()
        temp_empty_path = None

        if not src_dir:
            messagebox.showwarning(
                "Missing source folder",
                "Please select a source folder to pack."
            )
            return
        if not os.path.isdir(src_dir):
            messagebox.showerror(
                "Source folder not found",
                f"Source folder not found:\n{src_dir}"
            )
            return

        if not dest_dir:
            messagebox.showwarning(
                "Missing destination folder",
                "Please select a destination folder."
            )
            return
        if not os.path.isdir(dest_dir):
            messagebox.showerror(
                "Destination folder not found",
                f"Destination folder not found:\n{dest_dir}"
            )
            return

        # שם ה־PAK – שם התיקייה + .pak
        if ref_pak_path and not os.path.isfile(ref_pak_path):
            messagebox.showerror(
                "Reference PAK not found",
                f"Reference PAK not found:\n{ref_pak_path}"
            )
            return

        src_basename = os.path.basename(os.path.normpath(src_dir))
        pak_filename = src_basename + ".pak"
        pak_path = os.path.join(dest_dir, pak_filename)

        # מנסה לייבא את dnpak.py
        try:
            import dnpak  # type: ignore
        except ImportError:
            messagebox.showerror(
                "dnpak.py not installed",
                "The Python package 'dnpak.py' is not installed.\n\n"
                "Install it with:\n\n"
                "    pip install dnpak.py"
            )
            return

        # התחלה
        def normalize_location(location: str) -> str:
            location = location.replace("/", "\\")
            if not location.startswith("\\"):
                location = "\\" + location
            return location

        def iter_files(root_dir: str):
            files = []
            for base, dirs, filenames in os.walk(root_dir):
                dirs.sort()
                filenames.sort()
                for name in filenames:
                    files.append(os.path.join(base, name))
            return files

        def compute_file_signature(file_path: str):
            size = os.path.getsize(file_path)
            crc = 0
            with open(file_path, "rb") as handle:
                for chunk in iter(lambda: handle.read(1024 * 1024), b""):
                    crc = zlib.crc32(chunk, crc)
            return size, crc & 0xFFFFFFFF

        crypt_keys = bytes([
            0x52, 0x41, 0x4C, 0x55, 0x4B, 0x41, 0x54, 0x08, 0xC1, 0x6D, 0x1B, 0x7C, 0x81, 0x8F, 0x3B, 0xE5,
            0xED, 0x27, 0xED, 0x7F, 0xF8, 0xAE, 0x25, 0xEA, 0xC3, 0x79, 0x9B, 0x5A, 0xB9, 0x20, 0x9C, 0x7C,
            0x08, 0xDF, 0x55, 0x23, 0x3A, 0xB3, 0x86, 0xC5, 0xAC, 0xEF, 0x24, 0x5E, 0xAD, 0x42, 0xE7, 0x31,
            0xB7, 0x77, 0xF8, 0x03, 0x8B, 0x67, 0xDC, 0x91, 0xCE, 0xE9, 0xCD, 0x1C, 0xF7, 0x6E, 0x3C, 0x1F,
            0xC5, 0x88, 0x3C, 0xCE, 0x75, 0x2E, 0x28, 0x4F, 0xBC, 0x16, 0x69, 0xB6, 0xAB, 0x0F, 0x1E, 0x3D,
            0xD0, 0x77, 0x7A, 0x00, 0x04, 0xAB, 0x51, 0xDD, 0x62, 0x61, 0xE6, 0x8E, 0xC2, 0x7F, 0x1A, 0xE8,
            0xB2, 0xB5, 0x53, 0x10, 0x24, 0xA8, 0x1C, 0x06, 0x72, 0x47, 0x6D, 0xC3, 0x53, 0x74, 0x1D, 0x60,
            0x19, 0x8F, 0x5D, 0x49, 0x4B, 0x36, 0x3E, 0xE3, 0xBF, 0x19, 0x51, 0x3C, 0x0A, 0x01, 0xC8, 0xA3,
        ])

        def crypt_encrypt(data: bytes) -> bytes:
            out = bytearray(data)
            for i in range(1, len(out)):
                out[i] ^= out[i - 1] ^ crypt_keys[i % 128]
            return bytes(out)

        def crypt_decrypt(data: bytes) -> bytes:
            out = bytearray(data)
            for i in range(len(out) - 1, 0, -1):
                out[i] ^= out[i - 1] ^ crypt_keys[i % 128]
            return bytes(out)

        def compute_seed_value(comp_data: bytes) -> int:
            if len(comp_data) < 4:
                return 0
            seed_key = int.from_bytes(comp_data[:4], "little")
            return seed_key % 50

        def compute_ref_signature(entry: dict):
            comp_len = entry["filesizecomp"] or entry["alloc_size"]
            if comp_len == 0:
                return None
            comp_data = entry["comp_data"][:comp_len]
            if entry["crypted"]:
                comp_data = crypt_decrypt(comp_data)
            try:
                decomp = zlib.decompressobj()
                data = decomp.decompress(comp_data) + decomp.flush()
            except Exception:
                return None
            crc = zlib.crc32(data) & 0xFFFFFFFF
            return len(data), crc

        ref_entries = []
        extra_files = []
        missing = []
        if ref_pak_path:
            try:
                ref_fs = dnpak.EtFileSystem.read(ref_pak_path)
                for ref_file in ref_fs.get_files():
                    loc = normalize_location(ref_file.get_location())
                    comp_data = ref_file.get_compressed_data()
                    entry = {
                        "loc": loc,
                        "seed": ref_file.get_seed(),
                        "checksum": ref_file.get_checksum(),
                        "filesize": ref_file.get_file_size(),
                        "filesizecomp": ref_file.get_compressed_file_size(),
                        "crypted": ref_file.get_crypted() if hasattr(ref_file, "get_crypted") else 0,
                        "alloc_size": ref_file.get_alloc_size()
                        if hasattr(ref_file, "get_alloc_size") else len(comp_data),
                        "comp_data": comp_data,
                    }
                    entry["zero_sizes"] = entry["filesizecomp"] == 0 and entry["filesize"] == 0
                    entry["ref_sig"] = compute_ref_signature(entry)
                    ref_entries.append(entry)
                ref_fs.close_file_system()
            except Exception as e:
                messagebox.showerror(
                    "Reference PAK error",
                    f"Failed to read reference PAK:\n\n{e}"
                )
                return

            expected = set(entry["loc"] for entry in ref_entries)
            seen_missing = set()
            for entry in ref_entries:
                if entry["zero_sizes"]:
                    continue
                loc = entry["loc"]
                rel = loc.lstrip("\\/")
                rel = rel.replace("\\", os.sep).replace("/", os.sep)
                file_path = os.path.join(src_dir, rel)
                if not os.path.isfile(file_path) and loc not in seen_missing:
                    missing.append(rel)
                    seen_missing.add(loc)
            if missing:
                self.log(f"Missing files in source folder: {len(missing)} (using reference data)")

            for file_path in iter_files(src_dir):
                rel = os.path.relpath(file_path, src_dir)
                loc = normalize_location(rel.replace(os.sep, "\\"))
                if loc not in expected:
                    extra_files.append((file_path, loc))

            self.log(f"Using reference PAK:\n  {ref_pak_path}")
            if extra_files:
                self.log(f"Extra files not in reference PAK: {len(extra_files)} (ignored)")
            if ref_entries:
                temp_handle = tempfile.NamedTemporaryFile(delete=False)
                temp_empty_path = temp_handle.name
                temp_handle.close()

        self.set_status("Packing... this may take a while.")
        self.log(f"Packing folder:\n  {src_dir}\ninto PAK:\n  {pak_path}")
        self.pack_button.config(state="disabled")
        self.master.update_idletasks()

        try:
            # יצירת PAK חדש והוספת כל הקבצים שבתיקיית המקור
            pak = dnpak.EtFileSystem.write(pak_path)
            if ref_entries:
                src_sig_cache = {}
                unchanged = 0
                repacked = 0
                missing_used = 0
                for entry in ref_entries:
                    loc = entry["loc"]
                    rel = loc.lstrip("\\/")
                    rel = rel.replace("\\", os.sep).replace("/", os.sep)
                    file_path = os.path.join(src_dir, rel)
                    file_exists = os.path.isfile(file_path)
                    if not file_exists and temp_empty_path:
                        file_path = temp_empty_path
                        missing_used += 1
                    if file_exists and loc not in src_sig_cache:
                        src_sig_cache[loc] = compute_file_signature(file_path)
                    src_sig = src_sig_cache.get(loc)
                    ref_sig = entry["ref_sig"]
                    if not file_exists:
                        use_ref = True
                    elif ref_sig is not None:
                        use_ref = src_sig == ref_sig
                    else:
                        use_ref = entry["zero_sizes"] and src_sig == (0, 0)

                    pak.add_file(file_path, loc)
                    file_obj = pak.get_files()[-1]

                    if use_ref:
                        file_obj.set_file_info(
                            filesizecomp=entry["filesizecomp"],
                            filesize=entry["filesize"],
                            alloc_size=entry["alloc_size"],
                            seed=entry["seed"],
                            checksum=entry["checksum"],
                            crypted=entry["crypted"],
                            filedatacomp=entry["comp_data"],
                        )
                        unchanged += 1
                    else:
                        comp_data = file_obj.get_compressed_data()
                        seed_value = compute_seed_value(comp_data)
                        if entry["crypted"]:
                            comp_data = crypt_encrypt(comp_data)
                        comp_len = len(comp_data)
                        alloc_size = entry["alloc_size"] if entry["alloc_size"] >= comp_len else comp_len
                        file_obj.set_file_info(
                            filesizecomp=comp_len,
                            filesize=file_obj.get_file_size(),
                            alloc_size=alloc_size,
                            seed=seed_value,
                            checksum=entry["checksum"],
                            crypted=entry["crypted"],
                            filedatacomp=comp_data,
                        )
                        repacked += 1

                if extra_files:
                    self.log(f"Ignored extra files: {len(extra_files)}")
                if missing_used:
                    self.log(f"Missing files reused from reference: {missing_used}")
                self.log(f"Reference match: {unchanged} files, repacked: {repacked} files")
            else:
                for file_path in iter_files(src_dir):
                    rel = os.path.relpath(file_path, src_dir)
                    loc = normalize_location(rel.replace(os.sep, "\\"))
                    pak.add_file(file_path, loc)

            pak.close_file_system()

            self.set_status("Done.")
            self.log("PAK created successfully.")
            messagebox.showinfo(
                "Done",
                f"PAK file created successfully:\n{pak_path}"
            )
        except Exception as e:
            self.set_status("Error during packing.")
            self.log("ERROR while packing:")
            self.log(str(e))
            self.log(traceback.format_exc())
            messagebox.showerror(
                "Error",
                f"An error occurred while creating the PAK:\n\n{e}"
            )
        finally:
            self.pack_button.config(state="normal")
            if temp_empty_path and os.path.isfile(temp_empty_path):
                try:
                    os.remove(temp_empty_path)
                except Exception:
                    pass


def main():
    root = tk.Tk()
    # סטייל בסיסי
    try:
        style = ttk.Style()
        if sys.platform == "win32":
            style.theme_use("vista")
        else:
            style.theme_use("default")
    except Exception:
        pass

    app = PakPackerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
