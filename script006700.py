import tkinter as tk
from tkinter import messagebox
from tkinter.messagebox import showwarning
window = tk.Tk()
window.title("Student Registration System")
window.geometry("1920x1080")
window.config(bg = "yellow")

enter = tk.Entry(window)
enter1 = tk.Entry(window)
enter2 = tk.Entry(window)
enter3 = tk.Entry(window)
label = tk.Label(window, text = "Name",bg = "yellow")
label1 = tk.Label(window, text = "Surname",bg = "yellow")
label2 = tk.Label(window, text = "Age",bg = "yellow")
label3 = tk.Label(window, text = "Department",bg = "yellow")
label4 = tk.Label(window, text = "Result:",bg = "yellow")
label.pack()
enter.pack()
label1.pack()
enter1.pack()
label2.pack()
enter2.pack()
label3.pack()
enter3.pack()
label4.pack()

def register():
    if enter.get() == "":
        messagebox.showwarning("Warning", "Please enter a name")
        return
    if enter1.get() == "":
        messagebox.showwarning("Warning", "Please enter a surname")
        return
    if enter2.get() == "":
        messagebox.showwarning("Warning", "Please enter an age")
        return
    if enter3.get() == "":
        messagebox.showwarning("Warning", "Please enter a department")
        return
    try:
        age = int(enter2.get())
    except ValueError:
        messagebox.showwarning("Warning", "Please enter a number")
        return
    try:
        if age < 15:
            messagebox.showwarning("Warning", "Age must be atleast 15")
            return
    except:
        pass
    if enter3.get() == "Computer Science":
        label4.config(text = "Result: Student Registered Successfully!")
        messagebox.showinfo("Success", "Welcome to the Computer Science!")
    else:
        label4.config(text = "Result: Student Registered Successfully!")
        messagebox.showinfo("Success", "Registration Completed Successfully.")



btn = tk.Button(window, text = "Register", fg = "blue", bg = "yellow", command = register)
btn.pack()
def delete():
    enter.delete(0, tk.END)
    enter1.delete(0, tk.END)
    enter2.delete(0, tk.END)
    enter3.delete(0, tk.END)
btn1 = tk.Button(window, text = "Clear", fg = "blue", bg = "yellow", command = delete)
btn1.pack()
btn1.pack()

window.mainloop()
