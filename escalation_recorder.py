# application version identifier
__version__ = "1.1"

import os
import tkinter as tk
from tkinter import messagebox, filedialog
import tkinter.font as tkfont
from datetime import datetime


class EscalationRecorder:
    def __init__(self, root):
        self.root = root
        root.title(f"Escalation Recorder v{__version__}")

        # Make columns and rows expandable so widgets scale on resize
        root.columnconfigure(0, weight=0)
        root.columnconfigure(1, weight=1)
        root.columnconfigure(2, weight=0)
        root.rowconfigure(3, weight=1)

        self.label_type = tk.Label(root, text="Escalation Details:")
        self.label_type.grid(row=0, column=0, sticky="w")
        self.type_entry = tk.Entry(root, width=40)
        # use "w" sticky so the entry doesn't automatically stretch to fill the
        # column; we'll resize it manually in _on_root_resize instead.
        self.type_entry.grid(row=0, column=1, padx=6, pady=6, sticky="w")

        self.label_time = tk.Label(root, text="Time (minutes):")
        self.label_time.grid(row=1, column=0, sticky="w")
        self.time_entry = tk.Entry(root, width=20)
        self.time_entry.grid(row=1, column=1, padx=6, pady=2, sticky="w")

        # place action buttons together in a frame so they stay anchored
        button_frame = tk.Frame(root)
        button_frame.grid(row=2, column=0, columnspan=3, sticky="w", pady=6)

        self.add_btn = tk.Button(button_frame, text="Add", command=self.add_item)
        self.add_btn.grid(row=0, column=0, padx=(6,0))

        self.finish_btn = tk.Button(button_frame, text="Finish & Save", command=self.finish)
        self.finish_btn.grid(row=0, column=1, padx=6)

        # clear and restart button resets the form without saving any data
        self.clear_btn = tk.Button(button_frame, text="Clear and Restart", command=self.clear_and_restart)
        self.clear_btn.grid(row=0, column=2, padx=6)

        # Place listbox inside a frame so it can expand with a scrollbar
        list_frame = tk.Frame(root)
        # span all three columns so the list fills the full width behind buttons
        list_frame.grid(row=3, column=0, columnspan=3, padx=6, pady=6, sticky="nsew")
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)

        self.listbox = tk.Listbox(list_frame, width=80, height=12)
        self.listbox.grid(row=0, column=0, sticky="nsew")

        self.scrollbar = tk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.listbox.yview)
        self.scrollbar.grid(row=0, column=1, sticky="ns")
        self.listbox.config(yscrollcommand=self.scrollbar.set)

        self.items = []  # list of tuples (type, time)

        # Compute a sensible maximum pixel width for the input entries based
        # on the Finish button width so inputs don't grow unboundedly.
        root.update_idletasks()
        try:
            finish_px = self.finish_btn.winfo_reqwidth()
        except Exception:
            finish_px = 120
        # keep entries just slightly wider than the Finish button
        self._max_entry_px = finish_px + 12

        # average character pixel width for the entry font
        font = tkfont.nametofont(self.type_entry.cget("font"))
        self._char_px = max(6, font.measure("0"))

        # set initial entry widths so they don't start oversized
        max_chars = max(6, int(self._max_entry_px / self._char_px))
        try:
            self.type_entry.config(width=max_chars)
            self.time_entry.config(width=max(6, min(max_chars, 20)))
        except Exception:
            pass

        # Bind a resize handler to cap entry widths while allowing shrink
        root.bind("<Configure>", self._on_root_resize)
        # force initial sizing once we've computed measurements
        self._on_root_resize(None)

    def clear_and_restart(self):
        """Clear the current entries and reset buttons without saving."""
        self.items.clear()
        self.listbox.delete(0, tk.END)
        self.add_btn.config(state=tk.NORMAL)
        self.finish_btn.config(state=tk.NORMAL)
        self.type_entry.delete(0, tk.END)
        self.time_entry.delete(0, tk.END)
        self.type_entry.focus()

    def _on_root_resize(self, event):
        # Total window width
        w = max(160, self.root.winfo_width())
        # estimate left column width using label widths + padding
        left_w = max(self.label_type.winfo_reqwidth(), self.label_time.winfo_reqwidth()) + 12
        avail = max(40, w - left_w - 40)
        desired = min(avail, self._max_entry_px)
        chars = max(6, int(desired / self._char_px))
        try:
            self.type_entry.config(width=chars)
            # keep time entry smaller but allow shrinking
            self.time_entry.config(width=max(6, min(chars, 20)))
        except Exception:
            pass

    def add_item(self):
        etype = self.type_entry.get().strip()
        tval = self.time_entry.get().strip()
        if not etype:
            messagebox.showwarning("Input error", "Please enter escalation details.")
            return
        try:
            time_num = float(tval)
        except Exception:
            messagebox.showwarning("Input error", "Please enter a numeric time (minutes).")
            return

        self.items.append((etype, time_num))
        self.listbox.insert(tk.END, f"{len(self.items)}. {etype} — {time_num}")
        self.type_entry.delete(0, tk.END)
        self.time_entry.delete(0, tk.END)
        self.type_entry.focus()

    def finish(self):
        if not self.items:
            messagebox.showinfo("No items", "No escalations recorded.")
            return

        default_name = f"escalations_{datetime.now().strftime('%Y%m%d_%H%M%S')}_v{__version__}.txt"
        path = filedialog.asksaveasfilename(defaultextension=".txt", initialfile=default_name,
                                            filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
        if not path:
            return

        total_items = len(self.items)
        total_time = sum(t for _, t in self.items)

        with open(path, "w", encoding="utf-8") as f:
            f.write("Escalation Records\n")
            f.write("==================\n\n")
            for idx, (etype, time_num) in enumerate(self.items, start=1):
                f.write(f"{idx}. {etype} — {time_num}\n")
            f.write("\n")
            f.write(f"Total items: {total_items}\n")
            f.write(f"Total time (minutes): {total_time}\n")

        # automatically open the file after saving; os.startfile works on Windows
        try:
            os.startfile(path)
        except Exception:
            pass
        messagebox.showinfo("Saved", f"Escalations saved to:\n{path}")
        self.add_btn.config(state=tk.DISABLED)
        self.finish_btn.config(state=tk.DISABLED)


def main():
    root = tk.Tk()
    app = EscalationRecorder(root)
    root.mainloop()


if __name__ == "__main__":
    main()