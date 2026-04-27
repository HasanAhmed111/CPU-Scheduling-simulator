import tkinter as tk
from tkinter import filedialog
from scheduler import *
from metrics import compute
from ui_tabs import ProcessTabs
from logger import EventLogger
from ui_graphs import GraphTabs

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("CPU Scheduling Simulator")
        self.geometry("1500x850")

        self.cpu_busy_time = 0
        self.cpu_total_time = 0

        top = tk.Frame(self)
        top.pack(fill="x")

        tk.Label(top, text="Processes").pack(side="left")
        self.n_entry = tk.Entry(top, width=5)
        self.n_entry.insert(0, "5")
        self.n_entry.pack(side="left", padx=5)

        tk.Label(top, text="Algorithm").pack(side="left")
        self.algo = tk.StringVar(self, "FCFS")
        tk.OptionMenu(
            top, self.algo,
            "FCFS", "SJF", "Priority", "Round Robin", "MLQ"
        ).pack(side="left", padx=5)
        self.algo.trace_add("write", self.on_algo_change)

        self.tq_label = tk.Label(top, text="Time Quantum")
        self.tq = tk.Entry(top, width=5)
        self.tq.insert(0, "2")
        self.tq_label.pack_forget()
        self.tq.pack_forget()

        self.priority_frame = tk.Frame(top)
        self.priority_frame.pack_forget()
        tk.Button(top, text="Run", command=self.run).pack(side="left", padx=5)
        tk.Button(top, text="Save Gantt", command=self.save_gantt).pack(side="left")

        center = tk.Frame(self)
        center.pack(fill="both", expand=True)
        self.sim = tk.Canvas(center, bg="white", height=260)
        self.sim.pack(side="left", fill="both", expand=True)
        right = tk.Frame(center, width=450)
        right.pack(side="right", fill="y")
        self.tabs_frame = tk.Frame(right)
        self.tabs_frame.pack(fill="both", expand=True)
        self.graphs = GraphTabs(right)


        log_frame = tk.LabelFrame(right, text="Event Log")
        log_frame.pack(fill="x")
        self.log_box = tk.Text(log_frame, height=8)
        self.log_box.pack(fill="both")
        self.logger = EventLogger(self.log_box)


        metrics_frame = tk.LabelFrame(right, text="Performance Metrics")
        metrics_frame.pack(fill="x", pady=5)
        self.metrics_label = tk.Label(metrics_frame, justify="left")
        self.metrics_label.pack(anchor="w")


        gantt_frame = tk.Frame(self)
        gantt_frame.pack(fill="x")
        self.gantt = tk.Canvas(
            gantt_frame, height=200, bg="white",
            scrollregion=(0, 0, 2000, 200)
        )
        self.gantt.pack(side="top", fill="x", expand=True)

        self.gantt_scroll = tk.Scrollbar(
            gantt_frame, orient="horizontal",
            command=self.gantt.xview
        )
        self.gantt_scroll.pack(fill="x")
        self.gantt.configure(xscrollcommand=self.gantt_scroll.set)

        self.tooltip = None

        self.queue_box = (40, 60, 200, 180)
        self.cpu_box = (300, 80, 460, 160)
        self.exit_x = 520

        self.current_time = 0

    def run(self):
        self.current_time = 0
        self.cpu_busy_time = 0
        self.cpu_total_time = 0

        self.graphs.reset_cpu()
        self.graphs.cpu_data.clear()
        self.graphs.th_data.clear()

        self.sim.delete("all")
        self.gantt.delete("all")
        self.log_box.delete("1.0", "end")
        for w in self.tabs_frame.winfo_children():
            w.destroy()

        self.processes = generate_processes(int(self.n_entry.get()))

        for p in self.processes:
            p.remaining = p.burst
            if hasattr(p, "finished_flag"):
                del p.finished_flag

        if self.algo.get() == "Priority":
            for i, p in enumerate(self.processes):
                p.priority = int(self.priority_entries[i].get())

        algo = self.algo.get()
        if algo == "FCFS":
            self.timeline = fcfs(self.processes)
        elif algo == "SJF":
            self.timeline = sjf(self.processes)
        elif algo == "Priority":
            self.timeline = priority(self.processes)
        elif algo == "Round Robin":
            self.timeline = round_robin(self.processes, int(self.tq.get()))
        else:
            self.timeline = mlq(self.processes)

        compute(self.processes)

        self.tabs = ProcessTabs(self.tabs_frame, self.processes)
        self.tabs.nb.pack(fill="both", expand=True)

        def update_throughput_graph(self):
            completed = sum(1 for p in self.processes if p.remaining <= 0)
            finished_count = getattr(self, "_last_completed_count", 0)
            if completed != finished_count:  
                throughput = completed / self.current_time if self.current_time > 0 else 0
                self.graphs.update_throughput(throughput)
                self._last_completed_count = completed

        self._last_completed_count = 0


        self.step = 0
        self.animate()


    def animate(self):
        if self.step >= len(self.timeline):
            self.stats = compute(self.processes)
            self.show_metrics()
            return

        p, run_time = self.timeline[self.step]
        self.current_time += run_time
        self.cpu_busy_time += run_time
        self.cpu_total_time = self.current_time

        util = (self.step + 1) / len(self.timeline) * 100
        self.graphs.update_cpu(util)
        self.logger.log(f"P{p.pid} executing for {run_time}")

        self.sim.delete("all")
        self.draw_static()
        self.draw_queue(exclude=p)

        x1, y1 = self.queue_box[0] + 20, self.queue_box[1] + 20
        proc = self.sim.create_rectangle(
            x1, y1, x1 + 70, y1 + 30,
            fill=p.color
        )
        label = self.sim.create_text(
            x1 + 35, y1 + 15,
            text=f"P{p.pid}"
        )

        self.move_to_cpu(proc, label, p, run_time)

        p.remaining -= run_time

        if p.remaining <= 0 and not hasattr(p, "finished_flag"):
            p.finish = self.current_time
            p.finished_flag = True

        completed = sum(1 for pr in self.processes if hasattr(pr, "finished_flag"))
        throughput = completed / self.current_time if self.current_time > 0 else 0
        self.graphs.update_throughput(throughput)


        self.tabs.update_live()

        x = self.step * 45 + 20
        self.gantt.create_rectangle(x, 60, x + 40, 120, fill=p.color)
        self.gantt.create_text(x + 20, 90, text=f"P{p.pid}")

        self.step += 1
        self.after(700, self.animate)

    def draw_static(self):
        qx1, qy1, qx2, qy2 = self.queue_box
        cx1, cy1, cx2, cy2 = self.cpu_box

        self.sim.create_rectangle(qx1, qy1, qx2, qy2)
        self.sim.create_text((qx1+qx2)//2, qy1-10, text="READY QUEUE")

        self.sim.create_rectangle(cx1, cy1, cx2, cy2)
        self.sim.create_text((cx1+cx2)//2, cy1-10, text="CPU")

        self.sim.create_text(self.exit_x + 20, 120, text="EXIT")

    def draw_queue(self, exclude=None):
        y = self.queue_box[1] + 20
        for p in self.processes:
            if p.remaining > 0 and p != exclude:
                self.sim.create_rectangle(
                    self.queue_box[0] + 20, y,
                    self.queue_box[0] + 90, y + 25,
                    fill=p.color
                )
                self.sim.create_text(
                    self.queue_box[0] + 55, y + 12,
                    text=f"P{p.pid}"
                )
                y += 30

    def move_to_cpu(self, proc, label, p, run_time, step=0):
        if step < 40:
            self.sim.move(proc, 6, 0)
            self.sim.move(label, 6, 0)
            self.after(15, lambda: self.move_to_cpu(proc, label, p, run_time, step+1))
        else:
            self.after(run_time * 400, lambda: self.exit_or_return(proc, label, p))

    def exit_or_return(self, proc, label, p, step=0):
        if p.remaining > 0:
            if step < 40:
                self.sim.move(proc, -6, 0)
                self.sim.move(label, -6, 0)
                self.after(15, lambda: self.exit_or_return(proc, label, p, step+1))
            else:
                self.finish_step()
        else:
            if step < 30:
                self.sim.move(proc, 6, 0)
                self.sim.move(label, 6, 0)
                self.after(15, lambda: self.exit_or_return(proc, label, p, step+1))
            else:
                self.finish_step()

    def finish_step(self):
        if self.step >= len(self.timeline):
            return

        p, dur = self.timeline[self.step]
        x = self.step * 50 + 20
        block = self.gantt.create_rectangle(x, 60, x + 45, 120, fill=p.color, tags="gantt")
        self.gantt.create_text(x + 22, 90, text=f"P{p.pid}")

        self.gantt.tag_bind(block, "<Enter>", lambda e, d=dur, pid=p.pid: self.show_tooltip(e, pid, d))
        self.gantt.tag_bind(block, "<Leave>", lambda e: self.hide_tooltip())
        self.gantt.configure(scrollregion=(0, 0, x + 200, 200))

        self.tabs.update()
        self.step += 1
        self.after(300, self.animate)

    def show_tooltip(self, event, pid, dur):
        self.hide_tooltip()
        x = self.gantt.canvasx(event.x)
        y = event.y - 20
        self.tooltip = self.gantt.create_text(x, y, text=f"P{pid} Burst: {dur}", fill="black", font=("Arial", 9, "bold"))

    def hide_tooltip(self):
        if self.tooltip:
            self.gantt.delete(self.tooltip)
            self.tooltip = None

    def save_gantt(self):
        file = filedialog.asksaveasfilename(defaultextension=".ps", filetypes=[("PostScript", "*.ps")])
        if file:
            self.gantt.postscript(file=file)

    def show_metrics(self):
        s = self.stats
        text = (
            f"Avg Waiting Time: {s['avg_wait']:.2f}\n"
            f"Avg Turnaround Time: {s['avg_turn']:.2f}\n"
            f"Avg Response Time: {s['avg_resp']:.2f}\n"
            f"CPU Utilization: {s['cpu_util']:.2f}%\n"
            f"Throughput: {s['throughput']:.2f}"
        )
        self.metrics_label.config(text=text)
        self.graphs.update_compare(self.processes)

    # ================= ALGO CHANGE =================
    def on_algo_change(self, *args):
        algo = self.algo.get()
        # Time Quantum
        if algo == "Round Robin":
            self.tq_label.pack(side="left")
            self.tq.pack(side="left", padx=5)
        else:
            self.tq_label.pack_forget()
            self.tq.pack_forget()
        # Priority
        if algo == "Priority":
            self.show_priority_popup()
        else:
            self.hide_priority_inputs()

    # ================= PRIORITY INPUTS =================
    def show_priority_inputs(self):
        self.priority_frame.pack(side="left", padx=10)
        for w in self.priority_frame.winfo_children():
            w.destroy()
        n = int(self.n_entry.get())
        self.priority_entries = []
        for i in range(n):
            tk.Label(self.priority_frame, text=f"P{i+1} Priority").grid(row=i, column=0)
            e = tk.Entry(self.priority_frame, width=5)
            e.insert(0, "1")
            e.grid(row=i, column=1)
            self.priority_entries.append(e)


    def show_priority_popup(self):
        n = len(self.processes)
        self.priority_popup = tk.Toplevel(self)
        self.priority_popup.title("Set Priorities")

        # Canvas + scrollbar
        canvas = tk.Canvas(self.priority_popup, width=250, height=300)
        scrollbar = tk.Scrollbar(self.priority_popup, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        # Frame inside canvas
        frame = tk.Frame(canvas)
        canvas.create_window((0, 0), window=frame, anchor="nw")

        self.priority_entries = []

        for i, p in enumerate(self.processes):
            tk.Label(frame, text=f"P{p.pid} Priority:").grid(row=i, column=0, padx=5, pady=2, sticky="w")
            entry = tk.Entry(frame, width=5)
            entry.insert(0, str(p.priority if hasattr(p, "priority") else 1))
            entry.grid(row=i, column=1, padx=5, pady=2)
            self.priority_entries.append(entry)

        def on_frame_configure(event):
            canvas.configure(scrollregion=canvas.bbox("all"))
        frame.bind("<Configure>", on_frame_configure)
        tk.Button(self.priority_popup, text="Save", command=self.priority_popup.destroy).pack(pady=5)


    def close_priority_popup(self):
        self.priority_popup.destroy()


    def hide_priority_inputs(self):
        self.priority_frame.pack_forget()


if __name__ == "__main__":
    App().mainloop()
