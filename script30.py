import json
import tkinter as tk
from tkinter import ttk, messagebox

class Book:
    def __init__(self, bookid, title, author, year, category, availbilitystatus=True):

        self.bookid = bookid
        self.title = title
        self.author = author
        self.year = year
        self.category = category
        self.availbilitystatus = bool(availbilitystatus)

    def to_dict(self):
        return {
            "bookid":self.bookid,
            "title":self.title,
            "author":self.author,
            "year":self.year,
            "category":self.category,
            "availbilitystatus":self.availbilitystatus
        }

    class Member:
        def __init__(self, member_id, name, phone, email, borrowed_books=None):
            self.member_id = member_id
            self.name = name
            self.phone = phone
            self.email = email
            self.borrowed_books = borrowed_books if borrowed_books is not None else []

        def to_dict_member(self):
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
   self.load_data()

 def load_data(self):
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

