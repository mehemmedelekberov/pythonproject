import os
import re
import json
import tkinter as tk
from tkinter import ttk, messagebox
from collections import Counter


# ==========================================
# 1. CUSTOM EXCEPTIONS & VALIDATION
# ==========================================
class LibraryException(Exception):
    """Əsas Xəta Sinifi"""
    pass


class DuplicateIDErr(LibraryException): pass


class NotFoundErr(LibraryException): pass


class BookNotAvailableErr(LibraryException): pass


class ValidationError(LibraryException): pass


class Validator:
    @staticmethod
    def validate_book_input(book_id: str, title: str, author: str, year: str, category: str):
        if not book_id.strip() or not title.strip() or not author.strip() or not year.strip() or not category.strip():
            raise ValidationError("Bütün kitab xanaları doldurulmalıdır!")
        try:
            val_year = int(year)
            if val_year <= 0 or val_year > 2026:
                raise ValidationError("Düzgün bir nəşr ili daxil edin!")
        except ValueError:
            raise ValidationError("İl hissəsinə yalnız rəqəm daxil edilməlidir!")

    @staticmethod
    def validate_member_input(member_id: str, name: str, phone: str, email: str):
        if not member_id.strip() or not name.strip() or not phone.strip() or not email.strip():
            raise ValidationError("Bütün üzv xanaları doldurulmalıdır!")
        email_regex = r"^[\w\.-]+@[\w\.-]+\.\w+$"
        if not re.match(email_regex, email.strip()):
            raise ValidationError("Düzgün e-poçt ünvanı daxil edin! (nümunə: ad@mail.com)")


# ==========================================
# 2. MODELS
# ==========================================
class Book:
    def __init__(self, book_id: str, title: str, author: str, year: int, category: str, available: bool = True):
        self.id = str(book_id).strip()
        self.title = str(title).strip()
        self.author = str(author).strip()
        self.year = int(year)
        self.category = str(category).strip()
        self.available = available

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "author": self.author,
            "year": self.year,
            "category": self.category,
            "available": self.available
        }

    @classmethod
    def from_dict(cls, data: dict):
        return cls(
            book_id=data["id"],
            title=data["title"],
            author=data["author"],
            year=data["year"],
            category=data["category"],
            available=data.get("available", True)
        )


class Member:
    def __init__(self, member_id: str, name: str, phone: str, email: str, borrowed_books: list = None):
        self.id = str(member_id).strip()
        self.name = str(name).strip()
        self.phone = str(phone).strip()
        self.email = str(email).strip()
        self.borrowed_books = borrowed_books if borrowed_books is not None else []

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "phone": self.phone,
            "email": self.email,
            "borrowed_books": self.borrowed_books
        }

    @classmethod
    def from_dict(cls, data: dict):
        return cls(
            member_id=data["id"],
            name=data["name"],
            phone=data["phone"],
            email=data["email"],
            borrowed_books=data.get("borrowed_books", [])
        )


# ==========================================
# 3. FILE MANAGER
# ==========================================
class FileManager:
    @staticmethod
    def load_json(file_path: str) -> list:
        if not os.path.exists(file_path):
            folder = os.path.dirname(file_path)
            if folder:
                os.makedirs(folder, exist_ok=True)
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump([], f)
            return []

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, Exception):
            return []

    @staticmethod
    def save_json(file_path: str, data: list) -> None:
        folder = os.path.dirname(file_path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=4)


# ==========================================
# 4. LIBRARY SYSTEM LOGIC
# ==========================================
class Library:
    def __init__(self, books_file="data/books.json", members_file="data/members.json"):
        self.books_file = books_file
        self.members_file = members_file
        self.books = {}
        self.members = {}
        self.load_data()

    def load_data(self):
        books_data = FileManager.load_json(self.books_file)
        self.books = {b["id"]: Book.from_dict(b) for b in books_data}

        members_data = FileManager.load_json(self.members_file)
        self.members = {m["id"]: Member.from_dict(m) for m in members_data}

    def save_data(self):
        FileManager.save_json(self.books_file, [b.to_dict() for b in self.books.values()])
        FileManager.save_json(self.members_file, [m.to_dict() for m in self.members.values()])

    # Book Methods
    def add_book(self, book_id, title, author, year, category):
        Validator.validate_book_input(book_id, title, author, year, category)
        book_id = book_id.strip()
        if book_id in self.books:
            raise DuplicateIDErr(f"'{book_id}' ID-li kitab artıq sistemdə var!")

        new_book = Book(book_id, title, author, int(year), category)
        self.books[book_id] = new_book
        self.save_data()

    def delete_book(self, book_id):
        book_id = book_id.strip()
        if book_id not in self.books:
            raise NotFoundErr("Məlumat bazasında bu ID-də kitab tapılmadı!")
        if not self.books[book_id].available:
            raise BookNotAvailableErr("Oxucuda olan kitabı sistemdən silmək olmaz!")
        del self.books[book_id]
        self.save_data()

    def edit_book(self, book_id, title, author, year, category):
        book_id = book_id.strip()
        if book_id not in self.books:
            raise NotFoundErr("Dəyişdiriləcək kitab tapılmadı!")
        Validator.validate_book_input(book_id, title, author, year, category)

        book = self.books[book_id]
        book.title = title.strip()
        book.author = author.strip()
        book.year = int(year)
        book.category = category.strip()
        self.save_data()

    # Member Methods
    def add_member(self, member_id, name, phone, email):
        Validator.validate_member_input(member_id, name, phone, email)
        member_id = member_id.strip()
        if member_id in self.members:
            raise DuplicateIDErr(f"'{member_id}' ID-li istifadəçi artıq mövcuddur!")

        new_member = Member(member_id, name, phone, email)
        self.members[member_id] = new_member
        self.save_data()

    def delete_member(self, member_id):
        member_id = member_id.strip()
        if member_id not in self.members:
            raise NotFoundErr("İstifadəçi tapılmadı!")
        if self.members[member_id].borrowed_books:
            raise ValidationError("Qaytarılmamış kitabı olan istifadəçini silmək olmaz!")
        del self.members[member_id]
        self.save_data()

    # Borrow & Return
    def borrow_book(self, member_id, book_id):
        member_id, book_id = member_id.strip(), book_id.strip()
        if member_id not in self.members:
            raise NotFoundErr("Göstərilən ID ilə istifadəçi tapılmadı!")
        if book_id not in self.books:
            raise NotFoundErr("Göstərilən ID ilə kitab tapılmadı!")

        book = self.books[book_id]
        member = self.members[member_id]

        if not book.available:
            raise BookNotAvailableErr("Bu kitab artıq başqa bir oxucuya verilib!")

        book.available = False
        member.borrowed_books.append(book_id)
        self.save_data()

    def return_book(self, member_id, book_id):
        member_id, book_id = member_id.strip(), book_id.strip()
        if member_id not in self.members:
            raise NotFoundErr("İstifadəçi tapılmadı!")
        if book_id not in self.books:
            raise NotFoundErr("Kitab tapılmadı!")

        member = self.members[member_id]
        book = self.books[book_id]

        if book_id not in member.borrowed_books:
            raise ValidationError("Bu kitab həmin istifadəçi tərəfindən götürülməyib!")

        book.available = True
        member.borrowed_books.remove(book_id)
        self.save_data()

    # Search & Sort
    def search_books(self, query, criteria="Title"):
        query = query.lower().strip()
        results = []
        for b in self.books.values():
            val = getattr(b, criteria.lower(), "")
            if query in str(val).lower():
                results.append(b)
        return results

    def sort_books(self, criteria):
        books_list = list(self.books.values())
        if criteria == "Title → A-Z":
            return sorted(books_list, key=lambda x: x.title.lower())
        elif criteria == "Author → A-Z":
            return sorted(books_list, key=lambda x: x.author.lower())
        elif criteria == "Year → Ascending":
            return sorted(books_list, key=lambda x: x.year)
        elif criteria == "Year → Descending":
            return sorted(books_list, key=lambda x: x.year, reverse=True)
        elif criteria == "Category → A-Z":
            return sorted(books_list, key=lambda x: x.category.lower())
        return books_list

    # Statistics
    def get_statistics(self):
        total_books = len(self.books)
        available_books = sum(1 for b in self.books.values() if b.available)
        borrowed_books = total_books - available_books
        total_members = len(self.members)

        categories = [b.category for b in self.books.values()]
        top_category = Counter(categories).most_common(1)
        top_cat_str = top_category[0][0] if top_category else "Yoxdur"

        return {
            "total_books": total_books,
            "available_books": available_books,
            "borrowed_books": borrowed_books,
            "total_members": total_members,
            "top_category": top_cat_str
        }


# ==========================================
# 5. TKINTER GUI INTERFACE
# ==========================================
class LibraryApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Kitabxana İdarəetmə Sistemi (Library Management System)")
        self.geometry("950x650")

        # Style
        self.style = ttk.Style()
        self.style.theme_use("clam")

        self.lib = Library()

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True)

        self.create_books_tab()
        self.create_members_tab()
        self.create_borrow_tab()
        self.create_stats_tab()

    # ------------------ BOOKS TAB ------------------
    def create_books_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Kitablar və Axtarış")

        # Inputs
        frame_input = ttk.LabelFrame(tab, text=" Kitab Məlumatları ")
        frame_input.pack(fill="x", padx=10, pady=5)

        fields = ["ID", "Title", "Author", "Year", "Category"]
        self.book_entries = {}
        for idx, f in enumerate(fields):
            ttk.Label(frame_input, text=f"{f}:").grid(row=0, column=idx * 2, padx=5, pady=8)
            ent = ttk.Entry(frame_input, width=13)
            ent.grid(row=0, column=idx * 2 + 1, padx=5, pady=8)
            self.book_entries[f] = ent

        # Buttons
        frame_btn = ttk.Frame(tab)
        frame_btn.pack(fill="x", padx=10, pady=5)

        ttk.Button(frame_btn, text="Əlavə et", command=self.add_book_ui).pack(side="left", padx=4)
        ttk.Button(frame_btn, text="Yenilə", command=self.edit_book_ui).pack(side="left", padx=4)
        ttk.Button(frame_btn, text="Sil", command=self.delete_book_ui).pack(side="left", padx=4)

        # Search & Sort controls
        ttk.Label(frame_btn, text="Axtar:").pack(side="left", padx=(15, 2))
        self.search_ent = ttk.Entry(frame_btn, width=12)
        self.search_ent.pack(side="left", padx=2)

        self.search_crit = ttk.Combobox(frame_btn, values=["Title", "Author", "Category", "ID"], width=8,
                                        state="readonly")
        self.search_crit.set("Title")
        self.search_crit.pack(side="left", padx=2)
        ttk.Button(frame_btn, text="Axtar", command=self.search_books_ui).pack(side="left", padx=2)

        ttk.Label(frame_btn, text="Sırala:").pack(side="left", padx=(15, 2))
        self.sort_combo = ttk.Combobox(frame_btn, values=[
            "Title → A-Z", "Author → A-Z", "Year → Ascending", "Year → Descending", "Category → A-Z"
        ], state="readonly", width=16)
        self.sort_combo.pack(side="left", padx=2)
        self.sort_combo.bind("<<ComboboxSelected>>", self.sort_books_ui)

        # Table
        self.book_tree = ttk.Treeview(tab, columns=("ID", "Title", "Author", "Year", "Category", "Status"),
                                      show="headings")
        for col in ("ID", "Title", "Author", "Year", "Category", "Status"):
            self.book_tree.heading(col, text=col)
            self.book_tree.column(col, width=130)
        self.book_tree.pack(fill="both", expand=True, padx=10, pady=5)

        self.book_tree.bind("<<TreeviewSelect>>", self.on_book_select)
        self.refresh_books(self.lib.books.values())

    def refresh_books(self, book_list):
        for item in self.book_tree.get_children():
            self.book_tree.delete(item)
        for b in book_list:
            status = "Mövcuddur" if b.available else "Götürülüb"
            self.book_tree.insert("", "end", values=(b.id, b.title, b.author, b.year, b.category, status))

    def on_book_select(self, event):
        selected = self.book_tree.selection()
        if selected:
            vals = self.book_tree.item(selected[0])['values']
            for idx, key in enumerate(["ID", "Title", "Author", "Year", "Category"]):
                self.book_entries[key].delete(0, tk.END)
                self.book_entries[key].insert(0, str(vals[idx]))

    def add_book_ui(self):
        try:
            vals = [self.book_entries[k].get() for k in ["ID", "Title", "Author", "Year", "Category"]]
            self.lib.add_book(*vals)
            self.refresh_books(self.lib.books.values())
            messagebox.showinfo("Uğur", "Kitab müvəffəqiyyətlə əlavə olundu!")
        except LibraryException as e:
            messagebox.showerror("Xəta", str(e))

    def edit_book_ui(self):
        try:
            vals = [self.book_entries[k].get() for k in ["ID", "Title", "Author", "Year", "Category"]]
            self.lib.edit_book(*vals)
            self.refresh_books(self.lib.books.values())
            messagebox.showinfo("Uğur", "Kitab məlumatları yeniləndi!")
        except LibraryException as e:
            messagebox.showerror("Xəta", str(e))

    def delete_book_ui(self):
        try:
            selected = self.book_tree.selection()
            if not selected:
                raise LibraryException("Lütfən silmək üçün cədvəldən bir kitab seçin!")
            b_id = self.book_tree.item(selected[0])['values'][0]
            self.lib.delete_book(str(b_id))
            self.refresh_books(self.lib.books.values())
            messagebox.showinfo("Uğur", "Kitab silindi!")
        except LibraryException as e:
            messagebox.showerror("Xəta", str(e))

    def search_books_ui(self):
        q = self.search_ent.get()
        crit = self.search_crit.get()
        results = self.lib.search_books(q, crit)
        self.refresh_books(results)

    def sort_books_ui(self, event):
        crit = self.sort_combo.get()
        sorted_list = self.lib.sort_books(crit)
        self.refresh_books(sorted_list)

    # ------------------ MEMBERS TAB ------------------
    def create_members_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Üzvlər")

        frame_input = ttk.LabelFrame(tab, text=" Üzv Məlumatları ")
        frame_input.pack(fill="x", padx=10, pady=5)

        fields = ["ID", "Name", "Phone", "Email"]
        self.mem_entries = {}
        for idx, f in enumerate(fields):
            ttk.Label(frame_input, text=f"{f}:").grid(row=0, column=idx * 2, padx=5, pady=8)
            ent = ttk.Entry(frame_input, width=16)
            ent.grid(row=0, column=idx * 2 + 1, padx=5, pady=8)
            self.mem_entries[f] = ent

        frame_btn = ttk.Frame(tab)
        frame_btn.pack(fill="x", padx=10, pady=5)

        ttk.Button(frame_btn, text="Üzv Əlavə et", command=self.add_member_ui).pack(side="left", padx=5)
        ttk.Button(frame_btn, text="Üzvü Sil", command=self.delete_member_ui).pack(side="left", padx=5)

        self.mem_tree = ttk.Treeview(tab, columns=("ID", "Name", "Phone", "Email", "Borrowed"), show="headings")
        for col in ("ID", "Name", "Phone", "Email", "Borrowed"):
            self.mem_tree.heading(col, text=col)
            self.mem_tree.column(col, width=150)
        self.mem_tree.pack(fill="both", expand=True, padx=10, pady=5)

        self.refresh_members()

    def refresh_members(self):
        for item in self.mem_tree.get_children():
            self.mem_tree.delete(item)
        for m in self.lib.members.values():
            borrowed_str = ", ".join(m.borrowed_books) if m.borrowed_books else "Yoxdur"
            self.mem_tree.insert("", "end", values=(m.id, m.name, m.phone, m.email, borrowed_str))

    def add_member_ui(self):
        try:
            vals = [self.mem_entries[k].get() for k in ["ID", "Name", "Phone", "Email"]]
            self.lib.add_member(*vals)
            self.refresh_members()
            messagebox.showinfo("Uğur", "Yeni üzv qeydiyyata alındı!")
        except LibraryException as e:
            messagebox.showerror("Xəta", str(e))

    def delete_member_ui(self):
        try:
            selected = self.mem_tree.selection()
            if not selected:
                raise LibraryException("Silmək üçün cədvəldən üzv seçin!")
            m_id = self.mem_tree.item(selected[0])['values'][0]
            self.lib.delete_member(str(m_id))
            self.refresh_members()
            messagebox.showinfo("Uğur", "Üzv silindi!")
        except LibraryException as e:
            messagebox.showerror("Xəta", str(e))

    # ------------------ BORROW / RETURN TAB ------------------
    def create_borrow_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Kitab Vermə / Qaytarma")

        frame = ttk.LabelFrame(tab, text=" Əməliyyat Panel ")
        frame.pack(padx=30, pady=30, fill="both", expand=True)

        ttk.Label(frame, text="Member ID:", font=("Helvetica", 10, "bold")).grid(row=0, column=0, padx=15, pady=15,
                                                                                 sticky="e")
        self.br_mem_ent = ttk.Entry(frame, width=25)
        self.br_mem_ent.grid(row=0, column=1, padx=15, pady=15)

        ttk.Label(frame, text="Book ID:", font=("Helvetica", 10, "bold")).grid(row=1, column=0, padx=15, pady=15,
                                                                               sticky="e")
        self.br_book_ent = ttk.Entry(frame, width=25)
        self.br_book_ent.grid(row=1, column=1, padx=15, pady=15)

        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=2, column=0, columnspan=2, pady=25)

        ttk.Button(btn_frame, text="Kitabı Oxucuya Ver (Borrow)", command=self.borrow_ui).pack(side="left", padx=10)
        ttk.Button(btn_frame, text="Kitabı Qaytar (Return)", command=self.return_ui).pack(side="left", padx=10)

    def borrow_ui(self):
        try:
            m_id = self.br_mem_ent.get()
            b_id = self.br_book_ent.get()
            self.lib.borrow_book(m_id, b_id)
            self.refresh_books(self.lib.books.values())
            self.refresh_members()
            messagebox.showinfo("Uğur", "Kitab istifadəçiyə verildi!")
        except LibraryException as e:
            messagebox.showerror("Xəta", str(e))

    def return_ui(self):
        try:
            m_id = self.br_mem_ent.get()
            b_id = self.br_book_ent.get()
            self.lib.return_book(m_id, b_id)
            self.refresh_books(self.lib.books.values())
            self.refresh_members()
            messagebox.showinfo("Uğur", "Kitab geri alındı!")
        except LibraryException as e:
            messagebox.showerror("Xəta", str(e))

    # ------------------ STATISTICS TAB ------------------
    def create_stats_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Statistika")

        self.stats_frame = ttk.LabelFrame(tab, text=" Ümumi Kitabxana Göstəriciləri ")
        self.stats_frame.pack(padx=30, pady=30, fill="both", expand=True)

        ttk.Button(tab, text="Statistikanı Yenilə", command=self.refresh_stats).pack(pady=10)
        self.refresh_stats()

    def refresh_stats(self):
        for widget in self.stats_frame.winfo_children():
            widget.destroy()

        stats = self.lib.get_statistics()
        mapping = {
            "Ümumi Kitab Sayı": stats["total_books"],
            "Mövcud Kitablar (Available)": stats["available_books"],
            "Götürülmüş Kitablar (Borrowed)": stats["borrowed_books"],
            "Ümumi Üzv Sayı": stats["total_members"],
            "Ən Çox Kitab Olan Kateqoriya": stats["top_category"]
        }

        for idx, (k, v) in enumerate(mapping.items()):
            ttk.Label(self.stats_frame, text=f"{k}:", font=("Helvetica", 11, "bold")).grid(row=idx, column=0,
                                                                                           sticky="w", padx=25, pady=12)
            ttk.Label(self.stats_frame, text=str(v), font=("Helvetica", 11)).grid(row=idx, column=1, sticky="w",
                                                                                  padx=25, pady=12)


# ==========================================
# MAIN EXECUTION POINT
# ==========================================
if __name__ == "__main__":
    app = LibraryApp()
    app.mainloop()