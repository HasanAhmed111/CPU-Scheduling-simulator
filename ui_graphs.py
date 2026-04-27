import tkinter as tk
from tkinter import ttk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

class GraphTabs:
    def __init__(self, parent):
        self.nb = ttk.Notebook(parent)

        self.cpu_tab = ttk.Frame(self.nb)
        self.throughput_tab = ttk.Frame(self.nb)
        self.compare_tab = ttk.Frame(self.nb)

        self.nb.add(self.cpu_tab, text="CPU Utilization")
        self.nb.add(self.throughput_tab, text="Throughput")
        self.nb.add(self.compare_tab, text="Waiting Time Comparison")

        self.nb.pack(fill="both", expand=True)

        self.build_cpu_graph()
        self.build_throughput_graph()
        self.build_compare_graph()

    def build_cpu_graph(self):
        self.cpu_fig = Figure(figsize=(4, 2))
        self.cpu_ax = self.cpu_fig.add_subplot(111)
        self.cpu_ax.set_title("CPU Utilization (%)")
        self.cpu_ax.set_ylim(0, 100)

        self.cpu_canvas = FigureCanvasTkAgg(self.cpu_fig, self.cpu_tab)
        self.cpu_canvas.get_tk_widget().pack(fill="both", expand=True)

        self.cpu_data = []

    def build_throughput_graph(self):
        self.th_fig = Figure(figsize=(4, 2))
        self.th_ax = self.th_fig.add_subplot(111)
        self.th_ax.set_title("Throughput")

        self.th_canvas = FigureCanvasTkAgg(self.th_fig, self.throughput_tab)
        self.th_canvas.get_tk_widget().pack(fill="both", expand=True)

        self.th_data = []

    def build_compare_graph(self):
        self.cmp_fig = Figure(figsize=(4, 2))
        self.cmp_ax = self.cmp_fig.add_subplot(111)
        self.cmp_ax.set_title("Waiting Time Comparison")

        self.cmp_canvas = FigureCanvasTkAgg(self.cmp_fig, self.compare_tab)
        self.cmp_canvas.get_tk_widget().pack(fill="both", expand=True)

    def update_cpu(self, util):
        """
        Shows CPU utilization as a full bar percentage (0–100),
        using a horizontal bar filling up.
        """
        # Clear previous graph
        self.cpu_ax.clear()

        # Draw a single bar where height fills to utilization
        self.cpu_ax.barh(
            ["CPU"],              # horizontal category
            [util],               # value = utilization
            color="green"         # you can vary color by range
        )

        # Formatting
        self.cpu_ax.set_xlim(0, 100)         # always 0–100%
        self.cpu_ax.set_xlabel("Utilization (%)")
        self.cpu_ax.set_title("CPU Utilization (%)")
        self.cpu_ax.bar_label(self.cpu_ax.containers[0], fmt="%.1f%%")

        # Update the canvas
        self.cpu_canvas.draw_idle()

    def update_throughput(self, value):
        self.th_data.append(value)

        self.th_ax.clear()
        self.th_ax.plot(self.th_data, marker="o")
        self.th_ax.set_title("Throughput (Processes / Time)")
        self.th_ax.set_xlabel("Time")
        self.th_ax.set_ylabel("Throughput")

        self.th_canvas.draw_idle()

    def update_compare(self, processes):
        names = [f"P{p.pid}" for p in processes]
        waits = [p.waiting for p in processes]

        self.cmp_ax.clear()
        self.cmp_ax.bar(names, waits)
        self.cmp_ax.set_title("Waiting Time Comparison")
        self.cmp_ax.set_ylabel("Waiting Time")

        self.cmp_canvas.draw_idle()

    def reset_cpu(self):
        self.cpu_ax.clear()
        self.cpu_ax.barh(["CPU"], [0])
        self.cpu_ax.set_xlim(0, 100)
        self.cpu_ax.set_title("CPU Utilization (%)")
        self.cpu_canvas.draw_idle()


