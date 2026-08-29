import json
import tkinter as tk
from tkinter import messagebox

books = {}
members = {}

BOOKS_FILE = "books.json"
MEMBERS_FILE = "members.json"

root = tk.Tk()
root.title("Library Management System")
root.geometry("850x550")


def show_tab(tab_frame):
    for tab in tabs.values():
        tab.pack_forget()
    tab_frame.pack(fill="both", expand=True)


nav_frame = tk.Frame(root, bg="#d9d9d9")
nav_frame.pack(fill="x", side="top")

tabs = {}
tab_names = [
    "Dashboard",
    "Books",
    "Members",
    "Borrow/Return",
    "Search/Sort",
    "Statistics",
]

for name in tab_names:
    tab_frame = tk.Frame(root)
    tabs[name] = tab_frame
    btn = tk.Button(
        nav_frame,
        text=name,
        command=lambda f=tab_frame: show_tab(f),
        padx=10,
        pady=5,
    )
    btn.pack(side="left")

bookssheet = tabs["Books"]
show_tab(bookssheet)

header_frame = tk.Frame(bookssheet, bg="lightgray")
header_frame.pack(fill="x", side="top")

title_label = tk.Label(
    header_frame,
    text="Books Details",
    bg="lightgray",
    font=("Arial", 12, "bold"),
)
title_label.pack(pady=10)

content_frame = tk.Frame(bookssheet, padx=15, pady=15)
content_frame.pack(fill="both", expand=True)

form_frame = tk.Frame(content_frame)
form_frame.pack(side="left", anchor="n", padx=(0, 20))

tk.Label(form_frame, text="ID:").grid(row=0, column=0, sticky="w", pady=5)
entry_id = tk.Entry(form_frame, width=25)
entry_id.grid(row=0, column=1, pady=5, padx=5)

tk.Label(form_frame, text="Title:").grid(row=1, column=0, sticky="w", pady=5)
entry_title = tk.Entry(form_frame, width=25)
entry_title.grid(row=1, column=1, pady=5, padx=5)

tk.Label(form_frame, text="Author:").grid(row=2, column=0, sticky="w", pady=5)
entry_author = tk.Entry(form_frame, width=25)
entry_author.grid(row=2, column=1, pady=5, padx=5)

tk.Label(form_frame, text="Year:").grid(row=3, column=0, sticky="w", pady=5)
entry_year = tk.Entry(form_frame, width=25)
entry_year.grid(row=3, column=1, pady=5, padx=5)

tk.Label(form_frame, text="Category:").grid(row=4, column=0, sticky="w", pady=5)
entry_category = tk.Entry(form_frame, width=25)
entry_category.grid(row=4, column=1, pady=5, padx=5)

tk.Label(form_frame, text="Status:").grid(row=5, column=0, sticky="w", pady=5)
status_var = tk.StringVar(root)
status_var.set("Available")
status_menu = tk.OptionMenu(form_frame, status_var, "Available", "Borrowed", "Reserved")
status_menu.config(width=20)
status_menu.grid(row=5, column=1, pady=5, padx=5, sticky="w")

tk.Label(form_frame, text="Sort By:").grid(row=6, column=0, sticky="w", pady=5)
sort_var = tk.StringVar(root)
sort_var.set("Title -> A-Z")

list_frame = tk.Frame(content_frame)
list_frame.pack(side="right", fill="both", expand=True)

listbox = tk.Listbox(list_frame, font=("Courier", 10), selectmode=tk.SINGLE)
scrollbar = tk.Scrollbar(
    list_frame, orient="vertical", command=listbox.yview
)
listbox.configure(yscrollcommand=scrollbar.set)

listbox.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")

memberssheet = tabs["Members"]
show_tab(memberssheet)

header_frame1 = tk.Frame(memberssheet, bg="lightgray")
header_frame1.pack(fill="x", side="top")

title_label1 = tk.Label(
    header_frame1,
    text="Members Details",
    bg="lightgray",
    font=("Arial", 12, "bold"),
)
title_label1.pack(pady=10)

content_frame1 = tk.Frame(memberssheet, padx=15, pady=15)
content_frame1.pack(fill="both", expand=True)

form_frame1 = tk.Frame(content_frame1)
form_frame1.pack(side="left", anchor="n", padx=(0, 20))

tk.Label(form_frame1, text="ID:").grid(row=0, column=0, sticky="w", pady=5)
entry_id1 = tk.Entry(form_frame1, width=25)
entry_id1.grid(row=0, column=1, pady=5, padx=5)



def infos():
    global books, members
    try:
        with open(BOOKS_FILE, "r") as file:
            books = json.load(file)
    except Exception:
        books = {}

    try:
        with open(MEMBERS_FILE, "r") as file:
            members = json.load(file)
    except Exception:
        members = {}


def savedata():
    try:
        with open(BOOKS_FILE, "w") as file:
            json.dump(books, file, indent=4)
        with open(MEMBERS_FILE, "w") as file:
            json.dump(members, file, indent=4)
    except Exception as e:
        messagebox.showerror(
            "Error", f"Something went wrong while saving data: {e}"
        )


def get_sorted_books():
    sorted_items = list(books.items())
    sort_criterion = sort_var.get()

    if sort_criterion == "Title -> A-Z":
        sorted_items.sort(key=lambda item: item[1].get("title", "").lower())
    elif sort_criterion == "Author -> A-Z":
        sorted_items.sort(key=lambda item: item[1].get("author", "").lower())
    elif sort_criterion == "Year -> ascending":
        sorted_items.sort(key=lambda item: int(item[1].get("year", 0)) if str(item[1].get("year", "")).isdigit() else 0)
    elif sort_criterion == "Year -> descending":
        sorted_items.sort(key=lambda item: int(item[1].get("year", 0)) if str(item[1].get("year", "")).isdigit() else 0, reverse=True)
    elif sort_criterion == "Category -> A-Z":
        sorted_items.sort(key=lambda item: item[1].get("category", "").lower())

    return sorted_items


def refresh_list():
    listbox.delete(0, tk.END)
    sorted_books = get_sorted_books()

    for b_id, b_info in sorted_books:
        title = b_info.get("title", "")
        author = b_info.get("author", "")
        year = b_info.get("year", "")
        cat = b_info.get("category", "")
        status = b_info.get("status", "Available")
        display_text = f"ID:{b_id}, Title:{title}, Author:{author}, Year:{year}, Category:{cat}, Status:{status}"
        listbox.insert(tk.END, display_text)


def sort_changed(*args):
    if listbox.size() > 0:
        refresh_list()

sort_var.trace_add("write", sort_changed)

sort_menu = tk.OptionMenu(
    form_frame,
    sort_var,
    "Title -> A-Z",
    "Author -> A-Z",
    "Year -> ascending",
    "Year -> descending",
    "Category -> A-Z",
)
sort_menu.config(width=20)
sort_menu.grid(row=6, column=1, pady=5, padx=5, sticky="w")


def clear_entries():
    entry_id.delete(0, tk.END)
    entry_title.delete(0, tk.END)
    entry_author.delete(0, tk.END)
    entry_year.delete(0, tk.END)
    entry_category.delete(0, tk.END)
    status_var.set("Available")


def on_listbox_select(event=None):
    selected_indices = listbox.curselection()
    if not selected_indices:
        return

    index = selected_indices[0]
    sorted_books = get_sorted_books()
    b_id, b_info = sorted_books[index]

    clear_entries()
    entry_id.insert(0, b_id)
    entry_title.insert(0, b_info.get("title", ""))
    entry_author.insert(0, b_info.get("author", ""))
    entry_year.insert(0, b_info.get("year", ""))
    entry_category.insert(0, b_info.get("category", ""))
    status_var.set(b_info.get("status", "Available"))


listbox.bind("<<ListboxSelect>>", on_listbox_select)


def view_books():
    refresh_list()
    if not books:
        messagebox.showinfo("Info", "No books available to show.")


def add_book():
    book_id = entry_id.get().strip()
    title = entry_title.get().strip()
    author = entry_author.get().strip()
    year = entry_year.get().strip()
    category = entry_category.get().strip()
    status = status_var.get()

    if not book_id or not title or not author:
        messagebox.showwarning(
            "Warning", "Please fill in ID, Title, and Author!"
        )
        return

    if book_id in books:
        messagebox.showerror(
            "Error", f"Book with ID '{book_id}' already exists!"
        )
        return

    books[book_id] = {
        "title": title,
        "author": author,
        "year": year,
        "category": category,
        "status": status,
        "is_borrowed": status == "Borrowed",
    }

    savedata()
    refresh_list()
    clear_entries()
    messagebox.showinfo("Success", "Book added successfully!")


def edit_book():
    book_id = entry_id.get().strip()

    if not book_id:
        messagebox.showwarning("Warning", "Please select a book to edit!")
        return

    if book_id not in books:
        messagebox.showerror("Error", f"Book with ID '{book_id}' not found!")
        return

    title = entry_title.get().strip()
    author = entry_author.get().strip()
    year = entry_year.get().strip()
    category = entry_category.get().strip()
    status = status_var.get()

    if not title or not author:
        messagebox.showwarning(
            "Warning", "Title and Author cannot be empty during edit!"
        )
        return

    books[book_id]["title"] = title
    books[book_id]["author"] = author
    books[book_id]["year"] = year
    books[book_id]["category"] = category
    books[book_id]["status"] = status
    books[book_id]["is_borrowed"] = status == "Borrowed"

    savedata()
    refresh_list()
    clear_entries()
    messagebox.showinfo("Success", f"Book ID '{book_id}' updated successfully!")


def delete_book():
    book_id = entry_id.get().strip()

    if not book_id:
        messagebox.showwarning("Warning", "Please select a book to delete!")
        return

    if book_id not in books:
        messagebox.showerror("Error", f"Book with ID '{book_id}' not found!")
        return

    confirm = messagebox.askyesno(
        "Confirm Delete", f"Are you sure you want to delete Book ID '{book_id}'?"
    )
    if confirm:
        del books[book_id]
        savedata()
        refresh_list()
        clear_entries()
        messagebox.showinfo(
            "Success", f"Book ID '{book_id}' deleted successfully!"
        )


btn_frame = tk.Frame(form_frame)
btn_frame.grid(row=7, column=0, columnspan=2, pady=15, sticky="w")

btn_add = tk.Button(btn_frame, text="Add", command=add_book, width=8)
btn_add.pack(side="left", padx=2)

btn_edit = tk.Button(btn_frame, text="Edit", command=edit_book, width=8)
btn_edit.pack(side="left", padx=2)

btn_delete = tk.Button(btn_frame, text="Delete", command=delete_book, width=8)
btn_delete.pack(side="left", padx=2)

btn_view = tk.Button(btn_frame, text="View Books", command=view_books, width=10)
btn_view.pack(side="left", padx=2)

infos()
root.mainloop()