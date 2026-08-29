#!/usr/bin/env python3
"""
PyOS Desktop - A simulated operating system with a polished Tkinter GUI.

A self-contained "desktop environment": a boot splash, a login screen, a
desktop with a Start menu, a taskbar with live window buttons, resizable
app windows with real minimize/maximize/close chrome, and a handful of
built-in apps (Terminal, File Explorer, Text Editor, Calculator, Task
Manager) — all backed by a persistent virtual filesystem stored in a JSON
"disk image" on your real disk.

Run it with:
    python3 pyos_gui.py

Requires: tkinter (bundled with most Python installs; on Debian/Ubuntu
install with `sudo apt-get install python3-tk` if missing).
"""

import os
import json
import time
import random
import hashlib
import datetime
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

DISK_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pyos_gui_disk.json")
VERSION = "2.0"


# --------------------------------------------------------------------------- #
# Design system
# --------------------------------------------------------------------------- #

class Theme:
    desktop_top = "#101826"
    desktop_bottom = "#1b2436"
    taskbar = "#141a26"
    taskbar_border = "#232c3d"
    accent = "#2f6fed"
    accent_hover = "#255dcb"
    accent_soft = "#e8effd"
    danger = "#e5484d"
    danger_hover = "#c93f43"

    win_bg = "#ffffff"
    win_border = "#dbe1ea"
    header_active = "#1c2333"
    header_inactive = "#3a4254"
    header_text = "#f3f5f9"

    text_primary = "#171b21"
    text_secondary = "#5b6472"
    row_hover = "#f2f5fa"
    row_alt = "#f7f9fc"
    divider = "#e3e7ee"

    icon_tile = "#1c2333"
    icon_tile_hover = "#2a3350"

    FONT = ("Segoe UI", 10)
    FONT_SM = ("Segoe UI", 9)
    FONT_MD = ("Segoe UI", 11)
    FONT_LG = ("Segoe UI", 15, "bold")
    FONT_TITLE = ("Segoe UI", 22, "bold")
    MONO = ("Cascadia Mono", 10)
    MONO_SM = ("Cascadia Mono", 9)


def rounded_rect(canvas, x1, y1, x2, y2, r, **kw):
    points = [
        x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
        x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2,
        x1, y2, x1, y2 - r, x1, y1 + r, x1, y1,
    ]
    return canvas.create_polygon(points, smooth=True, **kw)


def setup_ttk_style():
    style = ttk.Style()
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass
    style.configure("Treeview", background=Theme.win_bg, fieldbackground=Theme.win_bg,
                     foreground=Theme.text_primary, rowheight=26, borderwidth=0,
                     font=Theme.FONT)
    style.configure("Treeview.Heading", background="#eef1f6", foreground=Theme.text_secondary,
                     font=Theme.FONT_SM, relief="flat", borderwidth=0)
    style.map("Treeview", background=[("selected", Theme.accent_soft)],
              foreground=[("selected", Theme.text_primary)])
    style.map("Treeview.Heading", background=[("active", "#e4e8ee")])
    style.configure("Vertical.TScrollbar", background="#d7dce4", troughcolor=Theme.win_bg,
                     borderwidth=0, arrowsize=12)
    style.configure("Pro.TButton", background=Theme.accent, foreground="white",
                     font=Theme.FONT, borderwidth=0, focusthickness=0, padding=(14, 7))
    style.map("Pro.TButton", background=[("active", Theme.accent_hover)])
    style.configure("Ghost.TButton", background=Theme.win_bg, foreground=Theme.text_primary,
                     font=Theme.FONT, borderwidth=1, relief="solid", padding=(10, 6))
    style.map("Ghost.TButton", background=[("active", Theme.row_hover)])


# --------------------------------------------------------------------------- #
# Virtual filesystem
# --------------------------------------------------------------------------- #

class VFS:
    def __init__(self, root=None):
        self.root = root or self._new_dir("root")

    @staticmethod
    def _new_dir(owner, mode="rwxr-xr-x"):
        return {"type": "dir", "owner": owner, "mode": mode, "children": {}}

    @staticmethod
    def _new_file(owner, content="", mode="rw-r--r--"):
        return {"type": "file", "owner": owner, "mode": mode, "content": content}

    def _split(self, path):
        parts = [p for p in path.strip("/").split("/") if p not in ("", ".")]
        out = []
        for p in parts:
            if p == "..":
                if out:
                    out.pop()
            else:
                out.append(p)
        return out

    def resolve(self, cwd, path):
        if path.startswith("/"):
            parts = self._split(path)
        else:
            parts = self._split(cwd) + self._split(path)
        return "/" + "/".join(parts)

    def get_node(self, abspath):
        node = self.root
        for p in self._split(abspath):
            if node["type"] != "dir" or p not in node["children"]:
                return None
            node = node["children"][p]
        return node

    def get_parent(self, abspath):
        parts = self._split(abspath)
        if not parts:
            return None, None
        parent = self.get_node("/" + "/".join(parts[:-1]))
        return parent, parts[-1]

    def list_dir(self, abspath):
        node = self.get_node(abspath)
        if not node or node["type"] != "dir":
            return []
        return sorted(node["children"].items(), key=lambda kv: (kv[1]["type"] != "dir", kv[0].lower()))

    def mkdir(self, abspath, owner):
        parent, name = self.get_parent(abspath)
        if parent is None or parent["type"] != "dir" or name in parent["children"]:
            return False
        parent["children"][name] = self._new_dir(owner)
        return True

    def touch(self, abspath, owner, content=""):
        parent, name = self.get_parent(abspath)
        if parent is None or parent["type"] != "dir":
            return False
        if name in parent["children"] and parent["children"][name]["type"] == "file":
            parent["children"][name]["content"] = content
        else:
            parent["children"][name] = self._new_file(owner, content)
        return True

    def remove(self, abspath):
        parent, name = self.get_parent(abspath)
        if parent is None or name not in parent["children"]:
            return False
        del parent["children"][name]
        return True

    def to_dict(self):
        return self.root

    @classmethod
    def from_dict(cls, d):
        return cls(root=d)


# --------------------------------------------------------------------------- #
# Kernel: users, auth, persistence, process table
# --------------------------------------------------------------------------- #

class Kernel:
    def __init__(self):
        self.state = self._load()
        self.vfs = VFS.from_dict(self.state["fs"])
        self.users = self.state["users"]
        self.boot_time = time.time()
        self.current_user = None
        self.processes = []
        self.next_pid = 100

    def _load(self):
        if os.path.exists(DISK_FILE):
            with open(DISK_FILE) as f:
                return json.load(f)
        return self._fresh_disk()

    def _fresh_disk(self):
        vfs = VFS()
        for d in ["/home", "/etc", "/tmp", "/var"]:
            vfs.mkdir(d, "root")
        vfs.touch("/etc/motd", "root", "Welcome to PyOS Desktop!")
        return {"fs": vfs.to_dict(), "users": {}}

    def save(self):
        self.state["fs"] = self.vfs.to_dict()
        self.state["users"] = self.users
        with open(DISK_FILE, "w") as f:
            json.dump(self.state, f, indent=2)

    @staticmethod
    def _hash(password, salt):
        return hashlib.sha256((salt + password).encode()).hexdigest()

    def create_user(self, username, password, admin=False):
        salt = os.urandom(8).hex()
        self.users[username] = {
            "salt": salt, "hash": self._hash(password, salt), "admin": admin,
            "home": f"/home/{username}", "created": datetime.datetime.now().isoformat(),
        }
        self.vfs.mkdir(f"/home/{username}", username)
        self.save()

    def check_password(self, username, password):
        u = self.users.get(username)
        return bool(u) and self._hash(password, u["salt"]) == u["hash"]

    def spawn(self, name):
        proc = {"pid": self.next_pid, "name": name,
                "cpu": round(random.uniform(0.1, 15), 1),
                "mem": round(random.uniform(4, 256), 1)}
        self.next_pid += 1
        self.processes.append(proc)
        return proc

    def kill(self, pid):
        before = len(self.processes)
        self.processes = [p for p in self.processes if p["pid"] != pid]
        return len(self.processes) < before


# --------------------------------------------------------------------------- #
# Window chrome: a real title bar with minimize / maximize / close + resize
# --------------------------------------------------------------------------- #

class AppWindow(tk.Toplevel):
    ICONS = {
        "Terminal": "⌘", "File Explorer": "▤", "Text Editor": "✎",
        "Calculator": "±", "Task Manager": "◫",
    }

    def __init__(self, desktop, title, width=600, height=420, min_w=320, min_h=220):
        super().__init__(desktop)
        self.desktop = desktop
        self.title_text = title
        self.min_w, self.min_h = min_w, min_h
        self.overrideredirect(True)
        self.configure(bg=Theme.win_border)
        x = 90 + random.randint(0, 160)
        y = 60 + random.randint(0, 120)
        self._normal_geom = (width, height, x, y)
        self.geometry(f"{width}x{height}+{x}+{y}")
        self._maximized = False
        self._active = True

        outer = tk.Frame(self, bg=Theme.win_border)
        outer.pack(fill="both", expand=True, padx=1, pady=1)

        self.titlebar = tk.Frame(outer, bg=Theme.header_active, height=34)
        self.titlebar.pack(side="top", fill="x")
        self.titlebar.pack_propagate(False)

        icon_lbl = tk.Label(self.titlebar, text=self.ICONS.get(title, "▢"), bg=Theme.header_active,
                             fg=Theme.accent, font=("Segoe UI", 12, "bold"), padx=10)
        icon_lbl.pack(side="left")
        self.title_lbl = tk.Label(self.titlebar, text=title, bg=Theme.header_active,
                                   fg=Theme.header_text, font=Theme.FONT)
        self.title_lbl.pack(side="left")

        btn_close = self._chrome_btn(self.titlebar, "✕", Theme.danger_hover, self._on_close)
        btn_close.pack(side="right")
        btn_max = self._chrome_btn(self.titlebar, "▢", "#2a3350", self.toggle_maximize)
        btn_max.pack(side="right")
        btn_min = self._chrome_btn(self.titlebar, "—", "#2a3350", self.minimize)
        btn_min.pack(side="right")

        for w in (self.titlebar, icon_lbl, self.title_lbl):
            w.bind("<Button-1>", self._start_move)
            w.bind("<B1-Motion>", self._on_move)
            w.bind("<Double-Button-1>", lambda e: self.toggle_maximize())

        self.body = tk.Frame(outer, bg=Theme.win_bg)
        self.body.pack(fill="both", expand=True)

        grip = tk.Label(outer, text="◢", bg=Theme.win_bg, fg=Theme.text_secondary,
                         font=("Segoe UI", 8), cursor="bottom_right_corner")
        grip.place(relx=1.0, rely=1.0, anchor="se")
        grip.bind("<Button-1>", self._start_resize)
        grip.bind("<B1-Motion>", self._on_resize)

        self.bind("<Button-1>", lambda e: self.focus_window())
        self.bind("<FocusIn>", lambda e: self.focus_window())
        desktop.register_window(self, title)
        self.focus_window()

    def _chrome_btn(self, parent, symbol, hover_bg, command):
        lbl = tk.Label(parent, text=symbol, bg=Theme.header_active, fg=Theme.header_text,
                        font=("Segoe UI", 10), width=4, cursor="hand2")
        lbl.bind("<Button-1>", lambda e: command())
        lbl.bind("<Enter>", lambda e: lbl.config(bg=hover_bg))
        lbl.bind("<Leave>", lambda e: lbl.config(bg=Theme.header_active if self._active else Theme.header_inactive))
        return lbl

    # ---- move / resize ----
    def _start_move(self, event):
        self._dx, self._dy = event.x, event.y

    def _on_move(self, event):
        if self._maximized:
            return
        x = self.winfo_x() + event.x - self._dx
        y = self.winfo_y() + event.y - self._dy
        self.geometry(f"+{x}+{y}")

    def _start_resize(self, event):
        self._rw, self._rh = self.winfo_width(), self.winfo_height()
        self._rx, self._ry = event.x_root, event.y_root

    def _on_resize(self, event):
        dw = event.x_root - self._rx
        dh = event.y_root - self._ry
        w = max(self.min_w, self._rw + dw)
        h = max(self.min_h, self._rh + dh)
        self.geometry(f"{w}x{h}")

    # ---- window state ----
    def focus_window(self):
        self.lift()
        self.desktop.set_active_window(self)

    def set_visual_active(self, active):
        self._active = active
        color = Theme.header_active if active else Theme.header_inactive
        self.titlebar.config(bg=color)
        self.title_lbl.config(bg=color)
        for child in self.titlebar.winfo_children():
            if isinstance(child, tk.Label):
                child.config(bg=color)

    def toggle_maximize(self):
        if self._maximized:
            w, h, x, y = self._normal_geom
            self.geometry(f"{w}x{h}+{x}+{y}")
            self._maximized = False
        else:
            self._normal_geom = (self.winfo_width(), self.winfo_height(),
                                  self.winfo_x(), self.winfo_y())
            area = self.desktop.usable_area()
            self.geometry(f"{area[0]}x{area[1]}+0+0")
            self._maximized = True

    def minimize(self):
        self.withdraw()
        if hasattr(self, "_taskbtn"):
            self._taskbtn.config(relief="raised")

    def restore(self):
        self.deiconify()
        self.focus_window()

    def _on_close(self):
        self.destroy()

    def destroy(self):
        self.desktop.unregister_window(self)
        super().destroy()


# --------------------------------------------------------------------------- #
# Apps
# --------------------------------------------------------------------------- #

class TerminalApp(AppWindow):
    def __init__(self, desktop):
        super().__init__(desktop, "Terminal", 660, 440, min_w=420, min_h=260)
        self.kernel = desktop.kernel
        self.cwd = self.kernel.users[self.kernel.current_user]["home"]
        self.history = []
        self.body.configure(bg="#1e1f26")

        self.output = tk.Text(self.body, bg="#1e1f26", fg="#d7dae0", font=Theme.MONO,
                               insertbackground="#d7dae0", wrap="word", bd=0,
                               highlightthickness=0, padx=12, pady=10)
        self.output.tag_configure("prompt", foreground="#5fd3a3")
        self.output.tag_configure("err", foreground="#e5787c")
        self.output.pack(fill="both", expand=True, padx=1, pady=(1, 0))
        self.output.configure(state="disabled")

        entry_frame = tk.Frame(self.body, bg="#252732", height=36)
        entry_frame.pack(fill="x")
        entry_frame.pack_propagate(False)
        self.prompt_lbl = tk.Label(entry_frame, font=Theme.MONO_SM, bg="#252732", fg="#5fd3a3")
        self.prompt_lbl.pack(side="left", padx=(10, 4))
        self.entry = tk.Entry(entry_frame, font=Theme.MONO, bg="#252732", fg="#f1f2f4",
                               insertbackground="#f1f2f4", relief="flat", bd=0)
        self.entry.pack(side="left", fill="both", expand=True, pady=6, padx=(0, 10))
        self.entry.bind("<Return>", self._on_enter)
        self.entry.focus_set()

        self._print(f"PyOS Terminal v{VERSION} — type 'help' to see available commands.")
        self._update_prompt()

    def _update_prompt(self):
        self.prompt_lbl.config(text=f"{self.kernel.current_user}:{self.cwd}$")

    def _print(self, text, tag=None):
        self.output.configure(state="normal")
        self.output.insert("end", text + "\n", tag or ())
        self.output.see("end")
        self.output.configure(state="disabled")

    def _abs(self, path):
        return self.kernel.vfs.resolve(self.cwd, path)

    def _on_enter(self, event):
        line = self.entry.get().strip()
        self.entry.delete(0, "end")
        if not line:
            return
        self._print(f"{self.kernel.current_user}:{self.cwd}$ {line}", "prompt")
        self.history.append(line)
        self._run(line)
        self._update_prompt()

    def _run(self, line):
        parts = line.split()
        cmd, args = parts[0], parts[1:]
        vfs = self.kernel.vfs
        if cmd == "help":
            self._print("ls, cd, pwd, mkdir, touch, write <f> <text>, cat, rm, "
                         "ps, spawn <name>, kill <pid>, sysinfo, calc <expr>, clear")
        elif cmd == "pwd":
            self._print(self.cwd)
        elif cmd == "ls":
            target = self._abs(args[0]) if args else self.cwd
            items = vfs.list_dir(target)
            if not items:
                self._print("(empty)")
            for name, node in items:
                self._print(("[DIR]  " if node["type"] == "dir" else "       ") + name)
        elif cmd == "cd":
            target = self._abs(args[0]) if args else self.kernel.users[self.kernel.current_user]["home"]
            node = vfs.get_node(target)
            if node and node["type"] == "dir":
                self.cwd = target
            else:
                self._print(f"cd: no such directory: {args[0] if args else target}", "err")
        elif cmd == "mkdir" and args:
            vfs.mkdir(self._abs(args[0]), self.kernel.current_user)
            self.kernel.save()
            self.desktop.refresh_file_explorers()
        elif cmd == "touch" and args:
            vfs.touch(self._abs(args[0]), self.kernel.current_user)
            self.kernel.save()
            self.desktop.refresh_file_explorers()
        elif cmd == "write" and len(args) >= 1:
            vfs.touch(self._abs(args[0]), self.kernel.current_user, " ".join(args[1:]))
            self.kernel.save()
            self.desktop.refresh_file_explorers()
        elif cmd == "cat" and args:
            node = vfs.get_node(self._abs(args[0]))
            if node and node["type"] == "file":
                self._print(node["content"])
            else:
                self._print("cat: not found", "err")
        elif cmd == "rm" and args:
            vfs.remove(self._abs(args[0]))
            self.kernel.save()
            self.desktop.refresh_file_explorers()
        elif cmd == "ps":
            if not self.kernel.processes:
                self._print("(no processes)")
            for p in self.kernel.processes:
                self._print(f"{p['pid']:<6}{p['name']:<14}cpu={p['cpu']}%  mem={p['mem']}MB")
        elif cmd == "spawn":
            p = self.kernel.spawn(args[0] if args else "task")
            self._print(f"Spawned pid {p['pid']}")
            self.desktop.refresh_task_managers()
        elif cmd == "kill" and args:
            ok = self.kernel.kill(int(args[0]))
            self._print("killed" if ok else "no such pid", None if ok else "err")
            self.desktop.refresh_task_managers()
        elif cmd == "sysinfo":
            self._print(f"Uptime: {int(time.time() - self.kernel.boot_time)}s | "
                        f"CPU {round(random.uniform(2, 45), 1)}% | "
                        f"Processes {len(self.kernel.processes)}")
        elif cmd == "calc" and args:
            expr = " ".join(args)
            if set(expr) <= set("0123456789+-*/(). "):
                try:
                    self._print(str(eval(expr, {"__builtins__": {}}, {})))
                except Exception as e:
                    self._print(f"calc error: {e}", "err")
            else:
                self._print("calc: invalid characters", "err")
        elif cmd == "clear":
            self.output.configure(state="normal")
            self.output.delete("1.0", "end")
            self.output.configure(state="disabled")
        else:
            self._print(f"command not found: {cmd}", "err")


class FileExplorerApp(AppWindow):
    def __init__(self, desktop):
        super().__init__(desktop, "File Explorer", 560, 440, min_w=380, min_h=260)
        self.kernel = desktop.kernel
        self.path = self.kernel.users[self.kernel.current_user]["home"]
        desktop.file_explorers.append(self)

        bar = tk.Frame(self.body, bg=Theme.win_bg)
        bar.pack(fill="x", padx=10, pady=10)
        ttk.Button(bar, text="↑ Up", style="Ghost.TButton", command=self.go_up).pack(side="left")
        ttk.Button(bar, text="＋ Folder", style="Ghost.TButton", command=self.new_folder).pack(side="left", padx=(6, 0))
        ttk.Button(bar, text="＋ File", style="Ghost.TButton", command=self.new_file).pack(side="left", padx=6)
        ttk.Button(bar, text="Delete", style="Ghost.TButton", command=self.delete_selected).pack(side="left")

        path_bar = tk.Frame(self.body, bg="#eef1f6", height=30)
        path_bar.pack(fill="x")
        path_bar.pack_propagate(False)
        self.path_lbl = tk.Label(path_bar, text=self.path, bg="#eef1f6", fg=Theme.text_secondary,
                                  font=Theme.FONT_SM, anchor="w", padx=12)
        self.path_lbl.pack(fill="both", expand=True)

        list_frame = tk.Frame(self.body, bg=Theme.win_bg)
        list_frame.pack(fill="both", expand=True, padx=10, pady=10)
        self.tree = ttk.Treeview(list_frame, columns=("type",), show="tree", height=10)
        self.tree.column("#0", width=400)
        self.tree.pack(side="left", fill="both", expand=True)
        vsb = ttk.Scrollbar(list_frame, orient="vertical", command=self.tree.yview)
        vsb.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.bind("<Double-Button-1>", self.on_open)

        self.status_lbl = tk.Label(self.body, bg="#eef1f6", fg=Theme.text_secondary,
                                    font=Theme.FONT_SM, anchor="w", padx=12, height=1)
        self.status_lbl.pack(fill="x")

        self.refresh()

    def refresh(self):
        self.path_lbl.config(text=self.path)
        self.tree.delete(*self.tree.get_children())
        items = self.kernel.vfs.list_dir(self.path)
        for name, node in items:
            icon = "📁 " if node["type"] == "dir" else "📄 "
            self.tree.insert("", "end", iid=name, text=icon + name, values=(node["type"],))
        self.status_lbl.config(text=f"{len(items)} item{'s' if len(items) != 1 else ''}")

    def _selected_name(self):
        sel = self.tree.selection()
        return sel[0] if sel else None

    def go_up(self):
        if self.path != "/":
            self.path = self.kernel.vfs.resolve(self.path, "..")
            self.refresh()

    def on_open(self, event):
        name = self._selected_name()
        if not name:
            return
        full = self.kernel.vfs.resolve(self.path, name)
        node = self.kernel.vfs.get_node(full)
        if node["type"] == "dir":
            self.path = full
            self.refresh()
        else:
            TextEditorApp(self.desktop, filepath=full)

    def new_folder(self):
        name = simpledialog.askstring("New Folder", "Folder name:", parent=self)
        if name:
            self.kernel.vfs.mkdir(self.kernel.vfs.resolve(self.path, name), self.kernel.current_user)
            self.kernel.save()
            self.desktop.refresh_file_explorers()

    def new_file(self):
        name = simpledialog.askstring("New File", "File name:", parent=self)
        if name:
            self.kernel.vfs.touch(self.kernel.vfs.resolve(self.path, name), self.kernel.current_user)
            self.kernel.save()
            self.desktop.refresh_file_explorers()

    def delete_selected(self):
        name = self._selected_name()
        if name and messagebox.askyesno("Delete", f"Delete '{name}'?", parent=self):
            self.kernel.vfs.remove(self.kernel.vfs.resolve(self.path, name))
            self.kernel.save()
            self.desktop.refresh_file_explorers()

    def destroy(self):
        if self in self.desktop.file_explorers:
            self.desktop.file_explorers.remove(self)
        super().destroy()


class TextEditorApp(AppWindow):
    def __init__(self, desktop, filepath=None):
        super().__init__(desktop, "Text Editor", 560, 440, min_w=360, min_h=260)
        self.kernel = desktop.kernel
        self.filepath = filepath

        bar = tk.Frame(self.body, bg=Theme.win_bg)
        bar.pack(fill="x", padx=10, pady=10)
        ttk.Button(bar, text="Save", style="Pro.TButton", command=self.save).pack(side="left")
        ttk.Button(bar, text="Open path…", style="Ghost.TButton", command=self.open_dialog).pack(side="left", padx=8)
        self.path_lbl = tk.Label(bar, text=filepath or "(untitled)", bg=Theme.win_bg,
                                  fg=Theme.text_secondary, font=Theme.FONT_SM)
        self.path_lbl.pack(side="left", padx=6)

        self.text = tk.Text(self.body, font=Theme.MONO, wrap="word", undo=True, bd=0,
                             highlightthickness=1, highlightbackground=Theme.divider,
                             padx=12, pady=10)
        self.text.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        if filepath:
            self.load(filepath)

    def load(self, filepath):
        node = self.kernel.vfs.get_node(filepath)
        if node and node["type"] == "file":
            self.text.delete("1.0", "end")
            self.text.insert("1.0", node["content"])
            self.filepath = filepath
            self.path_lbl.config(text=filepath)

    def open_dialog(self):
        path = simpledialog.askstring("Open File", "Absolute path (e.g. /home/user/notes.txt):", parent=self)
        if path:
            node = self.kernel.vfs.get_node(path)
            if node and node["type"] == "file":
                self.load(path)
            else:
                messagebox.showerror("Error", "File not found.", parent=self)

    def save(self):
        if not self.filepath:
            path = simpledialog.askstring("Save As", "Absolute path (e.g. /home/user/notes.txt):", parent=self)
            if not path:
                return
            self.filepath = path
            self.path_lbl.config(text=path)
        self.kernel.vfs.touch(self.filepath, self.kernel.current_user, self.text.get("1.0", "end-1c"))
        self.kernel.save()
        self.desktop.refresh_file_explorers()
        messagebox.showinfo("Saved", f"Saved to {self.filepath}", parent=self)


class CalculatorApp(AppWindow):
    OP_KEYS = {"/", "*", "-", "+", "("}

    def __init__(self, desktop):
        super().__init__(desktop, "Calculator", 280, 380, min_w=260, min_h=360)
        self.expr = tk.StringVar(value="")

        display = tk.Frame(self.body, bg="#1c2333")
        display.pack(fill="x")
        tk.Entry(display, textvariable=self.expr, font=("Cascadia Mono", 20),
                  justify="right", bd=0, bg="#1c2333", fg="white",
                  insertbackground="white", relief="flat").pack(fill="x", padx=14, pady=18)

        grid = tk.Frame(self.body, bg=Theme.win_bg)
        grid.pack(fill="both", expand=True, padx=10, pady=10)
        for i in range(4):
            grid.columnconfigure(i, weight=1)
        for i in range(5):
            grid.rowconfigure(i, weight=1)

        rows = [
            ["C", "(", ")", "/"],
            ["7", "8", "9", "*"],
            ["4", "5", "6", "-"],
            ["1", "2", "3", "+"],
            ["0", ".", "=", ""],
        ]
        for r, row in enumerate(rows):
            for c, label in enumerate(row):
                if label == "":
                    continue
                bg, fg = "#f4f6f9", Theme.text_primary
                if label in self.OP_KEYS:
                    bg, fg = "#eef1f6", Theme.accent
                if label == "=":
                    bg, fg = Theme.accent, "white"
                if label == "C":
                    bg, fg = "#fdecec", Theme.danger
                btn = tk.Label(grid, text=label, bg=bg, fg=fg, font=("Segoe UI", 14),
                                cursor="hand2")
                btn.grid(row=r, column=c, sticky="nsew", padx=3, pady=3)
                btn.bind("<Button-1>", lambda e, ch=label: self.press(ch))

    def press(self, ch):
        if ch == "C":
            self.expr.set("")
        elif ch == "=":
            try:
                result = eval(self.expr.get(), {"__builtins__": {}}, {})
                self.expr.set(str(result))
            except Exception:
                self.expr.set("Error")
        else:
            self.expr.set(self.expr.get() + ch)


class TaskManagerApp(AppWindow):
    def __init__(self, desktop):
        super().__init__(desktop, "Task Manager", 500, 380, min_w=380, min_h=280)
        self.kernel = desktop.kernel
        desktop.task_managers.append(self)

        bar = tk.Frame(self.body, bg=Theme.win_bg)
        bar.pack(fill="x", padx=10, pady=10)
        ttk.Button(bar, text="＋ Spawn process", style="Pro.TButton", command=self.spawn).pack(side="left")
        ttk.Button(bar, text="Kill selected", style="Ghost.TButton", command=self.kill_selected).pack(side="left", padx=8)

        cols = ("PID", "Name", "CPU %", "Memory (MB)")
        self.tree = ttk.Treeview(self.body, columns=cols, show="headings", height=10)
        for c, w in zip(cols, (60, 160, 90, 110)):
            self.tree.heading(c, text=c)
            self.tree.column(c, width=w, anchor="center" if c != "Name" else "w")
        self.tree.pack(fill="both", expand=True, padx=10, pady=(0, 6))

        self.info_lbl = tk.Label(self.body, font=Theme.FONT_SM, bg="#eef1f6",
                                  fg=Theme.text_secondary, justify="left", anchor="w", padx=12)
        self.info_lbl.pack(fill="x")

        self.refresh()

    def refresh(self):
        self.tree.delete(*self.tree.get_children())
        for p in self.kernel.processes:
            self.tree.insert("", "end", iid=p["pid"], values=(p["pid"], p["name"], p["cpu"], p["mem"]))
        uptime = int(time.time() - self.kernel.boot_time)
        self.info_lbl.config(text=f"Uptime {uptime}s   ·   CPU {round(random.uniform(2, 45),1)}%   ·   "
                                    f"Memory {round(random.uniform(500,3000),1)} / 4096 MB   ·   "
                                    f"{len(self.kernel.processes)} process(es)")

    def spawn(self):
        name = simpledialog.askstring("Spawn Process", "Process name:", parent=self) or "task"
        self.kernel.spawn(name)
        self.desktop.refresh_task_managers()

    def kill_selected(self):
        sel = self.tree.selection()
        if sel:
            self.kernel.kill(int(sel[0]))
            self.desktop.refresh_task_managers()

    def destroy(self):
        if self in self.desktop.task_managers:
            self.desktop.task_managers.remove(self)
        super().destroy()


# --------------------------------------------------------------------------- #
# Start menu
# --------------------------------------------------------------------------- #

class StartMenu(tk.Toplevel):
    APPS = [
        ("⌘", "Terminal", TerminalApp),
        ("▤", "File Explorer", FileExplorerApp),
        ("✎", "Text Editor", TextEditorApp),
        ("±", "Calculator", CalculatorApp),
        ("◫", "Task Manager", TaskManagerApp),
    ]

    def __init__(self, desktop, anchor_widget):
        super().__init__(desktop)
        self.desktop = desktop
        self.overrideredirect(True)
        self.configure(bg=Theme.win_border)
        ax = anchor_widget.winfo_rootx()
        ay = anchor_widget.winfo_rooty()
        w, h = 300, 400
        self.geometry(f"{w}x{h}+{ax}+{ay - h - 6}")

        card = tk.Frame(self, bg=Theme.win_bg)
        card.pack(fill="both", expand=True, padx=1, pady=1)

        header = tk.Frame(card, bg=Theme.win_bg)
        header.pack(fill="x", padx=16, pady=(16, 8))
        tk.Label(header, text="Applications", font=Theme.FONT_MD, bg=Theme.win_bg,
                  fg=Theme.text_primary).pack(anchor="w")

        for symbol, name, cls in self.APPS:
            row = tk.Frame(card, bg=Theme.win_bg, cursor="hand2")
            row.pack(fill="x", padx=8, pady=1)
            icon = tk.Label(row, text=symbol, font=("Segoe UI", 13, "bold"), bg=Theme.win_bg,
                             fg=Theme.accent, width=3)
            icon.pack(side="left", padx=(8, 6), pady=8)
            lbl = tk.Label(row, text=name, font=Theme.FONT, bg=Theme.win_bg, fg=Theme.text_primary,
                            anchor="w")
            lbl.pack(side="left", fill="x", expand=True, pady=8)
            for w_ in (row, icon, lbl):
                w_.bind("<Button-1>", lambda e, c=cls: self._launch(c))
                w_.bind("<Enter>", lambda e, r=row, i=icon, l=lbl: self._hover(r, i, l, True))
                w_.bind("<Leave>", lambda e, r=row, i=icon, l=lbl: self._hover(r, i, l, False))

        tk.Frame(card, bg=Theme.divider, height=1).pack(fill="x", pady=8)

        footer = tk.Frame(card, bg=Theme.win_bg)
        footer.pack(fill="x", padx=16, pady=(0, 16))
        avatar = tk.Label(footer, text=desktop.kernel.current_user[0].upper(), bg=Theme.accent,
                           fg="white", font=("Segoe UI", 11, "bold"), width=3, height=1)
        avatar.pack(side="left")
        tk.Label(footer, text=desktop.kernel.current_user, bg=Theme.win_bg, fg=Theme.text_primary,
                  font=Theme.FONT).pack(side="left", padx=8)
        power = tk.Label(footer, text="⏻ Shut down", bg=Theme.win_bg, fg=Theme.danger,
                          font=Theme.FONT_SM, cursor="hand2")
        power.pack(side="right")
        power.bind("<Button-1>", lambda e: self.desktop.shutdown())
        logoff = tk.Label(footer, text="Log off", bg=Theme.win_bg, fg=Theme.text_secondary,
                           font=Theme.FONT_SM, cursor="hand2")
        logoff.pack(side="right", padx=(0, 14))
        logoff.bind("<Button-1>", lambda e: self.desktop.logoff())

        self.bind("<FocusOut>", lambda e: self.destroy())
        self.after(50, lambda: self.focus_force())

    def _hover(self, row, icon, lbl, on):
        bg = Theme.row_hover if on else Theme.win_bg
        row.config(bg=bg)
        icon.config(bg=bg)
        lbl.config(bg=bg)

    def _launch(self, cls):
        cls(self.desktop)
        self.destroy()


# --------------------------------------------------------------------------- #
# Desktop / window manager / taskbar
# --------------------------------------------------------------------------- #

class Desktop(tk.Frame):
    ICONS = [
        ("⌘", "Terminal", TerminalApp),
        ("▤", "Files", FileExplorerApp),
        ("✎", "Editor", TextEditorApp),
        ("±", "Calculator", CalculatorApp),
        ("◫", "Task Mgr", TaskManagerApp),
    ]

    def __init__(self, root, kernel):
        super().__init__(root, bg=Theme.desktop_bottom)
        self.root = root
        self.kernel = kernel
        self.windows = []
        self.file_explorers = []
        self.task_managers = []
        self.active_window = None
        self.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(self, bg=Theme.desktop_top, highlightthickness=0)
        self.canvas.place(x=0, y=0, relwidth=1, relheight=1)
        self.canvas.bind("<Configure>", self._draw_backdrop)

        self._build_desktop_icons()
        self._build_taskbar()

    def _draw_backdrop(self, event=None):
        self.canvas.delete("backdrop")
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        steps = 40
        for i in range(steps):
            t = i / steps
            r = int(int(Theme.desktop_top[1:3], 16) * (1 - t) + int(Theme.desktop_bottom[1:3], 16) * t)
            g = int(int(Theme.desktop_top[3:5], 16) * (1 - t) + int(Theme.desktop_bottom[3:5], 16) * t)
            b = int(int(Theme.desktop_top[5:7], 16) * (1 - t) + int(Theme.desktop_bottom[5:7], 16) * t)
            self.canvas.create_rectangle(0, h * t / 1, w, h * (t + 1 / steps), fill=f"#{r:02x}{g:02x}{b:02x}",
                                          outline="", tags="backdrop")
        self.canvas.tag_lower("backdrop")

    def _build_desktop_icons(self):
        for i, (symbol, label, cls) in enumerate(self.ICONS):
            frame = tk.Frame(self, bg=Theme.desktop_top)
            frame.place(x=24, y=24 + i * 96)

            tile = tk.Canvas(frame, width=56, height=56, bg=Theme.desktop_top,
                              highlightthickness=0, cursor="hand2")
            tile.pack()
            rid = rounded_rect(tile, 4, 4, 52, 52, 12, fill=Theme.icon_tile, outline="")
            tid = tile.create_text(28, 28, text=symbol, fill=Theme.accent, font=("Segoe UI", 20, "bold"))

            lbl = tk.Label(frame, text=label, font=Theme.FONT_SM, bg=Theme.desktop_top, fg="#dfe4ee")
            lbl.pack(pady=(4, 0))

            def on_enter(e, tile=tile, rid=rid):
                tile.itemconfig(rid, fill=Theme.icon_tile_hover)

            def on_leave(e, tile=tile, rid=rid):
                tile.itemconfig(rid, fill=Theme.icon_tile)

            def on_click(e, cls=cls):
                cls(self)

            tile.bind("<Enter>", on_enter)
            tile.bind("<Leave>", on_leave)
            tile.bind("<Double-Button-1>", on_click)
            lbl.bind("<Double-Button-1>", on_click)

    def _build_taskbar(self):
        self.taskbar = tk.Frame(self, bg=Theme.taskbar, height=46,
                                 highlightbackground=Theme.taskbar_border, highlightthickness=1)
        self.taskbar.place(relx=0, rely=1.0, relwidth=1.0, anchor="sw")

        self.start_btn = tk.Frame(self.taskbar, bg=Theme.accent, cursor="hand2")
        self.start_btn.pack(side="left", padx=(8, 10), pady=7)
        tk.Label(self.start_btn, text="⊞  Start", bg=Theme.accent, fg="white",
                  font=Theme.FONT, padx=14, pady=6, cursor="hand2").pack()
        for w in (self.start_btn, self.start_btn.winfo_children()[0]):
            w.bind("<Button-1>", self._toggle_start_menu)

        tk.Frame(self.taskbar, bg=Theme.taskbar_border, width=1).pack(side="left", fill="y", pady=8)

        self.task_strip = tk.Frame(self.taskbar, bg=Theme.taskbar)
        self.task_strip.pack(side="left", fill="both", expand=True, padx=6)

        clock_frame = tk.Frame(self.taskbar, bg=Theme.taskbar)
        clock_frame.pack(side="right", padx=14)
        self.clock_lbl = tk.Label(clock_frame, bg=Theme.taskbar, fg="white", font=Theme.FONT_SM,
                                   justify="right")
        self.clock_lbl.pack()
        self._tick_clock()

        self._start_menu = None

    def _toggle_start_menu(self, event=None):
        if self._start_menu and self._start_menu.winfo_exists():
            self._start_menu.destroy()
            self._start_menu = None
            return
        self._start_menu = StartMenu(self, self.start_btn)

    def _tick_clock(self):
        now = datetime.datetime.now()
        self.clock_lbl.config(text=now.strftime("%H:%M:%S\n%a %d %b"))
        self.after(1000, self._tick_clock)

    def usable_area(self):
        return self.winfo_width(), self.winfo_height() - 46

    # ---------- window registry ----------
    def register_window(self, win, title):
        self.windows.append(win)
        btn = tk.Frame(self.task_strip, bg="#1d2434", cursor="hand2")
        btn.pack(side="left", padx=3, pady=8, fill="y")
        lbl = tk.Label(btn, text=f"{AppWindow.ICONS.get(title,'▢')}  {title}", bg="#1d2434",
                        fg="white", font=Theme.FONT_SM, padx=10)
        lbl.pack(fill="both", expand=True)
        for w in (btn, lbl):
            w.bind("<Button-1>", lambda e: self._on_task_click(win))
        win._taskbtn = btn

    def _on_task_click(self, win):
        if not win.winfo_exists():
            return
        try:
            if win.wm_state() == "withdrawn" or not win.winfo_viewable():
                win.restore()
            else:
                win.focus_window()
        except tk.TclError:
            win.restore()

    def unregister_window(self, win):
        if win in self.windows:
            self.windows.remove(win)
        if hasattr(win, "_taskbtn"):
            win._taskbtn.destroy()
        if self.active_window is win:
            self.active_window = None

    def set_active_window(self, win):
        if self.active_window is win:
            return
        if self.active_window and self.active_window.winfo_exists():
            self.active_window.set_visual_active(False)
            if hasattr(self.active_window, "_taskbtn"):
                self.active_window._taskbtn.config(bg="#1d2434")
        self.active_window = win
        win.set_visual_active(True)
        if hasattr(win, "_taskbtn"):
            win._taskbtn.config(bg=Theme.accent)

    def refresh_file_explorers(self):
        for w in list(self.file_explorers):
            w.refresh()

    def refresh_task_managers(self):
        for w in list(self.task_managers):
            w.refresh()

    # ---------- session ----------
    def logoff(self):
        self.kernel.save()
        for w in list(self.windows):
            w.destroy()
        self.destroy()
        LoginScreen(self.root, self.kernel)

    def shutdown(self):
        self.kernel.save()
        self.root.destroy()


# --------------------------------------------------------------------------- #
# Boot splash + login
# --------------------------------------------------------------------------- #

class BootSplash(tk.Frame):
    def __init__(self, root, on_done):
        super().__init__(root, bg=Theme.desktop_top)
        self.pack(fill="both", expand=True)
        center = tk.Frame(self, bg=Theme.desktop_top)
        center.place(relx=0.5, rely=0.5, anchor="center")

        canvas = tk.Canvas(center, width=64, height=64, bg=Theme.desktop_top, highlightthickness=0)
        canvas.pack()
        rid = rounded_rect(canvas, 4, 4, 60, 60, 14, fill=Theme.icon_tile, outline="")
        canvas.create_text(32, 32, text="Py", fill=Theme.accent, font=("Segoe UI", 20, "bold"))

        tk.Label(center, text="PyOS", font=Theme.FONT_TITLE, bg=Theme.desktop_top,
                  fg="white").pack(pady=(14, 4))
        tk.Label(center, text=f"version {VERSION}", font=Theme.FONT_SM, bg=Theme.desktop_top,
                  fg="#7b869c").pack()

        bar_bg = tk.Frame(center, bg="#28304a", width=220, height=4)
        bar_bg.pack(pady=(24, 0))
        self.bar_fill = tk.Frame(bar_bg, bg=Theme.accent, width=0, height=4)
        self.bar_fill.place(x=0, y=0)
        self._bar_width = 220
        self._progress = 0
        self.on_done = on_done
        self._animate()

    def _animate(self):
        self._progress += random.randint(6, 16)
        w = min(self._bar_width, int(self._bar_width * self._progress / 100))
        self.bar_fill.configure(width=w)
        if self._progress < 100:
            self.after(80, self._animate)
        else:
            self.after(150, self.on_done)


class LoginScreen(tk.Frame):
    def __init__(self, root, kernel):
        super().__init__(root, bg=Theme.desktop_bottom)
        self.root = root
        self.kernel = kernel
        self.pack(fill="both", expand=True)

        bg_canvas = tk.Canvas(self, bg=Theme.desktop_top, highlightthickness=0)
        bg_canvas.place(x=0, y=0, relwidth=1, relheight=1)

        card = tk.Frame(self, bg="white", highlightbackground=Theme.win_border, highlightthickness=1)
        card.place(relx=0.5, rely=0.5, anchor="center")
        inner = tk.Frame(card, bg="white", padx=44, pady=36)
        inner.pack()

        logo = tk.Canvas(inner, width=52, height=52, bg="white", highlightthickness=0)
        logo.pack(pady=(0, 12))
        rounded_rect(logo, 2, 2, 50, 50, 12, fill=Theme.icon_tile, outline="")
        logo.create_text(26, 26, text="Py", fill=Theme.accent, font=("Segoe UI", 15, "bold"))

        tk.Label(inner, text="Sign in to PyOS", font=Theme.FONT_LG, bg="white",
                  fg=Theme.text_primary).pack(pady=(0, 2))

        first_run = not self.kernel.users
        sub = "Create the first administrator account" if first_run else "Enter your credentials to continue"
        tk.Label(inner, text=sub, font=Theme.FONT_SM, bg="white", fg=Theme.text_secondary).pack(pady=(0, 20))

        tk.Label(inner, text="Username", font=Theme.FONT_SM, bg="white", fg=Theme.text_secondary,
                  anchor="w").pack(fill="x")
        self.user_entry = tk.Entry(inner, font=Theme.FONT, width=28, relief="flat",
                                    highlightthickness=1, highlightbackground=Theme.win_border,
                                    highlightcolor=Theme.accent)
        self.user_entry.pack(pady=(4, 14), ipady=6)

        tk.Label(inner, text="Password", font=Theme.FONT_SM, bg="white", fg=Theme.text_secondary,
                  anchor="w").pack(fill="x")
        self.pass_entry = tk.Entry(inner, font=Theme.FONT, width=28, show="•", relief="flat",
                                    highlightthickness=1, highlightbackground=Theme.win_border,
                                    highlightcolor=Theme.accent)
        self.pass_entry.pack(pady=(4, 6), ipady=6)
        self.pass_entry.bind("<Return>", lambda e: self.submit())

        self.status = tk.Label(inner, text="", fg=Theme.danger, bg="white", font=Theme.FONT_SM)
        self.status.pack(pady=(0, 4), fill="x")

        label = "Create account & sign in" if first_run else "Sign in"
        btn = tk.Label(inner, text=label, bg=Theme.accent, fg="white", font=Theme.FONT,
                        cursor="hand2", pady=9)
        btn.pack(fill="x", pady=(10, 0))
        btn.bind("<Button-1>", lambda e: self.submit())
        btn.bind("<Enter>", lambda e: btn.config(bg=Theme.accent_hover))
        btn.bind("<Leave>", lambda e: btn.config(bg=Theme.accent))

        self.first_run = first_run
        self.user_entry.focus_set()

    def submit(self):
        uname = self.user_entry.get().strip()
        pw = self.pass_entry.get()
        if not uname or not pw:
            self.status.config(text="Enter a username and password.")
            return
        if self.first_run:
            self.kernel.create_user(uname, pw, admin=True)
            self._enter(uname)
        elif self.kernel.check_password(uname, pw):
            self._enter(uname)
        else:
            self.status.config(text="Incorrect username or password.")

    def _enter(self, uname):
        self.kernel.current_user = uname
        self.destroy()
        Desktop(self.root, self.kernel)


# --------------------------------------------------------------------------- #
# Entry point
# --------------------------------------------------------------------------- #

def main():
    kernel = Kernel()
    root = tk.Tk()
    root.title(f"PyOS Desktop v{VERSION}")
    root.geometry("1080x680")
    root.minsize(860, 560)
    setup_ttk_style()

    def show_login():
        LoginScreen(root, kernel)

    BootSplash(root, show_login)

    def on_close():
        kernel.save()
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", on_close)
    root.mainloop()


if __name__ == "__main__":
    main()