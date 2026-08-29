import json
import unittest
import tkinter as tk
from tkinter import messagebox, ttk


class Book:

  def __init__(
      self, book_id, title, author, year, category, availability_status=True
  ):
    self.book_id = str(book_id)
    self.title = title
    self.author = author
    self.year = int(year)
    self.category = category
    self.availability_status = bool(availability_status)

  def dictb(self):
    return {
        "book_id": self.book_id,
        "title": self.title,
        "author": self.author,
        "year": self.year,
        "category": self.category,
        "availability": self.availability_status,
    }


class Member:

  def __init__(self, member_id, name, phone, email, borrowed_books=None):
    self.member_id = str(member_id)
    self.name = name
    self.phone = str(phone)
    self.email = email
    self.borrowed_books = borrowed_books if borrowed_books is not None else []

  def dictm(self):
    return {
        "member_id": self.member_id,
        "name": self.name,
        "phone": self.phone,
        "email": self.email,
        "borrowed_books": self.borrowed_books,
    }


class Library:

  def __init__(self, books_file="books.json", members_file="members.json"):
    self.books_file = books_file
    self.members_file = members_file
    self.books = []
    self.members = []
    self.loadddata()

  def loadddata(self):
    try:
      with open(self.books_file, "r", encoding="utf-8") as f:
        data = json.load(f)
        self.books = [
            Book(
                i["book_id"],
                i["title"],
                i["author"],
                i["year"],
                i["category"],
                i["availability"],
            )
            for i in data
        ]
    except Exception:
      self.books = []

    try:
      with open(self.members_file, "r", encoding="utf-8") as f:
        data = json.load(f)
        self.members = [
            Member(
                i["member_id"],
                i["name"],
                i["phone"],
                i["email"],
                i["borrowed_books"],
            )
            for i in data
        ]
    except Exception:
      self.members = []

  def saveedata(self):
    try:
      books_list = []
      for b in self.books:
        books_list.append(b.dictb())
      with open(self.books_file, "w", encoding="utf-8") as g:
        json.dump(books_list, g, indent=4, ensure_ascii=False)
    except Exception as e:
      print(f"Error saving books: {e}")

    try:
      members_list = []
      for m in self.members:
        members_list.append(m.dictm())
      with open(self.members_file, "w", encoding="utf-8") as h:
        json.dump(members_list, h, indent=4, ensure_ascii=False)
    except Exception as e:
      print(f"Error saving members: {e}")


  def add_book(self, book):
    for b in self.books:
      if str(b.book_id) == str(book.book_id):
        raise ValueError("A book with this ID already exists!")
    self.books.append(book)
    self.saveedata()

  def edit_book(self, book_id, title, author, year, category):
    book = self.findbookid(book_id)
    if not book:
      raise ValueError("Book not found!")
    book.title = title
    book.author = author
    book.year = int(year)
    book.category = category
    self.saveedata()

  def delete_book(self, book_id):
    book = self.findbookid(book_id)
    if not book:
      raise ValueError("Book not found!")
    if not book.availability_status:
      raise ValueError("Cannot delete a borrowed book!")
    self.books.remove(book)
    self.saveedata()

  def findbookid(self, book_id):
    for b in self.books:
      if str(b.book_id) == str(book_id):
        return b
    return None

  def search_books(self, searchid, search_by):
    searchid = str(searchid).lower()
    result = []
    for b in self.books:
      if search_by == "ID" and searchid in b.book_id.lower():
        result.append(b)
      elif search_by == "Title" and searchid in b.title.lower():
        result.append(b)
      elif search_by == "Author" and searchid in b.author.lower():
        result.append(b)
      elif search_by == "Category" and searchid in b.category.lower():
        result.append(b)
    return result

  def sort_books(self, sort_by):
    if sort_by == "Title → A-Z":
      return sorted(self.books, key=lambda x: x.title.lower())
    elif sort_by == "Author → A-Z":
      return sorted(self.books, key=lambda x: x.author.lower())
    elif sort_by == "Year → Ascending":
      return sorted(self.books, key=lambda x: x.year)
    elif sort_by == "Year → Descending":
      return sorted(self.books, key=lambda x: x.year, reverse=True)
    elif sort_by == "Category → A-Z":
      return sorted(self.books, key=lambda x: x.category.lower())
    return self.books

  def add_member(self, member):
    for m in self.members:
      if m.member_id == member.member_id:
        raise ValueError("A member with this ID already exists!")
    self.members.append(member)
    self.saveedata()

  def edit_member(self, member_id, name, email, phone):
    member = self.findmemberid(member_id)
    if not member:
      raise ValueError("Member not found!")
    member.name = name
    member.email = email
    member.phone = phone
    self.saveedata()

  def delete_member(self, member_id):
    member = self.findmemberid(member_id)
    if not member:
      raise ValueError("A member with this ID doesn't exist!")
    if member.borrowed_books:
      raise ValueError("Cannot delete a member who has borrowed books!")
    self.members.remove(member)
    self.saveedata()

  def findmemberid(self, member_id):
    for m in self.members:
      if m.member_id == member_id:
        return m
    return None

  def borrow_book(self, member_id, book_id):
    member = self.findmemberid(member_id)
    book = self.findbookid(book_id)
    if not member:
      raise ValueError("Member not found!")
    if not book:
      raise ValueError("Book not found!")
    if not book.availability_status:
      raise ValueError("This book is already borrowed!")

    book.availability_status = False
    member.borrowed_books.append(book.book_id)
    self.saveedata()

  def return_book(self, member_id, book_id):
    member = self.findmemberid(member_id)
    book = self.findbookid(book_id)
    if not member:
      raise ValueError("Member not found!")
    if not book:
      raise ValueError("Book not found!")
    if book.book_id not in member.borrowed_books:
      raise ValueError("This book was not borrowed by this member!")

    book.availability_status = True
    member.borrowed_books.remove(book.book_id)
    self.saveedata()

  def get_statistics(self):
    total_books = len(self.books)
    available_books_count = 0
    for b in self.books:
      if b.availability_status:
        available_books_count += 1
    borrowed_books = total_books - available_books_count
    total_members = len(self.members)

    category_counts = {}
    for b in self.books:
      if b.category in category_counts:
        category_counts[b.category] += 1
      else:
        category_counts[b.category] = 1

    top_category = "None"
    if category_counts:
      top_category = max(category_counts, key=category_counts.get)

    return {
        "total_books": total_books,
        "available_books": available_books_count,
        "borrowed_books": borrowed_books,
        "total_members": total_members,
        "top_category": top_category,
    }


class LibraryApp:

  def __init__(self, root):
    self.root = root
    self.root.title("Library Management Dashboard")
    self.root.geometry("880x620")

    self.lib = Library()

    self.notebook = ttk.Notebook(self.root)
    self.notebook.pack(expand=True, fill="both", padx=10, pady=10)

    self.tab_dash = ttk.Frame(self.notebook)
    self.tab_books = ttk.Frame(self.notebook)
    self.tab_members = ttk.Frame(self.notebook)
    self.tab_borrow = ttk.Frame(self.notebook)
    self.tab_search = ttk.Frame(self.notebook)
    self.tab_stats = ttk.Frame(self.notebook)

    self.notebook.add(self.tab_dash, text="Dashboard")
    self.notebook.add(self.tab_books, text="Books")
    self.notebook.add(self.tab_members, text="Members")
    self.notebook.add(self.tab_borrow, text="Borrow / Return")
    self.notebook.add(self.tab_search, text="Search & Sort")
    self.notebook.add(self.tab_stats, text="Statistics")

    self.dashboardtab()
    self.bookstabb()
    self.memberstab()
    self.borrowtab()
    self.searchtab()
    self.statstab()

  def clearentries(self, *entries):
    for entry in entries:
      entry.delete(0, tk.END)

  def dashboardtab(self):
    lbl = ttk.Label(
        self.tab_dash,
        text="Welcome to Library Management System",
        font=("Arial", 26, "bold"),
    )
    lbl.pack(expand=True)

  def bookstabb(self):
    f = ttk.LabelFrame(self.tab_books, text="Book Actions")
    f.pack(fill="x", padx=10, pady=10)

    ttk.Label(f, text="ID:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
    self.bbbid = ttk.Entry(f, width=10)
    self.bbbid.grid(row=0, column=1, padx=5, pady=5)

    ttk.Label(f, text="Title:").grid(
        row=0, column=2, padx=5, pady=5, sticky="w"
    )
    self.bbbtitle = ttk.Entry(f, width=15)
    self.bbbtitle.grid(row=0, column=3, padx=5, pady=5)

    ttk.Label(f, text="Author:").grid(
        row=0, column=4, padx=5, pady=5, sticky="w"
    )
    self.bbbauthor = ttk.Entry(f, width=15)
    self.bbbauthor.grid(row=0, column=5, padx=5, pady=5)

    ttk.Label(f, text="Year:").grid(
        row=1, column=0, padx=5, pady=5, sticky="w"
    )
    self.bbbyear = ttk.Entry(f, width=10)
    self.bbbyear.grid(row=1, column=1, padx=5, pady=5)

    ttk.Label(f, text="Category:").grid(
        row=1, column=2, padx=5, pady=5, sticky="w"
    )
    self.bbbcate = ttk.Entry(f, width=15)
    self.bbbcate.grid(row=1, column=3, padx=5, pady=5)

    ttk.Button(f, text="Add Book", command=self.bookuuu).grid(
        row=2, column=0, columnspan=2, padx=5, pady=10
    )
    ttk.Button(f, text="Edit Selected", command=self.editbookuu).grid(
        row=2, column=2, columnspan=2, padx=5, pady=10
    )
    ttk.Button(f, text="Delete Selected", command=self.deletebookuu).grid(
        row=2, column=4, columnspan=2, padx=5, pady=10
    )

    self.book_tree = ttk.Treeview(
        self.tab_books,
        columns=("ID", "Title", "Author", "Year", "Category", "Status"),
        show="headings",
    )
    for col in ("ID", "Title", "Author", "Year", "Category", "Status"):
      self.book_tree.heading(col, text=col)
      self.book_tree.column(col, width=120)
    self.book_tree.pack(fill="both", expand=True, padx=10, pady=10)
    self.refresh_books()


  def refresh_books(self):
    for row in self.book_tree.get_children():
      self.book_tree.delete(row)
    for b in self.lib.books:
      status = "Available" if b.availability_status else "Borrowed"
      self.book_tree.insert(
          "",
          "end",
          values=(b.book_id, b.title, b.author, b.year, b.category, status),
      )

  def selecmember(self, event):
    selected = self.member_tree.selection()
    if selected:
      v = self.member_tree.item(selected[0])["values"]
      self.clearentries(self.mmmid, self.mmmname, self.mmmphone, self.mmmemail)
      self.mmmid.insert(0, str(v[0]))
      self.mmmname.insert(0, str(v[1]))
      self.mmmphone.insert(0, str(v[2]))
      self.mmmemail.insert(0, str(v[3]))

    self.member_tree.bind("<<TreeviewSelect>>", self.selecmember)
  def bookuuu(self):
    try:
      new_b = Book(
          self.bbbid.get(),
          self.bbbtitle.get(),
          self.bbbauthor.get(),
          self.bbbyear.get(),
          self.bbbcate.get(),
      )
      self.lib.add_book(new_b)
      self.refresh_books()
      self.clearentries(
          self.bbbid, self.bbbtitle, self.bbbauthor, self.bbbyear, self.bbbcate
      )
      messagebox.showinfo("Success", "Book added successfully!")
    except Exception as e:
      messagebox.showerror("Error", str(e))

    self.ustatsu()

  def editbookuu(self):
    try:
      self.lib.edit_book(
          self.bbbid.get(),
          self.bbbtitle.get(),
          self.bbbauthor.get(),
          self.bbbyear.get(),
          self.bbbcate.get(),
      )
      self.refresh_books()
      self.clearentries(
          self.bbbid, self.bbbtitle, self.bbbauthor, self.bbbyear, self.bbbcate
      )
      messagebox.showinfo("Success", "Book updated successfully!")
    except Exception as e:
      messagebox.showerror("Error", str(e))
    self.ustatsu()

  def deletebookuu(self):
    selected = self.book_tree.selection()
    if not selected:
      messagebox.showwarning("Warning", "Please select a book to delete.")
      return
    book_id = self.book_tree.item(selected[0])["values"][0]
    try:
      self.lib.delete_book(str(book_id))
      self.refresh_books()
      self.clearentries(
          self.bbbid, self.bbbtitle, self.bbbauthor, self.bbbyear, self.bbbcate
      )
      messagebox.showinfo("Success", "Book deleted successfully!")
    except Exception as e:
      messagebox.showerror("Error", str(e))
    self.ustatsu()

  def memberstab(self):
    f = ttk.LabelFrame(self.tab_members, text="Member Actions")
    f.pack(fill="x", padx=10, pady=10)

    ttk.Label(f, text="ID:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
    self.mmmid = ttk.Entry(f, width=12)
    self.mmmid.grid(row=0, column=1, padx=5, pady=5)

    ttk.Label(f, text="Name:").grid(row=0, column=2, padx=5, pady=5, sticky="w")
    self.mmmname = ttk.Entry(f, width=15)
    self.mmmname.grid(row=0, column=3, padx=5, pady=5)

    ttk.Label(f, text="Phone:").grid(
        row=1, column=0, padx=5, pady=5, sticky="w"
    )
    self.mmmphone = ttk.Entry(f, width=12)
    self.mmmphone.grid(row=1, column=1, padx=5, pady=5)

    ttk.Label(f, text="Email:").grid(
        row=1, column=2, padx=5, pady=5, sticky="w"
    )
    self.mmmemail = ttk.Entry(f, width=15)
    self.mmmemail.grid(row=1, column=3, padx=5, pady=5)

    ttk.Button(f, text="Add Member", command=self.membersuuu).grid(
        row=2, column=0, columnspan=2, padx=5, pady=10
    )
    ttk.Button(f, text="Edit Selected", command=self.editmemberu).grid(
        row=2, column=2, columnspan=2, padx=5, pady=10
    )
    ttk.Button(f, text="Delete Selected", command=self.deletememberuu).grid(
        row=2, column=4, columnspan=2, padx=5, pady=10
    )

    self.member_tree = ttk.Treeview(
        self.tab_members,
        columns=("ID", "Name", "Phone", "Email", "Borrowed Count"),
        show="headings",
    )
    for col in ("ID", "Name", "Phone", "Email", "Borrowed Count"):
      self.member_tree.heading(col, text=col)
      self.member_tree.column(col, width=130)
    self.member_tree.pack(fill="both", expand=True, padx=10, pady=10)

    self.refresh_members()

  def refresh_members(self):
    for row in self.member_tree.get_children():
      self.member_tree.delete(row)
    for m in self.lib.members:
      self.member_tree.insert(
          "",
          "end",
          values=(
              m.member_id,
              m.name,
              m.phone,
              m.email,
              len(m.borrowed_books),
          ),
      )

  def membersuuu(self):
    try:
      newmmm = Member(
          self.mmmid.get(),
          self.mmmname.get(),
          self.mmmphone.get(),
          self.mmmemail.get(),
      )
      self.lib.add_member(newmmm)
      self.refresh_members()
      self.clearentries(self.mmmid, self.mmmname, self.mmmphone, self.mmmemail)
      messagebox.showinfo("Success", "Member added successfully!")
    except Exception as e:
      messagebox.showerror("Error", str(e))

    self.ustatsu()
  def editmemberu(self):
    try:
      self.lib.edit_member(
          self.mmmid.get(),
          self.mmmname.get(),
          self.mmmemail.get(),
          self.mmmphone.get(),
      )
      self.refresh_members()
      self.clearentries(self.mmmid, self.mmmname, self.mmmphone, self.mmmemail)
      messagebox.showinfo("Success", "Member updated successfully!")
    except Exception as e:
      messagebox.showerror("Error", str(e))

  def deletememberuu(self):
    selected = self.member_tree.selection()
    if not selected:
      messagebox.showwarning("Warning", "Please select a member to delete.")
      return
    member_id = self.member_tree.item(selected[0])["values"][0]
    try:
      self.lib.delete_member(str(member_id))
      self.refresh_members()
      self.clearentries(self.mmmid, self.mmmname, self.mmmphone, self.mmmemail)
      messagebox.showinfo("Success", "Member deleted successfully!")
    except Exception as e:
      messagebox.showerror("Error", str(e))

    self.ustatsu()

  def borrowtab(self):
    f = ttk.LabelFrame(self.tab_borrow, text="Borrow / Return Operations")
    f.pack(fill="x", padx=20, pady=40)

    ttk.Label(f, text="Member ID:").grid(
        row=0, column=0, padx=10, pady=15, sticky="w"
    )
    self.c_m_id = ttk.Entry(f, width=20)
    self.c_m_id.grid(row=0, column=1, padx=10, pady=15)

    ttk.Label(f, text="Book ID:").grid(
        row=1, column=0, padx=10, pady=15, sticky="w"
    )
    self.c_b_id = ttk.Entry(f, width=20)
    self.c_b_id.grid(row=1, column=1, padx=10, pady=15)

    ttk.Button(f, text="Borrow Book", command=self.borrowuuu).grid(
        row=2, column=0, padx=10, pady=15
    )
    ttk.Button(f, text="Return Book", command=self.returnuu).grid(
        row=2, column=1, padx=10, pady=15
    )

  def borrowuuu(self):
    try:
      self.lib.borrow_book(self.c_m_id.get(), self.c_b_id.get())
      self.refresh_books()
      self.refresh_members()
      self.clearentries(self.c_m_id, self.c_b_id)
      messagebox.showinfo("Success", "Book borrowed successfully!")
    except Exception as e:
      messagebox.showerror("Error", str(e))
    self.ustatsu()


  def returnuu(self):
    try:
      self.lib.return_book(self.c_m_id.get(), self.c_b_id.get())
      self.refresh_books()
      self.refresh_members()
      self.clearentries(self.c_m_id, self.c_b_id)
      messagebox.showinfo("Success", "Book returned successfully!")
    except Exception as e:
      messagebox.showerror("Error", str(e))

    self.ustatsu()
  def searchtab(self):
    f = ttk.LabelFrame(self.tab_search, text="Search & Sort Catalog")
    f.pack(fill="x", padx=10, pady=10)

    ttk.Label(f, text="Enter ID:").grid(
        row=0, column=0, padx=5, pady=5, sticky="w"
    )
    self.s_entry = ttk.Entry(f, width=15)
    self.s_entry.grid(row=0, column=1, padx=5, pady=5)

    ttk.Label(f, text="By:").grid(row=0, column=2, padx=5, pady=5, sticky="w")
    self.s_by = ttk.Combobox(
        f,
        values=["Title", "Author", "Category", "ID"],
        width=10,
        state="readonly",
    )
    self.s_by.grid(row=0, column=3, padx=5, pady=5)
    self.s_by.set("Title")

    ttk.Button(f, text="Search", command=self.searchuuu).grid(
        row=0, column=4, padx=5, pady=5
    )

    ttk.Label(f, text="Sort By:").grid(
        row=1, column=0, padx=5, pady=5, sticky="w"
    )
    self.sort_by = ttk.Combobox(
        f,
        values=[
            "Title → A-Z",
            "Author → A-Z",
            "Year → Ascending",
            "Year → Descending",
            "Category → A-Z",
        ],
        width=16,
        state="readonly",
    )
    self.sort_by.grid(row=1, column=1, padx=5, pady=5)
    self.sort_by.set("Title → A-Z")

    ttk.Button(f, text="Sort", command=self.sorti).grid(
        row=1, column=2, padx=5, pady=5
    )

    self.search_tree = ttk.Treeview(
      self.tab_search,
      columns=("ID", "Title", "Author", "Year", "Category", "Status"),
      show="headings",
    )
    for col in ("ID", "Title", "Author", "Year", "Category", "Status"):
      self.search_tree.heading(col, text=col)
      self.search_tree.column(col, width=120)
    self.search_tree.pack(fill="both", expand=True, padx=10, pady=10)

  def searchuuu(self):
    for row in self.search_tree.get_children():
      self.search_tree.delete(row)
    results = self.lib.search_books(self.s_entry.get(), self.s_by.get())
    for b in results:
      status = "Available" if b.availability_status else "Borrowed"
      self.search_tree.insert(
        "",
        "end",
        values=(b.book_id, b.title, b.author, b.year, b.category, status),
      )

  def sorti(self):
    for row in self.search_tree.get_children():
      self.search_tree.delete(row)
    results = self.lib.sort_books(self.sort_by.get())
    for b in results:
      status = "Available" if b.availability_status else "Borrowed"
      self.search_tree.insert(
          "",
          "end",
          values=(b.book_id, b.title, b.author, b.year, b.category, status),
      )

  def statstab(self):
    f = ttk.Frame(self.tab_stats)
    f.pack(expand=True, fill="both", padx=20, pady=20)

    self.stat_lbl = ttk.Label(f, text="", font=("Arial", 12), justify="left")
    self.stat_lbl.pack(anchor="w", pady=20, padx=10)
    self.ustatsu()

  def ustatsu(self):
    stats = self.lib.get_statistics()
    text = (
        f"Library Statistics Dashboard\n"
        f"Total Books: {stats["total_books"]}\n"
        f"Available Books: {stats["available_books"]}\n"
        f"Borrowed Books: {stats["borrowed_books"]}\n"
        f"Total Members: {stats["total_members"]}\n"
        f"Most Popular Category: {stats["top_category"]}"
    )
    self.stat_lbl.config(text=text)
class LibraryUnitTest(unittest.TestCase):
  def tempfiles(self):
    self.test_books_file = "temp_test_books.json"
    self.test_members_file = "temp_test_members.json"
    self.lib = Library(
      books_file=self.test_books_file, members_file=self.test_members_file
    )
    self.lib.books = []
    self.lib.members = []
  def test_addbook(self):
    self.tempfiles()
    b1 = Book("1", "pypy", "phph", "2011", "python")
    self.lib.add_book(b1)
    self.assertEqual(b1.book_id, "1")

  def test_addmember(self):
    self.tempfiles()
    m1 = Member("1", "Huseyn", "010100101", "husqhueiubfiw@gmail.com")
    self.lib.add_member(m1)
    self.assertEqual(m1.member_id, "1")
  def test_deletebook(self):
    self.tempfiles()
    b2 = Book("2", "pyp2y", "ph2ph", "22011", "pyt2hon")
    self.lib.add_book(b2)
    self.lib.delete_book(b2.book_id)
    self.assertEqual(len(self.lib.books), 0)
  def test_deletemember(self):
    self.tempfiles()
    m2 = Member("2", "Yusif", "12094810923", "eqdsofmwofwoemfowe@gmail.com")
    self.lib.add_member(m2)
    self.lib.delete_member(m2.member_id)
    self.assertEqual(len(self.lib.members), 0)
  def test_searchbook(self):
    self.tempfiles()
    b3 = Book("3", "pypyyy", "phphhh", "202211", "pytddhon")
    self.lib.add_book(b3)
    results = self.lib.search_books("pypy", "Title")
    self.assertEqual(len(results), 1)


if __name__ == "__main__":
  root = tk.Tk()
  app = LibraryApp(root)
  root.mainloop()
  unittest.main()