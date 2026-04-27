import tkinter as tk


class EventLog:
    def __init__(self, parent):
        box = tk.LabelFrame(parent, text="Event Log")
        box.pack(fill="x", padx=5, pady=5)

        self.text = tk.Text(box, height=8, state="disabled")
        scroll = tk.Scrollbar(box, command=self.text.yview)
        self.text.config(yscrollcommand=scroll.set)

        self.text.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

    def add(self, msg):
        self.text.config(state="normal")
        self.text.insert("end", msg + "\n")
        self.text.see("end")
        self.text.config(state="disabled")
