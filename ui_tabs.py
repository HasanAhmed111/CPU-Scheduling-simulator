import tkinter as tk
from tkinter import ttk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
# from matplotlib.figure import Figure


class ProcessTabs:
    def __init__(self, parent, processes):
        self.processes = processes
        self.nb = ttk.Notebook(parent)

        self.info_tab = tk.Frame(self.nb)
        self.nb.add(self.info_tab, text="Process Info")

        self.build_table()

    def build_table(self):
        columns = (
            "PID", "Arrival", "Burst", "Priority",
            "Turnaround", "Waiting", "Remaining", "Response"
        )

        container = tk.Frame(self.info_tab)
        container.pack(fill="both", expand=True)

        scroll_y = tk.Scrollbar(container, orient="vertical")

        self.tree = ttk.Treeview(
            container,
            columns=columns,
            show="headings",
            yscrollcommand=scroll_y.set
        )

        scroll_y.config(command=self.tree.yview)

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100, anchor="center")

        self.tree.pack(side="left", fill="both", expand=True)
        scroll_y.pack(side="right", fill="y")

        self.update()

    def update(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        for p in self.processes:
            self.tree.insert(
                "",
                "end",
                values=(
                    f"P{p.pid}",
                    p.arrival,
                    p.burst,
                    p.priority,
                    p.turnaround,
                    p.waiting,
                    p.remaining,
                    p.response
                )
            )

class EventLog:
    def __init__(self, parent):
        frame = tk.LabelFrame(parent, text="Event Log")
        frame.pack(fill="x", padx=5, pady=5)

        self.text = tk.Text(frame, height=8, state="disabled")
        scrollbar = tk.Scrollbar(frame, command=self.text.yview)
        self.text.config(yscrollcommand=scrollbar.set)

        self.text.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def log(self, msg):
        self.text.config(state="normal")
        self.text.insert("end", msg + "\n")
        self.text.see("end")
        self.text.config(state="disabled")
        
def update_cpu_util(self, used, total):
    self.cpu_ax.clear()
    self.cpu_ax.bar(["Used", "Idle"], [used, total-used])
    self.cpu_ax.set_title("CPU Utilization")
    self.cpu_fig.canvas.draw()

def update_throughput(self, time, completed):
    self.thr_ax.clear()
    self.thr_ax.plot(time, completed)
    self.thr_ax.set_title("Throughput")
    self.thr_fig.canvas.draw()
