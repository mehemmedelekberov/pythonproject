import tkinter as tk
from tkinter import messagebox


def update_title():
    root.title(f"Tasks ({task_box.size()})")


def add_task():
    txt = input_text.get("1.0", tk.END).strip()

    if not txt:
        messagebox.showwarning("Error", "Enter a task first")
        return

    mark = "✔" if is_done.get() else "✖"
    item = f"{mark} {txt}"

    if item in task_box.get(0, tk.END):
        messagebox.showerror("Error", "Task already exists")
        return

    task_box.insert(tk.END, item)
    input_text.delete("1.0", tk.END)
    is_done.set(False)
    update_title()


def remove_task():
    try:
        index = task_box.curselection()[0]
        task_box.delete(index)
        info_label.config(text="Selected: None")
        update_title()
    except IndexError:
        messagebox.showwarning("Error", "No task selected")


def on_select(e):
    try:
        index = task_box.curselection()[0]
        info_label.config(text=f"Selected: {task_box.get(index)}")
    except IndexError:
        pass


def on_double_click(e):
    if task_box.curselection():
        remove_task()


def on_click(e):
    pos_label.config(text=f"X: {e.x}, Y: {e.y}")


def on_keypress(e):
    print(e.keysym)


root = tk.Tk()
root.geometry("400x500")

is_done = tk.BooleanVar()

tk.Label(root, text="New Task:").pack()
input_text = tk.Text(root, height=3)
input_text.pack(padx=10, pady=5)

tk.Checkbutton(root, text="Completed", variable=is_done).pack(anchor="w", padx=10, pady=5)
tk.Button(root, text="Add Task", command=add_task).pack()

tk.Label(root, text="Task List:").pack(padx=10, pady=(5, 0))
task_box = tk.Listbox(root, selectbackground="gray")
task_box.pack(padx=10, pady=5)

info_label = tk.Label(root, text="Selected: None")
info_label.pack(pady=2)

frame = tk.Frame(root)
frame.pack(padx=10, pady=5)

tk.Button(frame, text="Delete", command=remove_task).pack()
tk.Button(frame, text="Exit", command=root.destroy).pack()

pos_label = tk.Label(root, text="X: 0, Y: 0")
pos_label.pack(side="bottom", pady=2)

task_box.bind("<<ListboxSelect>>", on_select)
task_box.bind("<Double-Button-1>", on_double_click)
root.bind("<Button-1>", on_click)
root.bind("<Key>", on_keypress)

update_title()
root.mainloop()