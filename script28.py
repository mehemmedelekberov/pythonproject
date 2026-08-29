import json
import tkinter as tk
from tkinter import messagebox


class Book:
    def __init__(self, book_id, title, author, year, category, is_available=True):
        self.id = book_id
        self.title = title
        self.author = author
        self.year = year
        self.category = category
        self.is_available = is_available

    def to_dict(self):
        return {
            "title": self.title,
            "author": self.author,
            "year": self.year,
            "category": self.category,
            "is_available": self.is_available
        }

    @classmethod
    def from_dict(cls, book_id, data):
        return cls(
            book_id=book_id,
            title=data.get("title", ""),
            author=data.get("author", ""),
            year=int(data.get("year", 0)),
            category=data.get("category", ""),
            is_available=data.get("is_available", True)
        )


class Member:
    def __init__(self, member_id, name, phone, email, borrowed_books=None):
        self.id = member_id
        self.name = name
        self.phone = phone
        self.email = email
        self.borrowed_books = borrowed_books if borrowed_books is not None else []

    def to_dict(self):
        return {
            "name": self.name,
            "phone": self.phone,
            "email": self.email,
            "borrowed_books": self.borrowed_books
        }

    @classmethod
    def from_dict(cls, member_id, data):
        return cls(
            member_id=member_id,
            name=data.get("name", ""),
            phone=data.get("phone", ""),
            email=data.get("email", ""),
            borrowed_books=data.get("borrowed_books", [])
        )


class DataStorage:
    def __init__(self, books_file="books.json", members_file="members.json"):
        self.books_file = books_file
        self.members_file = members_file

    def load_books(self):
        try:
            with open(self.books_file, "r", encoding="utf-8") as file:
                return json.load(file)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}

    def save_books(self, data):
        with open(self.books_file, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=4)

    def load_members(self):
        try:
            with open(self.members_file, "r", encoding="utf-8") as file:
                return json.load(file)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}

    def save_members(self, data):
        with open(self.members_file, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=4)


class LibraryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Library Management System")
        self.root.geometry("850x600")

        self.storage = DataStorage()
        self.books = {}
        self.members = {}

        self.load_initial_data()
        self.setup_ui()
        self.refresh_all_views()

    def load_initial_data(self):
        raw_books = self.storage.load_books()
        self.books = {b_id: Book.from_dict(b_id, data) for b_id, data in raw_books.items()}

        raw_members = self.storage.load_members()
        self.members = {m_id: Member.from_dict(m_id, data) for m_id, data in raw_members.items()}

    def save_current_state(self):
        books_data = {b_id: book.to_dict() for b_id, book in self.books.items()}
        members_data = {m_id: member.to_dict() for m_id, member in self.members.items()}
        self.storage.save_books(books_data)
        self.storage.save_members(members_data)

    def setup_ui(self):
        nav_bar = tk.Frame(self.root, bg="#e0e0e0", bd=1, relief="raised")
        nav_bar.pack(side="top", fill="x")

        tk.Button(nav_bar, text="Dashboard", width=12, command=lambda: self.show_page("dashboard")).pack(side="left", padx=2, pady=5)
        tk.Button(nav_bar, text="Books", width=12, command=lambda: self.show_page("books")).pack(side="left", padx=2, pady=5)
        tk.Button(nav_bar, text="Members", width=12, command=lambda: self.show_page("members")).pack(side="left", padx=2, pady=5)
        tk.Button(nav_bar, text="Borrow / Return", width=14, command=lambda: self.show_page("borrow")).pack(side="left", padx=2, pady=5)
        tk.Button(nav_bar, text="Search & Sort", width=14, command=lambda: self.show_page("search")).pack(side="left", padx=2, pady=5)

        self.container = tk.Frame(self.root)
        self.container.pack(fill="both", expand=True)

        self.pages = {}
        for page_name in ("dashboard", "books", "members", "borrow", "search"):
            frame = tk.Frame(self.container)
            self.pages[page_name] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

        self.build_dashboard_page()
        self.build_books_page()
        self.build_members_page()
        self.build_borrow_page()
        self.build_search_page()

        self.show_page("dashboard")

    def show_page(self, page_name):
        frame = self.pages[page_name]
        frame.tkraise()

    def refresh_all_views(self):
        self.refresh_books_list()
        self.refresh_members_list()
        self.update_statistics()

    def build_dashboard_page(self):
        p = self.pages["dashboard"]
        tk.Label(p, text="Library Overview & Statistics", font=("Helvetica", 16, "bold")).pack(pady=15)

        stats_box = tk.LabelFrame(p, text="Statistics", padx=10, pady=10)
        stats_box.pack(fill="both", expand=True, padx=20, pady=10)

        self.lbl_total_books = tk.Label(stats_box, text="", font=("Helvetica", 11), anchor="w")
        self.lbl_total_books.pack(fill="x", pady=5)

        self.lbl_avail_books = tk.Label(stats_box, text="", font=("Helvetica", 11), anchor="w")
        self.lbl_avail_books.pack(fill="x", pady=5)

        self.lbl_borrowed_books = tk.Label(stats_box, text="", font=("Helvetica", 11), anchor="w")
        self.lbl_borrowed_books.pack(fill="x", pady=5)

        self.lbl_total_members = tk.Label(stats_box, text="", font=("Helvetica", 11), anchor="w")
        self.lbl_total_members.pack(fill="x", pady=5)

        self.lbl_top_category = tk.Label(stats_box, text="", font=("Helvetica", 11), anchor="w")
        self.lbl_top_category.pack(fill="x", pady=5)

        tk.Button(p, text="Refresh Statistics", command=self.update_statistics).pack(pady=10)

    def update_statistics(self):
        total_b = len(self.books)
        avail_b = 0
        for b in self.books.values():
            if b.is_available:
                avail_b += 1
        borrow_b = total_b - avail_b
        total_m = len(self.members)
        categories = {}
        for book in self.books.values():
            if book.category in categories:
                categories[book.category] += 1
            else:
                categories[book.category] = 1
        top_cat = max(categories, key=categories.get) if categories else "N/A"
        self.lbl_total_books.config(text=f"Total Books: {total_b}")
        self.lbl_avail_books.config(text=f"Available Books: {avail_b}")
        self.lbl_borrowed_books.config(text=f"Borrowed Books: {borrow_b}")
        self.lbl_total_members.config(text=f"Total Members: {total_m}")
        self.lbl_top_category.config(text=f"Top Category: {top_cat}")

    def build_books_page(self):
        p = self.pages["books"]
        form = tk.LabelFrame(p, text="Book Details", padx=10, pady=10)
        form.pack(fill="x", padx=10, pady=5)

        tk.Label(form, text="ID:").grid(row=0, column=0, padx=5, pady=5)
        self.entry_b_id = tk.Entry(form)
        self.entry_b_id.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(form, text="Title:").grid(row=0, column=2, padx=5, pady=5)
        self.entry_b_title = tk.Entry(form)
        self.entry_b_title.grid(row=0, column=3, padx=5, pady=5)

        tk.Label(form, text="Author:").grid(row=1, column=0, padx=5, pady=5)
        self.entry_b_author = tk.Entry(form)
        self.entry_b_author.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(form, text="Year:").grid(row=1, column=2, padx=5, pady=5)
        self.entry_b_year = tk.Entry(form)
        self.entry_b_year.grid(row=1, column=3, padx=5, pady=5)

        tk.Label(form, text="Category:").grid(row=2, column=0, padx=5, pady=5)
        self.entry_b_category = tk.Entry(form)
        self.entry_b_category.grid(row=2, column=1, padx=5, pady=5)

        actions = tk.Frame(p)
        actions.pack(fill="x", padx=10, pady=5)

        tk.Button(actions, text="Add Book", width=12, command=self.handle_add_book).pack(side="left", padx=5)
        tk.Button(actions, text="Edit Book", width=12, command=self.handle_edit_book).pack(side="left", padx=5)
        tk.Button(actions, text="Delete Book", width=12, command=self.handle_delete_book).pack(side="left", padx=5)

        list_frame = tk.Frame(p)
        list_frame.pack(fill="both", expand=True, padx=10, pady=5)

        scroll = tk.Scrollbar(list_frame)
        scroll.pack(side="right", fill="y")

        self.list_books = tk.Listbox(list_frame, font=("Courier", 10), yscrollcommand=scroll.set)
        self.list_books.pack(side="left", fill="both", expand=True)
        scroll.config(command=self.list_books.yview)

        self.list_books.bind("<<ListboxSelect>>", self.on_book_selected)

    def refresh_books_list(self):
        self.list_books.delete(0, tk.END)
        for b_id, book in self.books.items():
            status = "Available" if book.is_available else "Borrowed"
            row = f"{book.id:<8} | {book.title:<20} | {book.author:<15} | {book.year:<6} | {book.category:<12} | {status}"
            self.list_books.insert(tk.END, row)

    def on_book_selected(self, event):
        sel = self.list_books.curselection()
        if sel:
            selected_text = self.list_books.get(sel[0])
            b_id = selected_text.split("|")[0].strip()
            if b_id in self.books:
                book = self.books[b_id]
                self.entry_b_id.delete(0, tk.END)
                self.entry_b_id.insert(0, str(book.id))
                self.entry_b_title.delete(0, tk.END)
                self.entry_b_title.insert(0, str(book.title))
                self.entry_b_author.delete(0, tk.END)
                self.entry_b_author.insert(0, str(book.author))
                self.entry_b_year.delete(0, tk.END)
                self.entry_b_year.insert(0, str(book.year))
                self.entry_b_category.delete(0, tk.END)
                self.entry_b_category.insert(0, str(book.category))

    def handle_add_book(self):
        b_id = self.entry_b_id.get().strip()
        title = self.entry_b_title.get().strip()
        author = self.entry_b_author.get().strip()
        year_str = self.entry_b_year.get().strip()
        category = self.entry_b_category.get().strip()

        if not all([b_id, title, author, year_str, category]):
            messagebox.showerror("Error", "Please fill in all fields!")
            return

        if b_id in self.books:
            messagebox.showerror("Error", f"Book ID '{b_id}' already exists!")
            return

        try:
            year = int(year_str)
        except ValueError:
            messagebox.showerror("Error", "Year must be an integer!")
            return

        self.books[b_id] = Book(b_id, title, author, year, category)
        self.save_current_state()
        self.refresh_all_views()
        messagebox.showinfo("Success", "Book added successfully!")

    def handle_edit_book(self):
        b_id = self.entry_b_id.get().strip()
        if b_id not in self.books:
            messagebox.showerror("Error", "Book not found!")
            return

        try:
            year = int(self.entry_b_year.get().strip())
        except ValueError:
            messagebox.showerror("Error", "Year must be an integer!")
            return

        book = self.books[b_id]
        book.title = self.entry_b_title.get().strip()
        book.author = self.entry_b_author.get().strip()
        book.year = year
        book.category = self.entry_b_category.get().strip()

        self.save_current_state()
        self.refresh_all_views()
        messagebox.showinfo("Success", "Book updated successfully!")

    def handle_delete_book(self):
        b_id = self.entry_b_id.get().strip()
        if b_id not in self.books:
            messagebox.showerror("Error", "Book not found!")
            return

        if not self.books[b_id].is_available:
            messagebox.showerror("Error", "Cannot delete a borrowed book!")
            return

        del self.books[b_id]
        self.save_current_state()
        self.refresh_all_views()
        messagebox.showinfo("Success", "Book deleted successfully!")

    def build_members_page(self):
        p = self.pages["members"]
        form = tk.LabelFrame(p, text="Member Details", padx=10, pady=10)
        form.pack(fill="x", padx=10, pady=5)

        tk.Label(form, text="ID:").grid(row=0, column=0, padx=5, pady=5)
        self.entry_m_id = tk.Entry(form)
        self.entry_m_id.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(form, text="Name:").grid(row=0, column=2, padx=5, pady=5)
        self.entry_m_name = tk.Entry(form)
        self.entry_m_name.grid(row=0, column=3, padx=5, pady=5)

        tk.Label(form, text="Phone:").grid(row=1, column=0, padx=5, pady=5)
        self.entry_m_phone = tk.Entry(form)
        self.entry_m_phone.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(form, text="Email:").grid(row=1, column=2, padx=5, pady=5)
        self.entry_m_email = tk.Entry(form)
        self.entry_m_email.grid(row=1, column=3, padx=5, pady=5)

        actions = tk.Frame(p)
        actions.pack(fill="x", padx=10, pady=5)

        tk.Button(actions, text="Add Member", width=12, command=self.handle_add_member).pack(side="left", padx=5)
        tk.Button(actions, text="Edit Member", width=12, command=self.handle_edit_member).pack(side="left", padx=5)
        tk.Button(actions, text="Delete Member", width=12, command=self.handle_delete_member).pack(side="left", padx=5)

        list_frame = tk.Frame(p)
        list_frame.pack(fill="both", expand=True, padx=10, pady=5)

        scroll = tk.Scrollbar(list_frame)
        scroll.pack(side="right", fill="y")

        self.list_members = tk.Listbox(list_frame, font=("Courier", 10), yscrollcommand=scroll.set)
        self.list_members.pack(side="left", fill="both", expand=True)
        scroll.config(command=self.list_members.yview)

        self.list_members.bind("<<ListboxSelect>>", self.on_member_selected)

    def refresh_members_list(self):
        self.list_members.delete(0, tk.END)
        for m_id, member in self.members.items():
            b_list = ", ".join(member.borrowed_books) if member.borrowed_books else "None"
            row = f"{member.id:<8} | {member.name:<18} | {member.phone:<14} | {member.email:<20} | Borrowed: {b_list}"
            self.list_members.insert(tk.END, row)

    def on_member_selected(self, event):
        sel = self.list_members.curselection()
        if sel:
            selected_text = self.list_members.get(sel[0])
            m_id = selected_text.split("|")[0].strip()
            if m_id in self.members:
                member = self.members[m_id]
                self.entry_m_id.delete(0, tk.END)
                self.entry_m_id.insert(0, str(member.id))
                self.entry_m_name.delete(0, tk.END)
                self.entry_m_name.insert(0, str(member.name))
                self.entry_m_phone.delete(0, tk.END)
                self.entry_m_phone.insert(0, str(member.phone))
                self.entry_m_email.delete(0, tk.END)
                self.entry_m_email.insert(0, str(member.email))

    def handle_add_member(self):
        m_id = self.entry_m_id.get().strip()
        name = self.entry_m_name.get().strip()
        phone = self.entry_m_phone.get().strip()
        email = self.entry_m_email.get().strip()

        if not all([m_id, name, phone, email]):
            messagebox.showerror("Error", "Please fill in all fields!")
            return

        if m_id in self.members:
            messagebox.showerror("Error", f"Member ID '{m_id}' already exists!")
            return

        self.members[m_id] = Member(m_id, name, phone, email)
        self.save_current_state()
        self.refresh_all_views()
        messagebox.showinfo("Success", "Member added successfully!")

    def handle_edit_member(self):
        m_id = self.entry_m_id.get().strip()
        if m_id not in self.members:
            messagebox.showerror("Error", "Member not found!")
            return

        member = self.members[m_id]
        member.name = self.entry_m_name.get().strip()
        member.phone = self.entry_m_phone.get().strip()
        member.email = self.entry_m_email.get().strip()

        self.save_current_state()
        self.refresh_all_views()
        messagebox.showinfo("Success", "Member updated successfully!")

    def handle_delete_member(self):
        m_id = self.entry_m_id.get().strip()
        if m_id not in self.members:
            messagebox.showerror("Error", "Member not found!")
            return

        if self.members[m_id].borrowed_books:
            messagebox.showerror("Error", "Member has unreturned books!")
            return

        del self.members[m_id]
        self.save_current_state()
        self.refresh_all_views()
        messagebox.showinfo("Success", "Member deleted successfully!")

    def build_borrow_page(self):
        p = self.pages["borrow"]
        frame = tk.LabelFrame(p, text="Borrow / Return Actions", padx=15, pady=15)
        frame.pack(padx=20, pady=20, fill="x")

        tk.Label(frame, text="Member ID:").grid(row=0, column=0, padx=10, pady=10)
        self.entry_br_m_id = tk.Entry(frame)
        self.entry_br_m_id.grid(row=0, column=1, padx=10, pady=10)

        tk.Label(frame, text="Book ID:").grid(row=1, column=0, padx=10, pady=10)
        self.entry_br_b_id = tk.Entry(frame)
        self.entry_br_b_id.grid(row=1, column=1, padx=10, pady=10)

        tk.Button(frame, text="Borrow Book", width=12, command=self.handle_borrow).grid(row=2, column=0, padx=10, pady=15)
        tk.Button(frame, text="Return Book", width=12, command=self.handle_return).grid(row=2, column=1, padx=10, pady=15)

    def handle_borrow(self):
        m_id = self.entry_br_m_id.get().strip()
        b_id = self.entry_br_b_id.get().strip()

        if m_id not in self.members:
            messagebox.showerror("Error", "Member not found!")
            return
        if b_id not in self.books:
            messagebox.showerror("Error", "Book not found!")
            return

        book = self.books[b_id]
        if not book.is_available:
            messagebox.showwarning("Warning", "This book is currently borrowed!")
            return

        book.is_available = False
        self.members[m_id].borrowed_books.append(b_id)

        self.save_current_state()
        self.refresh_all_views()
        messagebox.showinfo("Success", "Book borrowed successfully!")

    def handle_return(self):
        m_id = self.entry_br_m_id.get().strip()
        b_id = self.entry_br_b_id.get().strip()

        if m_id not in self.members:
            messagebox.showerror("Error", "Member not found!")
            return
        if b_id not in self.books:
            messagebox.showerror("Error", "Book not found!")
            return

        member = self.members[m_id]
        if b_id not in member.borrowed_books:
            messagebox.showerror("Error", "This book was not borrowed by this member!")
            return

        self.books[b_id].is_available = True
        member.borrowed_books.remove(b_id)

        self.save_current_state()
        self.refresh_all_views()
        messagebox.showinfo("Success", "Book returned successfully!")

    def build_search_page(self):
        p = self.pages["search"]
        top_frame = tk.Frame(p)
        top_frame.pack(fill="x", padx=10, pady=10)

        tk.Label(top_frame, text="Search:").pack(side="left", padx=2)
        self.entry_search = tk.Entry(top_frame, width=15)
        self.entry_search.pack(side="left", padx=5)

        self.search_field_var = tk.StringVar(value="title")
        search_menu = tk.OptionMenu(top_frame, self.search_field_var, "id", "title", "author", "category")
        search_menu.pack(side="left", padx=5)

        tk.Button(top_frame, text="Search", command=self.handle_search).pack(side="left", padx=5)

        tk.Label(top_frame, text="Sort:").pack(side="left", padx=(15, 2))
        self.sort_option_var = tk.StringVar(value="Title -> A-Z")
        sort_menu = tk.OptionMenu(
            top_frame,
            self.sort_option_var,
            "Title -> A-Z",
            "Author -> A-Z",
            "Year -> Ascending",
            "Year -> Descending",
            "Category -> A-Z"
        )
        sort_menu.pack(side="left", padx=5)

        tk.Button(top_frame, text="Sort", command=self.handle_sort).pack(side="left", padx=5)

        list_frame = tk.Frame(p)
        list_frame.pack(fill="both", expand=True, padx=10, pady=10)

        scroll = tk.Scrollbar(list_frame)
        scroll.pack(side="right", fill="y")

        self.list_search = tk.Listbox(list_frame, font=("Courier", 10), yscrollcommand=scroll.set)
        self.list_search.pack(side="left", fill="both", expand=True)
        scroll.config(command=self.list_search.yview)

    def handle_search(self):
        query = self.entry_search.get().strip().lower()
        field = self.search_field_var.get()

        self.list_search.delete(0, tk.END)

        for b_id, book in self.books.items():
            val = str(b_id) if field == "id" else str(getattr(book, field, ""))
            if query in val.lower():
                status = "Available" if book.is_available else "Borrowed"
                row = f"{book.id:<8} | {book.title:<20} | {book.author:<15} | {book.year:<6} | {book.category:<12} | {status}"
                self.list_search.insert(tk.END, row)

    def handle_sort(self):
        option = self.sort_option_var.get()
        book_list = list(self.books.values())

        if option == "Title -> A-Z":
            book_list.sort(key=lambda x: x.title.lower())
        elif option == "Author -> A-Z":
            book_list.sort(key=lambda x: x.author.lower())
        elif option == "Year -> Ascending":
            book_list.sort(key=lambda x: x.year)
        elif option == "Year -> Descending":
            book_list.sort(key=lambda x: x.year, reverse=True)
        elif option == "Category -> A-Z":
            book_list.sort(key=lambda x: x.category.lower())

        self.list_search.delete(0, tk.END)

        for book in book_list:
            status = "Available" if book.is_available else "Borrowed"
            row = f"{book.id:<8} | {book.title:<20} | {book.author:<15} | {book.year:<6} | {book.category:<12} | {status}"
            self.list_search.insert(tk.END, row)


if __name__ == "__main__":
    root = tk.Tk()
    app = LibraryApp(root)
    root.mainloop()