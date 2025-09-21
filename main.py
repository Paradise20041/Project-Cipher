# main.py — FINAL VERSION — English Only, Clean, Ready for .exe

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import cipher

class CipherApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Project-Cipher")
        self.root.geometry("1100x780")
        self.root.configure(bg="#111")

        # Установка иконки (если есть)
        try:
            self.root.iconbitmap("cipher.ico")
        except Exception:
            pass  # Игнорируем, если иконки нет

        # Цвета
        self.bg_color = "#111"
        self.fg_color = "#fff"
        self.btn_inactive = "#333"
        self.btn_active = "#555"
        self.btn_fg = "#fff"
        self.list_select = "#666"
        self.highlight_color = "#00FF9D"
        self.border_color = "#444"

        self.selected_cipher = None
        self.mode = "encrypt"

        self.setup_ui()

    def setup_ui(self):
        # Верхняя панель: режимы
        top_frame = tk.Frame(self.root, bg=self.bg_color)
        top_frame.pack(fill=tk.X, padx=10, pady=5)

        # Кнопки режимов — ПЛОСКИЕ (2D)
        self.encrypt_btn = tk.Button(
            top_frame,
            text="ENCRYPT",
            command=lambda: self.set_mode("encrypt"),
            bg=self.btn_active,
            fg=self.btn_fg,
            font=("Consolas", 16, "bold"),
            relief="flat",
            bd=1,
            highlightbackground=self.border_color,
            highlightthickness=1,
            padx=25,
            pady=12,
            width=10
        )
        self.encrypt_btn.pack(side=tk.LEFT, padx=5)

        self.decrypt_btn = tk.Button(
            top_frame,
            text="DECRYPT",
            command=lambda: self.set_mode("decrypt"),
            bg=self.btn_inactive,
            fg=self.btn_fg,
            font=("Consolas", 16, "bold"),
            relief="flat",
            bd=1,
            highlightbackground=self.border_color,
            highlightthickness=1,
            padx=25,
            pady=12,
            width=10
        )
        self.decrypt_btn.pack(side=tk.LEFT, padx=5)

        self.auto_btn = tk.Button(
            top_frame,
            text="AUTO",
            command=lambda: self.set_mode("auto"),
            bg=self.btn_inactive,
            fg=self.btn_fg,
            font=("Consolas", 10, "bold"),
            relief="flat",
            bd=1,
            highlightbackground=self.border_color,
            highlightthickness=1,
            padx=10,
            pady=5
        )
        self.auto_btn.pack(side=tk.LEFT, padx=5)

        # Левая панель: шифры — ШРИФТ 20
        left_frame = tk.Frame(self.root, bg=self.bg_color)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)

        search_label = tk.Label(left_frame, text="Search Cipher", bg=self.bg_color, fg=self.fg_color, font=("Consolas", 11))
        search_label.pack(pady=(0, 5))

        self.search_var = tk.StringVar()
        search_entry = tk.Entry(left_frame, textvariable=self.search_var, font=("Consolas", 11), bg="#222", fg="#fff", insertbackground="#fff")
        search_entry.pack(fill=tk.X, padx=5, pady=5)
        search_entry.bind("<KeyRelease>", lambda e: self.filter_ciphers())

        self.cipher_listbox = tk.Listbox(
            left_frame,
            width=30,
            height=24,
            font=("Consolas", 20),   # 👈 Шрифт 20
            bg="#222",
            fg="#fff",
            selectbackground=self.list_select,
            selectforeground="#fff"
        )
        self.cipher_listbox.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.cipher_listbox.bind("<<ListboxSelect>>", self.on_cipher_select)

        self.update_cipher_list()

        # Правая панель
        right_frame = tk.Frame(self.root, bg=self.bg_color)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Поле ключа
        self.key_frame = tk.Frame(right_frame, bg=self.bg_color)
        self.key_frame.pack(fill=tk.X, pady=10)

        key_label = tk.Label(self.key_frame, text="Crypt Key", bg=self.bg_color, fg=self.fg_color, font=("Consolas", 11))
        key_label.pack(side=tk.LEFT, padx=10)

        self.key_var = tk.StringVar()
        self.key_entry = tk.Entry(self.key_frame, textvariable=self.key_var, font=("Consolas", 11), bg="#222", fg="#fff", insertbackground="#fff")
        self.key_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)

        self.rnd_btn = tk.Button(
            self.key_frame,
            text="RND",
            command=self.generate_random_key,
            bg="#444",
            fg="#fff",
            font=("Consolas", 10, "bold"),
            relief="flat",
            bd=1,
            highlightbackground=self.border_color,
            highlightthickness=1,
            padx=8
        )
        self.rnd_btn.pack(side=tk.LEFT, padx=5)

        # Кнопка ?
        help_btn = tk.Button(
            self.key_frame,
            text="?",
            command=self.show_key_help,
            bg="#555",
            fg="#fff",
            font=("Consolas", 10, "bold"),
            relief="flat",
            bd=1,
            highlightbackground=self.border_color,
            highlightthickness=1,
            padx=5
        )
        help_btn.pack(side=tk.LEFT, padx=5)

        self.key_frame.pack_forget()  # Скрываем по умолчанию

        # INPUT → OUTPUT
        io_frame = tk.Frame(right_frame, bg=self.bg_color)
        io_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        # INPUT
        input_label = tk.Label(io_frame, text="INPUT", bg=self.bg_color, fg=self.highlight_color, font=("Consolas", 14, "bold"))
        input_label.grid(row=0, column=0, sticky="w", padx=15, pady=5)

        self.input_text = scrolledtext.ScrolledText(
            io_frame,
            wrap=tk.WORD,
            width=45,
            height=16,
            font=("Consolas", 12),
            bg="#111",
            fg="#fff",
            insertbackground="#fff"
        )
        self.input_text.grid(row=1, column=0, padx=15, pady=5, sticky="nsew")

        # Стрелка + Submit под ней
        center_frame = tk.Frame(io_frame, bg=self.bg_color)
        center_frame.grid(row=1, column=1, padx=15, pady=5)

        arrow_label = tk.Label(center_frame, text="→", bg=self.bg_color, fg=self.highlight_color, font=("Consolas", 30, "bold"))
        arrow_label.pack(pady=10)

        self.submit_btn = tk.Button(
            center_frame,
            text="SUBMIT",
            command=self.process,
            bg="#444",
            fg="#fff",
            font=("Consolas", 12, "bold"),
            relief="flat",
            bd=1,
            highlightbackground=self.border_color,
            highlightthickness=1,
            padx=20,
            pady=8
        )
        self.submit_btn.pack(pady=10)

        # OUTPUT с кнопкой COPY в правом верхнем углу
        output_frame = tk.Frame(io_frame, bg=self.bg_color)
        output_frame.grid(row=0, column=2, rowspan=2, sticky="ne", padx=15, pady=5)

        copy_output_btn = tk.Button(
            output_frame,
            text="COPY",
            command=self.copy_output,
            bg="#444",
            fg="#fff",
            font=("Consolas", 10, "bold"),
            relief="flat",
            bd=1,
            highlightbackground=self.border_color,
            highlightthickness=1,
            padx=8,
            pady=3
        )
        copy_output_btn.pack(anchor="ne")

        output_label = tk.Label(io_frame, text="OUTPUT", bg=self.bg_color, fg=self.highlight_color, font=("Consolas", 14, "bold"))
        output_label.grid(row=0, column=2, sticky="w", padx=15, pady=5)

        self.output_text = scrolledtext.ScrolledText(
            io_frame,
            wrap=tk.WORD,
            width=45,
            height=16,
            font=("Consolas", 12),
            bg="#111",
            fg="#fff",
            insertbackground="#fff"
        )
        self.output_text.grid(row=1, column=2, padx=15, pady=5, sticky="nsew")

        io_frame.columnconfigure(0, weight=1)
        io_frame.columnconfigure(2, weight=1)
        io_frame.rowconfigure(1, weight=1)

    # Упрощённая версия — без мультиязычности
    def get_text(self, key: str) -> str:
        return key  # Просто возвращаем ключ — всё на английском

    def update_cipher_list(self):
        self.cipher_listbox.delete(0, tk.END)
        if self.mode == "auto":
            if "caesar" in cipher.CIPHERS:
                self.cipher_listbox.insert(tk.END, "caesar")
        else:
            for name in sorted(cipher.CIPHERS.keys()):
                self.cipher_listbox.insert(tk.END, name)

    def filter_ciphers(self):
        query = self.search_var.get().lower()
        self.cipher_listbox.delete(0, tk.END)
        if self.mode == "auto":
            if "caesar" in cipher.CIPHERS and "caesar".startswith(query):
                self.cipher_listbox.insert(tk.END, "caesar")
        else:
            for name in cipher.CIPHERS.keys():
                if query in name.lower():
                    self.cipher_listbox.insert(tk.END, name)

    def on_cipher_select(self, event):
        selection = self.cipher_listbox.curselection()
        if selection:
            self.selected_cipher = self.cipher_listbox.get(selection[0])
            self.key_var.set("")
            cipher_info = cipher.CIPHERS[self.selected_cipher]
            if cipher_info.get("key_required", False):
                self.key_frame.pack(fill=tk.X, pady=10)
            else:
                self.key_frame.pack_forget()

    def set_mode(self, mode):
        self.mode = mode
        self.reset_fields()
        self.update_cipher_list()

        self.encrypt_btn.config(bg=self.btn_inactive)
        self.decrypt_btn.config(bg=self.btn_inactive)
        self.auto_btn.config(bg=self.btn_inactive)

        if mode == "encrypt":
            self.encrypt_btn.config(bg=self.btn_active)
        elif mode == "decrypt":
            self.decrypt_btn.config(bg=self.btn_active)
        elif mode == "auto":
            self.auto_btn.config(bg=self.btn_active)

    def reset_fields(self):
        self.key_var.set("")
        self.input_text.delete(1.0, tk.END)
        self.output_text.delete(1.0, tk.END)
        if self.selected_cipher:
            cipher_info = cipher.CIPHERS[self.selected_cipher]
            if not cipher_info.get("key_required", False):
                self.key_frame.pack_forget()

    def generate_random_key(self):
        if not self.selected_cipher:
            messagebox.showwarning("Warning", "No cipher selected")
            return

        cipher_info = cipher.CIPHERS[self.selected_cipher]
        if 'generate_key' in cipher_info:
            try:
                key = cipher_info['generate_key']()
                if isinstance(key, bytes):
                    key = key.decode()
                elif isinstance(key, tuple):
                    key = str(key)
                self.key_var.set(key)
            except Exception as e:
                messagebox.showerror("Error", f"Cannot generate key: {e}")
        else:
            messagebox.showinfo("Info", "This cipher does not support random key generation.")

    def show_key_help(self):
        if not self.selected_cipher:
            return

        cipher_info = cipher.CIPHERS[self.selected_cipher]
        desc = cipher_info.get("description", {}).get("en", "No description available.") if isinstance(cipher_info.get("description"), dict) else cipher_info.get("description", "No description available.")
        example = cipher_info.get("example_key", "N/A")

        help_text = f"Description:\n{desc}\n\nExample key: {example}"
        messagebox.showinfo(f"Help: {cipher_info['name']}", help_text)

    def copy_output(self):
        output = self.output_text.get(1.0, tk.END).strip()
        if output:
            self.root.clipboard_clear()
            self.root.clipboard_append(output)
            messagebox.showinfo("Copied", "Output copied to clipboard!")
        else:
            messagebox.showwarning("Empty", "Nothing to copy.")

    def process(self):
        if not self.selected_cipher:
            messagebox.showwarning("Warning", "No cipher selected")
            return

        if self.mode == "auto":
            text = self.input_text.get(1.0, tk.END).strip()
            if not text:
                messagebox.showwarning("Warning", "Please enter text to crack.")
                return
            results = cipher.crack_caesar(text)
            top_results = results[:10]
            result_str = "\n".join([
                f"[Shift {shift}] → {decrypted}" for shift, decrypted, score, lang in top_results
            ])
            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(tk.END, result_str)
            return

        try:
            text = self.input_text.get(1.0, tk.END).strip()
            cipher_info = cipher.CIPHERS[self.selected_cipher]

            if cipher_info.get("key_required", False):
                key = self.key_var.get()
                if not key.strip():
                    messagebox.showwarning("Warning", f"Please enter a key for {cipher_info['name']}.")
                    return
                result = cipher_info["encrypt"](text, key) if self.mode == "encrypt" else cipher_info["decrypt"](text, key)
            else:
                result = cipher_info["encrypt"](text) if self.mode == "encrypt" else cipher_info["decrypt"](text)

            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(tk.END, result)

        except Exception as e:
            messagebox.showerror("Error", f"Failed to process: {e}")

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    root = tk.Tk()
    app = CipherApp(root)
    app.run()