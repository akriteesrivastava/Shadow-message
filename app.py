from __future__ import annotations

from pathlib import Path
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from shadow_message import SteganographyError, calculate_capacity, decode_message, encode_message

_PROJECT_DIR = Path(__file__).parent
_DEFAULT_IMAGE = _PROJECT_DIR / "images.jpg"


class ShadowMessageApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Shadow Message")
        self.root.geometry("860x620")
        self.root.minsize(760, 560)

        self.encode_image_path = tk.StringVar()
        self.decode_image_path = tk.StringVar()
        self.capacity_var = tk.StringVar(value="Select an image to see how much text it can hold.")
        self.status_var = tk.StringVar(value="Ready")

        self._configure_styles()
        self._build_layout()
        self._preload_default_image()

    def _preload_default_image(self) -> None:
        if _DEFAULT_IMAGE.exists():
            self.encode_image_path.set(str(_DEFAULT_IMAGE))
            self._refresh_capacity()
            self.status_var.set(f"Default image loaded: {_DEFAULT_IMAGE.name}")

    def _configure_styles(self) -> None:
        self.root.configure(bg="#eef3ea")

        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("App.TFrame", background="#eef3ea")
        style.configure("Card.TFrame", background="#f8fbf4")
        style.configure("App.TLabel", background="#eef3ea", foreground="#1f2a1f", font=("Segoe UI", 11))
        style.configure("Title.TLabel", background="#eef3ea", foreground="#102014", font=("Georgia", 22, "bold"))
        style.configure("Subtitle.TLabel", background="#eef3ea", foreground="#3e4a3d", font=("Segoe UI", 10))
        style.configure("CardTitle.TLabel", background="#f8fbf4", foreground="#1d2d1f", font=("Segoe UI", 13, "bold"))
        style.configure("Primary.TButton", font=("Segoe UI Semibold", 10), padding=(12, 8))
        style.configure("Secondary.TButton", font=("Segoe UI", 10), padding=(10, 8))
        style.configure("App.TNotebook", background="#eef3ea", borderwidth=0)
        style.configure("App.TNotebook.Tab", padding=(16, 10), font=("Segoe UI Semibold", 10))

    def _build_layout(self) -> None:
        container = ttk.Frame(self.root, padding=20, style="App.TFrame")
        container.pack(fill="both", expand=True)

        header = ttk.Frame(container, style="App.TFrame")
        header.pack(fill="x", pady=(0, 16))

        ttk.Label(header, text="Shadow Message", style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            header,
            text="Hide and reveal messages inside images using least significant bit steganography.",
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(4, 0))

        notebook = ttk.Notebook(container, style="App.TNotebook")
        notebook.pack(fill="both", expand=True)

        encode_frame = ttk.Frame(notebook, padding=18, style="Card.TFrame")
        decode_frame = ttk.Frame(notebook, padding=18, style="Card.TFrame")
        notebook.add(encode_frame, text="Encode")
        notebook.add(decode_frame, text="Decode")

        self._build_encode_tab(encode_frame)
        self._build_decode_tab(decode_frame)

        footer = ttk.Frame(container, style="App.TFrame")
        footer.pack(fill="x", pady=(12, 0))
        ttk.Label(footer, textvariable=self.status_var, style="Subtitle.TLabel").pack(anchor="w")

    def _build_encode_tab(self, parent: ttk.Frame) -> None:
        ttk.Label(parent, text="Create a hidden message", style="CardTitle.TLabel").grid(
            row=0, column=0, columnspan=3, sticky="w"
        )

        self._build_entry_row(
            parent,
            row=1,
            label="Image",
            text_variable=self.encode_image_path,
            button_text="Browse",
            button_command=self._choose_encode_image,
        )

        ttk.Label(parent, textvariable=self.capacity_var, style="Subtitle.TLabel").grid(
            row=2, column=0, columnspan=3, sticky="w", pady=(4, 12)
        )

        msg_label_frame = ttk.Frame(parent, style="Card.TFrame")
        msg_label_frame.grid(row=3, column=0, columnspan=3, sticky="ew", pady=(0, 6))
        ttk.Label(msg_label_frame, text="Secret message", style="App.TLabel").pack(side="left")
        self.char_count_var = tk.StringVar(value="0 / 200")
        ttk.Label(msg_label_frame, textvariable=self.char_count_var, style="Subtitle.TLabel").pack(side="right")

        self.message_text = tk.Text(
            parent,
            height=10,
            wrap="word",
            font=("Consolas", 11),
            relief="flat",
            bd=1,
            highlightthickness=1,
            highlightbackground="#c7d4c2",
            highlightcolor="#4b6a47",
            padx=10,
            pady=10,
        )
        self.message_text.grid(row=4, column=0, columnspan=3, sticky="nsew")
        self.message_text.bind("<KeyRelease>", self._on_message_key)

        action_row = ttk.Frame(parent, style="Card.TFrame")
        action_row.grid(row=5, column=0, columnspan=3, sticky="ew", pady=(14, 0))

        ttk.Button(action_row, text="Encode message", style="Primary.TButton", command=self._encode).pack(
            side="left"
        )
        ttk.Button(action_row, text="Clear", style="Secondary.TButton", command=self._clear_encode_fields).pack(
            side="left", padx=(8, 0)
        )

        for column in range(3):
            parent.columnconfigure(column, weight=1)
        parent.rowconfigure(4, weight=1)

    def _build_decode_tab(self, parent: ttk.Frame) -> None:
        ttk.Label(parent, text="Reveal a hidden message", style="CardTitle.TLabel").grid(
            row=0, column=0, columnspan=3, sticky="w"
        )

        self._build_entry_row(
            parent,
            row=1,
            label="Encoded image",
            text_variable=self.decode_image_path,
            button_text="Browse",
            button_command=self._choose_decode_image,
        )

        ttk.Label(parent, text="Decoded message", style="App.TLabel").grid(
            row=2, column=0, sticky="w", pady=(12, 6)
        )

        self.decoded_text = tk.Text(
            parent,
            height=14,
            wrap="word",
            font=("Consolas", 11),
            state="disabled",
            relief="flat",
            bd=1,
            highlightthickness=1,
            highlightbackground="#c7d4c2",
            highlightcolor="#4b6a47",
            padx=10,
            pady=10,
        )
        self.decoded_text.grid(row=3, column=0, columnspan=3, sticky="nsew")

        action_row = ttk.Frame(parent, style="Card.TFrame")
        action_row.grid(row=4, column=0, columnspan=3, sticky="ew", pady=(14, 0))

        ttk.Button(action_row, text="Decode message", style="Primary.TButton", command=self._decode).pack(
            side="left"
        )
        ttk.Button(action_row, text="Copy text", style="Secondary.TButton", command=self._copy_decoded_text).pack(
            side="left", padx=(8, 0)
        )

        for column in range(3):
            parent.columnconfigure(column, weight=1)
        parent.rowconfigure(3, weight=1)

    def _build_entry_row(
        self,
        parent: ttk.Frame,
        row: int,
        label: str,
        text_variable: tk.StringVar,
        button_text: str,
        button_command,
    ) -> None:
        ttk.Label(parent, text=label, style="App.TLabel").grid(row=row, column=0, sticky="w", pady=(14, 6))
        entry = ttk.Entry(parent, textvariable=text_variable, font=("Segoe UI", 10))
        entry.grid(row=row, column=1, sticky="ew", padx=(10, 10), pady=(14, 6))
        ttk.Button(parent, text=button_text, style="Secondary.TButton", command=button_command).grid(
            row=row, column=2, sticky="e", pady=(14, 6)
        )

    def _on_message_key(self, event=None) -> None:
        current = self.message_text.get("1.0", "end-1c")
        if len(current) > 200:
            self.message_text.delete(f"1.0 + 200 chars", "end")
            current = self.message_text.get("1.0", "end-1c")
        self.char_count_var.set(f"{len(current)} / 200")
        self._refresh_capacity()

    def _choose_encode_image(self) -> None:
        file_path = filedialog.askopenfilename(
            title="Select source image (JPG / JPEG / PNG)",
            filetypes=[("Images", "*.jpg;*.jpeg;*.png"), ("All files", "*.*")],
        )
        if not file_path:
            return

        self.encode_image_path.set(file_path)
        self._refresh_capacity()

    def _choose_decode_image(self) -> None:
        file_path = filedialog.askopenfilename(
            title="Select encoded image (JPG / JPEG / PNG)",
            filetypes=[("Images", "*.jpg;*.jpeg;*.png"), ("All files", "*.*")],
        )
        if file_path:
            self.decode_image_path.set(file_path)
            self.status_var.set("Encoded image selected.")

    def _refresh_capacity(self, event=None) -> None:
        image_path = self.encode_image_path.get().strip()
        if not image_path:
            self.capacity_var.set("Select an image to see how much text it can hold.")
            return

        try:
            capacity = calculate_capacity(image_path)
        except Exception as exc:
            self.capacity_var.set(f"Unable to read image: {exc}")
            return

        current_message = self.message_text.get("1.0", "end-1c")
        used_bytes = len(current_message.encode("utf-8")) if current_message else 0
        self.capacity_var.set(
            f"Capacity: {capacity.available_message_bytes} bytes | Current message: {used_bytes} bytes"
        )

    def _encode(self) -> None:
        input_path = self.encode_image_path.get().strip()
        message = self.message_text.get("1.0", "end-1c")

        if not input_path:
            messagebox.showerror("Missing input", "Choose an image first.")
            return

        ext = Path(input_path).suffix.lower()
        if ext not in (".jpg", ".jpeg", ".png"):
            messagebox.showerror("Invalid file", "Only JPG, JPEG, and PNG images are supported.")
            return

        if not message:
            messagebox.showerror("Empty message", "Type a secret message before encoding.")
            return

        if len(message) > 200:
            messagebox.showerror("Message too long", "Message must be 200 characters or fewer.")
            return

        src = Path(input_path)
        output_path = src.with_suffix(".png")

        try:
            saved_path = encode_message(input_path, str(output_path), message)
        except SteganographyError as exc:
            print(f"[Encoding failed] {exc}", file=sys.stderr)
            messagebox.showerror("Encoding failed", str(exc))
            self.status_var.set(f"Encoding failed: {exc}")
            return
        except Exception as exc:
            import traceback
            traceback.print_exc()
            messagebox.showerror("Encoding failed", f"Unexpected error: {exc}")
            self.status_var.set(f"Encoding failed: {exc}")
            return

        self.status_var.set(f"Secret message stored in {saved_path.name}.")
        messagebox.showinfo(
            "Encoding complete",
            f"Secret message stored in the image pixels.\nSaved as: {saved_path}",
        )

    def _decode(self) -> None:
        image_path = self.decode_image_path.get().strip()
        if not image_path:
            messagebox.showerror("Missing input", "Choose an encoded image first.")
            return

        ext = Path(image_path).suffix.lower()
        if ext not in (".jpg", ".jpeg", ".png"):
            messagebox.showerror("Invalid file", "Only JPG, JPEG, and PNG images are supported.")
            return

        try:
            message = decode_message(image_path)
        except SteganographyError:
            self._show_decoded_result("No secret message found.")
            self.status_var.set("No secret message found in this image.")
            return
        except Exception as exc:
            import traceback
            traceback.print_exc()
            self._show_decoded_result("No secret message found.")
            self.status_var.set(f"Decode error: {exc}")
            return

        self._show_decoded_result(message)
        self.status_var.set("Secret message decoded successfully.")

    def _show_decoded_result(self, text: str) -> None:
        self.decoded_text.configure(state="normal")
        self.decoded_text.delete("1.0", "end")
        self.decoded_text.insert("1.0", text)
        self.decoded_text.configure(state="disabled")

    def _clear_encode_fields(self) -> None:
        self.encode_image_path.set("")
        self.message_text.delete("1.0", "end")
        self.char_count_var.set("0 / 200")
        self.capacity_var.set("Select an image to see how much text it can hold.")
        self.status_var.set("Encode form cleared.")

    def _copy_decoded_text(self) -> None:
        text = self.decoded_text.get("1.0", "end-1c")
        if not text:
            self.status_var.set("Nothing to copy.")
            return

        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self.status_var.set("Decoded text copied to clipboard.")


def main() -> None:
    root = tk.Tk()
    ShadowMessageApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()