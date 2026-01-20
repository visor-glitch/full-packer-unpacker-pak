import os
import sys
import traceback
import tkinter as tk
from tkinter import filedialog, messagebox, ttk


APP_TITLE = "Dragon Nest PAK Unpacker"
APP_WIDTH = 600
APP_HEIGHT = 260


class PakUnpackerApp:
    def __init__(self, master: tk.Tk):
        self.master = master
        master.title(APP_TITLE)

        # מרכז את החלון על המסך
        self.center_window(APP_WIDTH, APP_HEIGHT)

        # ---- שורות בחלון ----
        # שורה 1 – בחירת קובץ PAK
        pak_frame = ttk.Frame(master, padding=(10, 10, 10, 5))
        pak_frame.pack(fill="x")

        ttk.Label(pak_frame, text="PAK file:").pack(side="left")

        self.pak_path_var = tk.StringVar()
        self.pak_entry = ttk.Entry(pak_frame, textvariable=self.pak_path_var)
        self.pak_entry.pack(side="left", fill="x", expand=True, padx=(5, 5))

        ttk.Button(pak_frame, text="Browse...",
                   command=self.browse_pak).pack(side="left")

        # שורה 2 – בחירת תיקיית יעד
        out_frame = ttk.Frame(master, padding=(10, 0, 10, 5))
        out_frame.pack(fill="x")

        ttk.Label(out_frame, text="Output folder:").pack(side="left")

        self.out_path_var = tk.StringVar()
        self.out_entry = ttk.Entry(out_frame, textvariable=self.out_path_var)
        self.out_entry.pack(side="left", fill="x", expand=True, padx=(5, 5))

        ttk.Button(out_frame, text="Browse...",
                   command=self.browse_output).pack(side="left")

        # שורה 3 – כפתור UNPACK
        button_frame = ttk.Frame(master, padding=(10, 5, 10, 5))
        button_frame.pack(fill="x")

        self.unpack_button = ttk.Button(
            button_frame,
            text="Unpack PAK",
            command=self.unpack_pak
        )
        self.unpack_button.pack(side="left")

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

        # תיבת לוג קטנה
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

    def browse_pak(self):
        path = filedialog.askopenfilename(
            title="Select Dragon Nest PAK file",
            filetypes=[("PAK files", "*.pak"), ("All files", "*.*")]
        )
        if path:
            self.pak_path_var.set(path)

    def browse_output(self):
        path = filedialog.askdirectory(
            title="Select output folder"
        )
        if path:
            self.out_path_var.set(path)

    # ------- פונקציית ה־UNPACK -------

    def unpack_pak(self):
        pak_path = self.pak_path_var.get().strip()
        out_dir = self.out_path_var.get().strip()

        if not pak_path:
            messagebox.showwarning("Missing PAK", "Please select a PAK file.")
            return
        if not os.path.isfile(pak_path):
            messagebox.showerror("File not found", f"PAK file not found:\n{pak_path}")
            return

        if not out_dir:
            messagebox.showwarning("Missing folder", "Please select an output folder.")
            return
        if not os.path.isdir(out_dir):
            messagebox.showerror("Folder not found", f"Output folder not found:\n{out_dir}")
            return
        output_root = os.path.join(
            out_dir, os.path.splitext(os.path.basename(pak_path))[0]
        )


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

        self.set_status("Unpacking... this may take a while.")
        self.log(f"Unpacking:\n  {pak_path}\ninto:\n  {output_root}")
        self.unpack_button.config(state="disabled")
        self.master.update_idletasks()

        try:

            pak = dnpak.EtFileSystem.read(pak_path)
            pak.extract(directory=output_root)           # מחלץ את כל התוכן
            pak.close_file_system()


            self.set_status("Done.")
            self.log("Finished successfully.")
            messagebox.showinfo("Done", "Unpacking completed successfully.")
        except Exception as e:

            self.set_status("Error during unpack.")
            self.log("ERROR while unpacking:")
            self.log(str(e))
            self.log(traceback.format_exc())
            messagebox.showerror(
                "Error",
                f"An error occurred while unpacking:\n\n{e}"
            )
        finally:
            self.unpack_button.config(state="normal")


def main():
    root = tk.Tk()
    # סטייל בסיסי
    try:
        from tkinter import ttk
        style = ttk.Style()
        if sys.platform == "win32":
            style.theme_use("vista")
        else:
            style.theme_use("default")
    except Exception:
        pass

    app = PakUnpackerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
