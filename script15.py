import tkinter as tk
from tkinter import messagebox

# ------------------ Əsas pəncərə ------------------
root = tk.Tk()
root.title("Personal Information Card")
root.geometry("500x550")
root.resizable(False, False)

# ------------------ Dəyişənlər ------------------
tələbə_var = tk.BooleanVar()

# ------------------ Label və Entry sahələri ------------------
sahələr = ["Ad", "Soyad", "Yaş", "Email", "Telefon", "Şəhər"]
entries = {}

frame_form = tk.Frame(root)
frame_form.pack(pady=10)

for i, ad in enumerate(sahələr):
    label = tk.Label(frame_form, text=ad + ":", font=("Arial", 11), anchor="w", width=10)
    label.grid(row=i, column=0, padx=5, pady=6, sticky="w")

    entry = tk.Entry(frame_form, font=("Arial", 11), width=30)
    entry.grid(row=i, column=1, padx=5, pady=6)

    entries[ad] = entry

# ------------------ Checkbutton ------------------
check_tələbə = tk.Checkbutton(root, text="Tələbəyəm", variable=tələbə_var, font=("Arial", 11))
check_tələbə.pack(pady=5)

# ------------------ Funksiyalar ------------------
def create_card():
    # Bütün sahələrin dəyərlərini oxu
    dəyərlər = {ad: entries[ad].get().strip() for ad in sahələr}

    # Boş sahə yoxlanışı
    boş_sahələr = [ad for ad, dəyər in dəyərlər.items() if dəyər == ""]
    if boş_sahələr:
        messagebox.showerror("Xəta", f"Bu sahələr boşdur:\n{', '.join(boş_sahələr)}")
        return

    # Kartın mətnini formalaşdır
    tələbə_statusu = "Bəli" if tələbə_var.get() else "Xeyr"

    kart_mətni = (
        "==============================\n"
        "      ŞƏXSİ MƏLUMAT KARTI\n"
        "==============================\n"
        f"Ad:        {dəyərlər['Ad']}\n"
        f"Soyad:     {dəyərlər['Soyad']}\n"
        f"Yaş:       {dəyərlər['Yaş']}\n"
        f"Email:     {dəyərlər['Email']}\n"
        f"Telefon:   {dəyərlər['Telefon']}\n"
        f"Şəhər:     {dəyərlər['Şəhər']}\n"
        f"Tələbədir: {tələbə_statusu}\n"
        "==============================\n"
    )

    text_kart.delete("1.0", tk.END)
    text_kart.insert(tk.END, kart_mətni)

    messagebox.showinfo("Uğurlu", "Kart uğurla yaradıldı!")


def clear_all():
    for entry in entries.values():
        entry.delete(0, tk.END)
    tələbə_var.set(False)
    text_kart.delete("1.0", tk.END)


# ------------------ Düymələr ------------------
frame_buttons = tk.Frame(root)
frame_buttons.pack(pady=10)

btn_create = tk.Button(frame_buttons, text="Create Card", command=create_card,
                        font=("Arial", 11, "bold"), bg="#4CAF50", fg="white", width=15)
btn_create.grid(row=0, column=0, padx=10)

btn_clear = tk.Button(frame_buttons, text="Clear", command=clear_all,
                       font=("Arial", 11, "bold"), bg="#f44336", fg="white", width=15)
btn_clear.grid(row=0, column=1, padx=10)

# ------------------ Text Widget ------------------
tk.Label(root, text="Yaradılmış Kart:", font=("Arial", 11, "bold")).pack(pady=(10, 0))

text_kart = tk.Text(root, height=12, width=55, font=("Courier New", 10))
text_kart.pack(pady=10)

# ------------------ Əsas dövr ------------------
root.mainloop()