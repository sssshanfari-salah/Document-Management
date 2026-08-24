import os
import sys
import tkinter as tk
from tkinter import ttk

from registeration import DEFAULT_DATA_FILE, documents

if getattr(sys, "frozen", False):
    if hasattr(sys, "_MEIPASS"):
        BASE_DIR = sys._MEIPASS
    else:
        BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class DocumentManagementApp:
    DATA_FILE = DEFAULT_DATA_FILE
    DOCUMENT_TYPES = [
        "Labour Card",
        "Passport",
        "ID",
        "Car registeration",
        "Bank card",
        "subscribtion",
        "warranty",
        "insurance",
        "others",
    ]

    def __init__(self, root=None):
        self.root = root if root is not None else tk.Tk()
        self.root.title("Document Management")
        self.root.update_idletasks()
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        width = max(820, min(screen_width - 80, 980))
        height = max(560, min(screen_height - 80, 720))
        self.root.geometry(f"{width}x{height}")
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        self.root.geometry(f"{width}x{height}+{x}+{y}")
        self.root.minsize(760, 520)

        self._configure_styles()
        self.selected_document_name = tk.StringVar(value="")
        self.document_names_by_list_index = {}
        self.type_var = tk.StringVar(value="Passport")
        self.criticality_var = tk.StringVar(value="High")
        self.show_expired_only_var = tk.BooleanVar(value=False)

        self.build_ui()
        self.load_saved_documents()

    def _configure_styles(self):
        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.style.configure("TFrame", background="#f5f7fb")
        self.style.configure("Visible.TFrame", background="#f5f7fb", borderwidth=1, relief="solid", padding=10)
        self.style.configure("TLabel", background="#f5f7fb", foreground="#1f2937")
        self.style.configure("Title.TLabel", font=("Segoe UI", 20, "bold"), foreground="#0f172a")
        self.style.configure("Section.TLabel", font=("Segoe UI", 10, "bold"), foreground="#1f2937")
        self.style.configure("Status.TLabel", foreground="#0f766e")
        self.style.configure("Error.TLabel", foreground="#b91c1c")
        self.style.configure("Info.TLabel", foreground="#1d4ed8")
        self.style.configure("TEntry", padding=6)
        self.style.configure("TButton", padding=(10, 6), font=("Segoe UI", 9, "bold"))
        self.style.configure("TLabelframe", padding=12)
        self.style.configure("TLabelframe.Label", font=("Segoe UI", 10, "bold"), foreground="#0f172a")

    def _make_scrollbar(self, parent, listbox):
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=listbox.yview)
        listbox.configure(yscrollcommand=scrollbar.set)
        scrollbar.grid(row=1, column=1, sticky="ns")
        return scrollbar

    def build_ui(self):
        self.main_frame = ttk.Frame(self.root, padding=18, style="Visible.TFrame")
        self.main_frame.pack(fill="both", expand=True)
        self.main_frame.columnconfigure(0, weight=1)
        self.main_frame.columnconfigure(1, weight=2)
        self.main_frame.rowconfigure(0, weight=1)

        self.left_panel = ttk.Frame(self.main_frame, padding=10, style="Visible.TFrame")
        self.left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        self.left_panel.columnconfigure(0, weight=1)

        self.page_title = ttk.Label(self.left_panel, text="Document Management", style="Title.TLabel")
        self.page_title.grid(row=0, column=0, sticky="w", pady=(0, 12))

        self.form_frame = ttk.Frame(self.left_panel, padding=8, style="Visible.TFrame")
        self.form_frame.grid(row=1, column=0, sticky="nsew", pady=(0, 8))
        self.form_frame.columnconfigure(0, weight=1)

        self.name_label = ttk.Label(self.form_frame, text="Name")
        self.name_label.grid(row=0, column=0, sticky="w", pady=(4, 0))
        self.name_entry = ttk.Entry(self.form_frame, width=26)
        self.name_entry.grid(row=1, column=0, sticky="ew", pady=(0, 4))

        self.type_label = ttk.Label(self.form_frame, text="Document Type")
        self.type_label.grid(row=2, column=0, sticky="w", pady=(4, 0))
        self.type_combo = ttk.Combobox(
            self.form_frame,
            textvariable=self.type_var,
            values=self.DOCUMENT_TYPES,
            state="readonly",
            width=23,
        )
        self.type_combo.grid(row=3, column=0, sticky="ew", pady=(0, 4))

        self.issue_date_label = ttk.Label(self.form_frame, text="Issue Date")
        self.issue_date_label.grid(row=4, column=0, sticky="w", pady=(4, 0))
        self.issue_date_entry = ttk.Entry(self.form_frame, width=26)
        self.issue_date_entry.grid(row=5, column=0, sticky="ew", pady=(0, 4))

        self.expiry_label = ttk.Label(self.form_frame, text="Expiry Date")
        self.expiry_label.grid(row=6, column=0, sticky="w", pady=(4, 0))
        self.expiry_entry = ttk.Entry(self.form_frame, width=26)
        self.expiry_entry.grid(row=7, column=0, sticky="ew", pady=(0, 4))

        self.criticality_label = ttk.Label(self.form_frame, text="Criticality")
        self.criticality_label.grid(row=8, column=0, sticky="w", pady=(4, 0))
        self.criticality_combo = ttk.Combobox(
            self.form_frame,
            textvariable=self.criticality_var,
            values=["High", "Moderate", "Low"],
            state="readonly",
            width=23,
        )
        self.criticality_combo.grid(row=9, column=0, sticky="ew", pady=(0, 4))

        self.button_frame = ttk.Frame(self.left_panel, padding=6, style="Visible.TFrame")
        self.button_frame.grid(row=2, column=0, sticky="ew", pady=(0, 8))
        self.button_frame.columnconfigure((0, 1, 2, 3, 4), weight=1)

        self.add_btn = ttk.Button(self.button_frame, text="Add New Object", command=self.save_document)
        self.add_btn.grid(row=0, column=0, sticky="ew", padx=4)

        self.reset_btn = ttk.Button(self.button_frame, text="New Entry", command=self.reset_entries)
        self.reset_btn.grid(row=0, column=1, sticky="ew", padx=4)

        self.delete_btn = ttk.Button(self.button_frame, text="Delete", command=self.delete_selected_document)
        self.delete_btn.grid(row=0, column=2, sticky="ew", padx=4)

        self.update_btn = ttk.Button(self.button_frame, text="Update Expiry", command=self.update_selected_document_expiry)
        self.update_btn.grid(row=0, column=3, sticky="ew", padx=4)

        self.exit_btn = ttk.Button(self.button_frame, text="Exit", command=self.root.destroy)
        self.exit_btn.grid(row=0, column=4, sticky="ew", padx=4)

        self.status_label = ttk.Label(self.left_panel, text="", style="Status.TLabel")
        self.status_label.grid(row=3, column=0, sticky="w", pady=(0, 6))

        self.show_expired_only_check = ttk.Checkbutton(
            self.left_panel,
            text="Show expired documents only",
            variable=self.show_expired_only_var,
            command=self.load_saved_documents,
        )
        self.show_expired_only_check.grid(row=4, column=0, sticky="w", pady=(8, 6))

        self.expired_label = ttk.Label(self.left_panel, text="", style="Error.TLabel")
        self.expired_label.grid(row=5, column=0, sticky="w", pady=(0, 8))

        self.right_panel = ttk.Frame(self.main_frame, padding=10, style="Visible.TFrame")
        self.right_panel.grid(row=0, column=1, sticky="nsew")
        self.right_panel.columnconfigure(0, weight=1)
        self.right_panel.columnconfigure(1, weight=1)
        self.right_panel.rowconfigure(1, weight=1)

        self.saved_docs_title = ttk.Label(self.right_panel, text="Saved Documents", style="Section.TLabel")
        self.saved_docs_title.grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 8))

        self.active_frame = ttk.Frame(self.right_panel, padding=8, style="Visible.TFrame")
        self.active_frame.grid(row=1, column=0, sticky="nsew", padx=(0, 6))
        self.active_frame.columnconfigure(0, weight=1)
        self.active_frame.rowconfigure(1, weight=1)

        self.main_label = ttk.Label(self.active_frame, text="Active Documents", style="Section.TLabel")
        self.main_label.grid(row=0, column=0, sticky="w", pady=(0, 5))
        self.doc_listbox = tk.Listbox(
            self.active_frame,
            width=26,
            height=12,
            exportselection=False,
            activestyle="none",
            font=("Segoe UI", 12),
        )
        self.doc_listbox.grid(row=1, column=0, sticky="nsew", padx=4, pady=4)
        self.doc_scrollbar = self._make_scrollbar(self.active_frame, self.doc_listbox)

        self.expired_frame = ttk.Frame(self.right_panel, padding=8, style="Visible.TFrame")
        self.expired_frame.grid(row=1, column=1, sticky="nsew", padx=(6, 0))
        self.expired_frame.columnconfigure(0, weight=1)
        self.expired_frame.rowconfigure(1, weight=1)

        self.expired_label_title = ttk.Label(self.expired_frame, text="Expired Documents", style="Section.TLabel")
        self.expired_label_title.grid(row=0, column=0, sticky="w", pady=(0, 5))
        self.expired_listbox = tk.Listbox(
            self.expired_frame,
            width=18,
            height=12,
            fg="#b91c1c",
            exportselection=False,
            activestyle="none",
            font=("Segoe UI", 12),
        )
        self.expired_listbox.grid(row=1, column=0, sticky="nsew", padx=4, pady=4)
        self.expired_scrollbar = self._make_scrollbar(self.expired_frame, self.expired_listbox)

        self.doc_listbox.bind("<<ListboxSelect>>", lambda event: self.populate_selected_document_fields())

    def get_expired_documents(self):
        return documents.expired_document_names()

    def update_expired_label(self):
        expired_names = self.get_expired_documents()
        self.expired_listbox.delete(0, tk.END)
        for name in expired_names:
            self.expired_listbox.insert(tk.END, name)

        if expired_names:
            self.expired_label.config(text="Expired: " + ", ".join(expired_names))
        else:
            self.expired_label.config(text="Expired: none")

    def load_saved_documents(self):
        documents.load_from_file(self.DATA_FILE)
        self.refresh_document_list(self.show_expired_only_var.get())
        self.update_expired_label()

    def refresh_document_list(self, show_expired_only=False):
        self.doc_listbox.delete(0, tk.END)
        self.document_names_by_list_index.clear()

        for name, doc in documents.document_list.items():
            if show_expired_only and not doc.is_expired():
                continue

            remaining_text = doc.remaining_time_until_expiry()
            display_text = f"  {name} - {doc.document_type} - {doc.expiry_date} - {doc.criticality} - Remaining: {remaining_text if remaining_text != 'n/a' else 'n/a'}  "
            list_index = self.doc_listbox.size()
            self.doc_listbox.insert(tk.END, display_text)
            self.document_names_by_list_index[list_index] = name

    def reset_entries(self):
        self.selected_document_name.set("")
        self.name_entry.delete(0, tk.END)
        self.type_var.set("Passport")
        self.issue_date_entry.delete(0, tk.END)
        self.expiry_entry.delete(0, tk.END)
        self.criticality_var.set("High")
        self.status_label.config(text="Fields reset.", foreground="#2563eb")

    def save_document(self):
        try:
            new_doc = documents(
                document_name=self.name_entry.get(),
                document_type=self.type_var.get(),
                issue_date=self.issue_date_entry.get(),
                expiry_date=self.expiry_entry.get(),
                criticality=self.criticality_var.get(),
            )
            new_doc.register_document()
            documents.save_docs_to_file(self.DATA_FILE)
            self.load_saved_documents()
            self.status_label.config(text=f"Saved: {new_doc.document_name}", foreground="#16a34a")
            self.reset_entries()
        except ValueError as e:
            self.status_label.config(text=str(e), foreground="#b91c1c")
        except Exception as e:
            self.status_label.config(text=f"Error: {e}", foreground="#b91c1c")

    def get_selected_document_name(self):
        selected_index = self.doc_listbox.curselection()
        if selected_index:
            index = selected_index[0]
            document_name = self.document_names_by_list_index.get(index)
            if document_name is None:
                selected_text = self.doc_listbox.get(index)
                document_name = selected_text.split(" - ", 1)[0].strip()
                if document_name in documents.document_list:
                    self.document_names_by_list_index[index] = document_name
            if document_name:
                self.selected_document_name.set(document_name)
                return document_name

        if self.selected_document_name.get():
            saved_name = self.selected_document_name.get().strip()
            if saved_name in documents.document_list:
                return saved_name

        return None

    def ensure_valid_selected_document(self):
        document_name = self.get_selected_document_name()
        if not document_name:
            self.status_label.config(text="Select a document first.", foreground="#b91c1c")
            return None
        if document_name not in documents.document_list:
            self.status_label.config(text=f"Selected record not found: {document_name}", foreground="#b91c1c")
            return None
        return document_name

    def delete_selected_document(self):
        document_name = self.ensure_valid_selected_document()
        if document_name is None:
            return

        del documents.document_list[document_name]
        documents.save_docs_to_file(self.DATA_FILE)
        self.load_saved_documents()
        self.status_label.config(text=f"Deleted: {document_name}", foreground="#16a34a")

    def populate_selected_document_fields(self):
        selected_index = self.doc_listbox.curselection()
        if not selected_index:
            return

        index = selected_index[0]
        document_name = self.document_names_by_list_index.get(index)
        if document_name is None:
            selected_text = self.doc_listbox.get(index)
            document_name = selected_text.split(" - ", 1)[0].strip()
            if document_name in documents.document_list:
                self.document_names_by_list_index[index] = document_name

        if document_name is None or document_name not in documents.document_list:
            self.selected_document_name.set("")
            return

        self.selected_document_name.set(document_name)
        doc = documents.document_list[document_name]
        self.name_entry.delete(0, tk.END)
        self.name_entry.insert(0, document_name)
        self.type_var.set(doc.document_type)
        self.issue_date_entry.delete(0, tk.END)
        self.issue_date_entry.insert(0, str(doc.issue_date))
        self.expiry_entry.delete(0, tk.END)
        self.expiry_entry.insert(0, str(doc.expiry_date))
        self.criticality_var.set(doc.criticality)

    def update_selected_document_expiry(self):
        document_name = self.ensure_valid_selected_document()
        if document_name is None:
            return

        new_expiry = self.expiry_entry.get().strip()
        if not new_expiry:
            self.status_label.config(text="Enter a new expiry date.", foreground="#b91c1c")
            return

        try:
            doc = documents.document_list[document_name]
            doc.expiry_date = documents.parse_date(new_expiry)
            documents.save_docs_to_file(self.DATA_FILE)
            self.load_saved_documents()
            self.status_label.config(text=f"Updated expiry for {document_name}", foreground="#16a34a")
        except ValueError as e:
            self.status_label.config(text=str(e), foreground="#b91c1c")
        except Exception as e:
            self.status_label.config(text=f"Error: {e}", foreground="#b91c1c")

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = DocumentManagementApp()
    app.run()


