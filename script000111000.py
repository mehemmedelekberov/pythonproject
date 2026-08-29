import tkinter as tk
from tkinter import messagebox

window = tk.Tk()
window.title("Personal Information Card")
window.geometry("500x550")
label = tk.Label(window, text="Ad")
label.grid(pady=0, padx=0)
entry = tk.Entry(window)
entry.grid(pady=0, padx=1)
label1 = tk.Label(window, text="Soyad")
label1.grid(pady=0, padx=2)
entry1 = tk.Entry(window)
entry1.grid(pady=0, padx=3)
label2 = tk.Label(window, text="Yaş")
label2.grid(pady=0, padx=4)
entry2 = tk.Entry(window)
entry2.grid(pady=0, padx=5)
label3 = tk.Label(window, text="Email")
label3.grid(pady=0, padx=6)
entry3 = tk.Entry(window)
entry3.grid(pady=0, padx=7)
label4 = tk.Label(window, text="Telefon")
label4.grid(pady=0, padx=8)
entry4 = tk.Entry(window)
entry4.grid(pady=0, padx=9)
label5 = tk.Label(window, text="Şəhər")
label5.grid(pady=0, padx=10)
entry5 = tk.Entry(window)
entry5.grid(pady=0, padx=11)


agree = tk.BooleanVar()

chckbtn = tk.Checkbutton(window, text="Tələbə", variable=agree)
chckbtn.grid(pady=0, padx=12)

txtwdgt = tk.Text(window, height=5, width=25)
txtwdgt.grid(pady=0, padx=13, columnspan=2)

def showinfo():
    if entry.get() == "" or entry1.get() == "" or entry2.get() == "" or entry3.get() == "" or entry4.get() == "" or entry5.get() == "":
        messagebox.showerror("Error", "Bütün hissələri doldurun")
        return
    txtwdgt.insert("1.0",
                   "====================\n"
                         "Personal Card\n"
                   
                    f"Ad: {entry.get()}\n"
                          f"Soyad: {entry1.get()}\n"
                          f"Yaş: {entry2.get()}\n"
                          f"Email: {entry3.get()}\n"
                          f"Telefon: {entry4.get()}\n"
                          f"Şəhər: {entry5.get()}\n"
                          f"Tələbədir: {agree.get()}\n"
                        "====================")
    messagebox.showinfo("Card", "Yaradıldı")

btn2 = tk.Button(window, text="Create Card", command=showinfo)
btn2.grid(row=20, column=1, padx=10)





def clearcards():
    txtwdgt.delete("1.0", tk.END)
    entry.delete(0, tk.END)
    entry1.delete(0, tk.END)
    entry2.delete(0, tk.END)
    entry3.delete(0, tk.END)
    entry4.delete(0, tk.END)
    entry5.delete(0, tk.END)
    agree.set(0)

btn = tk.Button(window, text="Clear", command=clearcards)
btn.grid(row=20, column=0, padx=10)


window.mainloop()