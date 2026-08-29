import tkinter as tk


root = tk.Tk()
label = tk.Label(root, text="ListBox")
lstbox = listbox = tk.Listbox(root, height=10, width=27)
label.pack()
lstbox.pack()
label1 = tk.Label(root, text="Text Widget")
label1.pack()
textwdgt = tk.Text(root, height=10, width=20)
textwdgt.pack()
done = tk.BooleanVar()
checkbtn = tk.Checkbutton(root, text="Tamamlandı", variable=done)
checkbtn.pack()
def create_card():
    if textwdgt.get("1.0", tk.END) == "":
        return
    if done.get() == 1:
        lstbox.insert(tk.END, textwdgt.get("1.0", tk.END), "✔")
        textwdgt.delete("1.0", tk.END)
    else:
        lstbox.insert(tk.END, textwdgt.get("1.0", tk.END), "✖")
        textwdgt.delete("1.0", tk.END)


label33 = tk.Label(root, text="Seçilmiş element: -")
label33.pack()


def ee(event):
    for i in range(lstbox.size()):
        if lst

        value = lstbox.get(i)
        label33.config({value: "-"})
        label33.config(text=f"Seçilmiş element: {value}")

lstbox.bind("<<ListboxSelect>>", ee)



btn = tk.Button(root, text="Create Card", command=create_card)
btn.pack()






root.mainloop()