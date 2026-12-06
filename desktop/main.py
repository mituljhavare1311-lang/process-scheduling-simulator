"""
Process Scheduling Simulator - FCFS (First Come First Served)
Operating Systems Mini Project
Language : Python 3
GUI      : Tkinter (built into Python, no installation needed)
"""

import tkinter as tk
from tkinter import ttk, messagebox

# ======================================================================
# 1. CONSTANTS AND GLOBAL DATA
# ======================================================================

# ---- Colors (professional blue theme) ----
BG_COLOR = "#f4f6fb"        # window background
HEADER_COLOR = "#1f3a5f"    # dark blue header
ACCENT_COLOR = "#2e86de"    # blue
GREEN_COLOR = "#27ae60"
RED_COLOR = "#e74c3c"
ORANGE_COLOR = "#e67e22"
GREY_COLOR = "#7f8c8d"
IDLE_COLOR = "#bdc3c7"      # Gantt color for CPU idle time

# Each process gets one of these colors in the Gantt chart
BAR_COLORS = ["#3498db", "#e67e22", "#2ecc71", "#9b59b6",
              "#e74c3c", "#1abc9c", "#f39c12", "#34495e"]

# ---- Gantt chart drawing settings ----
UNIT_WIDTH = 45     # pixels used for ONE unit of time
LEFT_MARGIN = 30    # empty space on the left of the chart
BAR_TOP = 25        # y-position where the bars start
BAR_HEIGHT = 50     # height of each bar

# ---- Data storage (simple Python lists) ----
processes = []      # input processes: {"pid", "arrival", "burst"}
results = []        # calculated results (one dict per process)
gantt = []          # Gantt segments: (name, start_time, end_time)
total_time = 0      # time at which the last process finishes
after_id = None     # id of the running animation (used to stop it)


# ======================================================================
# 2. FCFS SCHEDULING LOGIC  (the actual Operating Systems part)
# ======================================================================

def get_arrival(process):
    """Helper used for sorting: returns the arrival time of a process."""
    return process["arrival"]


def fcfs_schedule(process_list):
    """
    Applies the First Come First Served algorithm.

    Returns:
        result_rows : list of dicts with start, completion, turnaround, waiting
        chart       : list of (name, start, end) tuples for the Gantt chart
    """
    # Step 1: Sort by arrival time (the process that arrives first goes first).
    # Python's sort is stable, so if two processes arrive at the same time,
    # the one that was entered first stays first.
    ordered = sorted(process_list, key=get_arrival)

    current_time = 0     # the CPU clock
    result_rows = []
    chart = []

    for p in ordered:
        # Step 2: If the CPU is free but the next process has not arrived yet,
        # the CPU stays IDLE until that process arrives.
        if current_time < p["arrival"]:
            chart.append(("Idle", current_time, p["arrival"]))
            current_time = p["arrival"]

        # Step 3: Run the process completely (FCFS is non-preemptive).
        start = current_time
        completion = start + p["burst"]

        # Step 4: Apply the formulas.
        turnaround = completion - p["arrival"]   # TAT = CT - AT
        waiting = turnaround - p["burst"]        # WT  = TAT - BT

        chart.append((p["pid"], start, completion))
        result_rows.append({
            "pid": p["pid"],
            "arrival": p["arrival"],
            "burst": p["burst"],
            "start": start,
            "completion": completion,
            "turnaround": turnaround,
            "waiting": waiting,
        })

        # Step 5: CPU clock moves to the completion time of this process.
        current_time = completion

    return result_rows, chart


# ======================================================================
# 3. INPUT VALIDATION
# ======================================================================

def validate_input(pid, arrival_text, burst_text):
    """
    Checks the user's input.
    Returns an error message (string) if something is wrong,
    or None if everything is correct.
    """
    if pid == "":
        return "Process ID cannot be empty."

    # Prevent duplicate process IDs (P1 and p1 are treated as the same)
    for p in processes:
        if p["pid"].upper() == pid.upper():
            return "Process ID '" + pid + "' already exists. Use a different ID."

    # Arrival time must be a whole number >= 0
    try:
        arrival = int(arrival_text)
    except ValueError:
        return "Arrival Time must be a whole number (example: 0, 1, 2)."
    if arrival < 0:
        return "Arrival Time must be zero or greater."

    # Burst time must be a whole number > 0
    try:
        burst = int(burst_text)
    except ValueError:
        return "Burst Time must be a whole number (example: 3, 5)."
    if burst <= 0:
        return "Burst Time must be greater than zero."

    return None   # no error


# ======================================================================
# 4. GUI HELPER FUNCTIONS
# ======================================================================

def refresh_process_table():
    """Re-draws the input process table from the 'processes' list."""
    for row in process_tree.get_children():
        process_tree.delete(row)
    for p in processes:
        process_tree.insert("", "end", values=(p["pid"], p["arrival"], p["burst"]))


def clear_results_table():
    """Removes all rows from the results table."""
    for row in result_tree.get_children():
        result_tree.delete(row)


def clear_summary():
    """Resets the performance summary labels."""
    avg_wt_var.set("-")
    avg_tat_var.set("-")
    total_var.set("-")


def show_summary():
    """Calculates and shows average waiting time, average TAT, total time."""
    count = len(results)
    total_wt = 0
    total_tat = 0
    for r in results:
        total_wt = total_wt + r["waiting"]
        total_tat = total_tat + r["turnaround"]

    avg_wt_var.set(f"{total_wt / count:.2f}")
    avg_tat_var.set(f"{total_tat / count:.2f}")
    total_var.set(str(total_time) + " units")


def insert_result_row(r):
    """Adds one process row to the results table."""
    result_tree.insert("", "end", values=(
        r["pid"], r["arrival"], r["burst"],
        r["completion"], r["turnaround"], r["waiting"]))


def draw_gantt(current_time=None):
    """
    Draws the Gantt chart on the canvas.
    If current_time is given (simulation), only the part of the chart
    up to that time is drawn.  If None, the full chart is drawn.
    """
    canvas.delete("all")
    if len(gantt) == 0:
        return

    show_full = current_time is None
    if show_full:
        current_time = total_time

    # Give each process its own color
    colors = {}
    for i in range(len(processes)):
        colors[processes[i]["pid"]] = BAR_COLORS[i % len(BAR_COLORS)]

    # Make the canvas scrollable if the chart is wide
    chart_width = LEFT_MARGIN * 2 + total_time * UNIT_WIDTH
    canvas.configure(scrollregion=(0, 0, chart_width, 130))

    label_y = BAR_TOP + BAR_HEIGHT + 18
    labelled_times = set()   # so the same time label is not drawn twice

    # Time axis line below the bars
    canvas.create_line(LEFT_MARGIN, BAR_TOP + BAR_HEIGHT + 4,
                       LEFT_MARGIN + total_time * UNIT_WIDTH,
                       BAR_TOP + BAR_HEIGHT + 4, fill="#95a5a6")

    # Always show the starting time 0
    canvas.create_text(LEFT_MARGIN, label_y, text="0",
                       font=("Segoe UI", 10, "bold"), fill="#2c3e50")
    labelled_times.add(0)

    for name, start, end in gantt:
        if start >= current_time:
            continue                       # this segment has not started yet

        draw_end = min(end, current_time)  # partly drawn while running
        x0 = LEFT_MARGIN + start * UNIT_WIDTH
        x1 = LEFT_MARGIN + draw_end * UNIT_WIDTH

        if name == "Idle":
            color = IDLE_COLOR
        else:
            color = colors[name]

        # The bar and the process name inside it
        canvas.create_rectangle(x0, BAR_TOP, x1, BAR_TOP + BAR_HEIGHT,
                                fill=color, outline="white", width=2)
        canvas.create_text((x0 + x1) / 2, BAR_TOP + BAR_HEIGHT / 2,
                           text=name, fill="white",
                           font=("Segoe UI", 11, "bold"))

        # Time labels below the chart (start and end of this segment)
        for t in (start, draw_end):
            if t not in labelled_times:
                labelled_times.add(t)
                x = LEFT_MARGIN + t * UNIT_WIDTH
                canvas.create_line(x, BAR_TOP + BAR_HEIGHT,
                                   x, BAR_TOP + BAR_HEIGHT + 8, fill="#7f8c8d")
                canvas.create_text(x, label_y, text=str(t),
                                   font=("Segoe UI", 10, "bold"),
                                   fill="#2c3e50")

    # During the simulation, show a red line at the current CPU time
    if not show_full and current_time < total_time:
        x = LEFT_MARGIN + current_time * UNIT_WIDTH
        canvas.create_line(x, BAR_TOP - 12, x, BAR_TOP + BAR_HEIGHT,
                           fill=RED_COLOR, width=2, dash=(4, 2))


def update_status(t):
    """Shows what the CPU is doing at time t, and who is in the ready queue."""
    if t >= total_time:
        status_var.set("Time = " + str(t) + "   |   All processes completed.")
        return

    # Which process is on the CPU right now?
    running = "Idle"
    for name, start, end in gantt:
        if start <= t < end:
            running = name

    # Ready queue = processes that have arrived but are still waiting
    waiting_list = []
    for r in results:
        if r["arrival"] <= t < r["start"]:
            waiting_list.append(r["pid"])

    if len(waiting_list) == 0:
        queue_text = "Empty"
    else:
        queue_text = "  ->  ".join(waiting_list)

    status_var.set("Time = " + str(t) + "   |   CPU running: " + running +
                   "   |   Ready Queue: " + queue_text)


# ======================================================================
# 5. BUTTON FUNCTIONS
# ======================================================================

def stop_simulation():
    """Stops a running animation (if any)."""
    global after_id
    if after_id is not None:
        root.after_cancel(after_id)
        after_id = None


def clear_output():
    """Clears results, summary and Gantt chart (but keeps the input list)."""
    global results, gantt, total_time
    stop_simulation()
    results = []
    gantt = []
    total_time = 0
    clear_results_table()
    clear_summary()
    canvas.delete("all")
    status_var.set("Add processes and click 'Calculate Scheduling' or 'Simulate'.")


def add_process():
    """Add Process button: validates the input and adds it to the table."""
    pid = pid_entry.get().strip()
    arrival_text = arrival_entry.get().strip()
    burst_text = burst_entry.get().strip()

    error = validate_input(pid, arrival_text, burst_text)
    if error is not None:
        messagebox.showerror("Invalid Input", error)
        return

    # Old results are no longer valid after a new process is added
    clear_output()

    processes.append({"pid": pid, "arrival": int(arrival_text),
                      "burst": int(burst_text)})
    refresh_process_table()

    # Clear the entry boxes and suggest the next ID (P1 -> P2 ...)
    pid_entry.delete(0, tk.END)
    arrival_entry.delete(0, tk.END)
    burst_entry.delete(0, tk.END)
    pid_entry.insert(0, "P" + str(len(processes) + 1))
    arrival_entry.focus_set()


def delete_selected():
    """Removes the process selected in the input table."""
    selected = process_tree.selection()
    if len(selected) == 0:
        messagebox.showinfo("Delete", "Please select a process in the table first.")
        return

    pid = process_tree.item(selected[0])["values"][0]
    for p in processes:
        if str(p["pid"]) == str(pid):
            processes.remove(p)
            break

    clear_output()
    refresh_process_table()


def load_sample():
    """Loads the sample test case: P1(0,5), P2(1,3), P3(2,2)."""
    clear_all(ask=False)
    for pid, at, bt in [("P1", 0, 5), ("P2", 1, 3), ("P3", 2, 2)]:
        processes.append({"pid": pid, "arrival": at, "burst": bt})
    refresh_process_table()
    pid_entry.delete(0, tk.END)
    pid_entry.insert(0, "P4")


def calculate_scheduling():
    """
    Calculate Scheduling button: runs FCFS and shows everything at once.
    Returns True if successful, False otherwise.
    """
    global results, gantt, total_time
    stop_simulation()

    if len(processes) == 0:
        messagebox.showwarning("No Processes", "Please add at least one process.")
        return False

    results, gantt = fcfs_schedule(processes)
    total_time = gantt[-1][2]          # end time of the last segment

    clear_results_table()
    for r in results:
        insert_result_row(r)
    show_summary()
    draw_gantt()
    status_var.set("Scheduling complete. Click 'Simulate' to watch it step by step.")
    return True


def get_delay():
    """Returns the animation speed (milliseconds per time unit)."""
    return SPEEDS[speed_box.get()]


def run_step(t):
    """One tick of the simulation clock (time = t)."""
    global after_id

    draw_gantt(t)          # draw the Gantt chart up to time t
    update_status(t)       # show CPU state and ready queue

    # A process that completes at time t now appears in the results table
    for r in results:
        if r["completion"] == t:
            insert_result_row(r)

    if t >= total_time:    # simulation finished
        show_summary()
        after_id = None
        return

    # Call this same function again for time t+1 after a short delay
    after_id = root.after(get_delay(), run_step, t + 1)


def start_simulation():
    """Simulate button: animates the FCFS execution time unit by time unit."""
    if not calculate_scheduling():
        return
    clear_results_table()      # results will appear as processes complete
    clear_summary()
    run_step(0)


def clear_all(ask=True):
    """Clear All button: removes everything and resets the form."""
    if ask and len(processes) > 0:
        if not messagebox.askyesno("Clear All", "Remove all processes and results?"):
            return
    processes.clear()
    clear_output()
    refresh_process_table()
    pid_entry.delete(0, tk.END)
    arrival_entry.delete(0, tk.END)
    burst_entry.delete(0, tk.END)
    pid_entry.insert(0, "P1")


def exit_app():
    """Exit button: closes the application after confirmation."""
    if messagebox.askyesno("Exit", "Do you want to exit the simulator?"):
        stop_simulation()
        root.destroy()


# ======================================================================
# 6. BUILDING THE WINDOW (GUI)
# ======================================================================

root = tk.Tk()
root.title("Process Scheduling Simulator - FCFS")
root.geometry("1100x780")
root.minsize(1000, 740)
root.configure(bg=BG_COLOR)

# ---- Table styling ----
style = ttk.Style()
style.theme_use("clam")
style.configure("Treeview", rowheight=26, font=("Segoe UI", 10),
                background="white", fieldbackground="white")
style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"),
                background=HEADER_COLOR, foreground="white")
style.map("Treeview.Heading", background=[("active", ACCENT_COLOR)])

# Variables that are linked to labels (they update the screen automatically)
avg_wt_var = tk.StringVar(value="-")
avg_tat_var = tk.StringVar(value="-")
total_var = tk.StringVar(value="-")
status_var = tk.StringVar(
    value="Add processes and click 'Calculate Scheduling' or 'Simulate'.")

SPEEDS = {"Slow (1 sec)": 1000, "Normal (0.6 sec)": 600, "Fast (0.2 sec)": 200}


def make_button(parent, text, color, command):
    """Creates a flat, colored button (keeps the code short)."""
    return tk.Button(parent, text=text, bg=color, fg="white",
                     activebackground=color, activeforeground="white",
                     font=("Segoe UI", 10, "bold"), relief="flat",
                     padx=14, pady=7, cursor="hand2", command=command)


# ---- Header ----
header = tk.Frame(root, bg=HEADER_COLOR)
header.pack(fill="x")
tk.Label(header, text="Process Scheduling Simulator",
         font=("Segoe UI", 20, "bold"), bg=HEADER_COLOR, fg="white"
         ).pack(pady=(10, 0))
tk.Label(header, text="First Come First Served (FCFS) - Non-Preemptive CPU Scheduling",
         font=("Segoe UI", 10), bg=HEADER_COLOR, fg="#d6e4f5"
         ).pack(pady=(0, 10))

# ---- Middle area: left = input, right = results ----
middle = tk.Frame(root, bg=BG_COLOR)
middle.pack(fill="x", padx=15, pady=(12, 0))

# ===== LEFT PANEL: process input =====
left = tk.LabelFrame(middle, text=" 1. Process Input ", bg=BG_COLOR,
                     font=("Segoe UI", 11, "bold"), fg=HEADER_COLOR, padx=10, pady=8)
left.pack(side="left", fill="y", padx=(0, 10))

tk.Label(left, text="Process ID:", bg=BG_COLOR, font=("Segoe UI", 10)
         ).grid(row=0, column=0, sticky="w", pady=4)
pid_entry = tk.Entry(left, font=("Segoe UI", 10), width=14)
pid_entry.grid(row=0, column=1, pady=4, padx=6)
pid_entry.insert(0, "P1")

tk.Label(left, text="Arrival Time:", bg=BG_COLOR, font=("Segoe UI", 10)
         ).grid(row=1, column=0, sticky="w", pady=4)
arrival_entry = tk.Entry(left, font=("Segoe UI", 10), width=14)
arrival_entry.grid(row=1, column=1, pady=4, padx=6)

tk.Label(left, text="Burst Time:", bg=BG_COLOR, font=("Segoe UI", 10)
         ).grid(row=2, column=0, sticky="w", pady=4)
burst_entry = tk.Entry(left, font=("Segoe UI", 10), width=14)
burst_entry.grid(row=2, column=1, pady=4, padx=6)
burst_entry.bind("<Return>", lambda event: add_process())   # Enter key adds

make_button(left, "Add Process", GREEN_COLOR, add_process
            ).grid(row=3, column=0, columnspan=2, sticky="ew", pady=(8, 3))
make_button(left, "Load Sample Data", ACCENT_COLOR, load_sample
            ).grid(row=4, column=0, columnspan=2, sticky="ew", pady=3)
make_button(left, "Delete Selected", GREY_COLOR, delete_selected
            ).grid(row=5, column=0, columnspan=2, sticky="ew", pady=3)

# Input process table
process_tree = ttk.Treeview(left, columns=("pid", "at", "bt"),
                            show="headings", height=5)
for col, title in (("pid", "Process"), ("at", "Arrival"), ("bt", "Burst")):
    process_tree.heading(col, text=title)
    process_tree.column(col, width=70, anchor="center")
process_tree.grid(row=6, column=0, columnspan=2, pady=(8, 0))

# ===== RIGHT PANEL: results =====
right = tk.LabelFrame(middle, text=" 2. Scheduling Results ", bg=BG_COLOR,
                      font=("Segoe UI", 11, "bold"), fg=HEADER_COLOR, padx=10, pady=8)
right.pack(side="left", fill="both", expand=True)

result_columns = ("pid", "at", "bt", "ct", "tat", "wt")
result_titles = ("Process ID", "Arrival Time", "Burst Time",
                 "Completion Time", "Turnaround Time", "Waiting Time")
result_tree = ttk.Treeview(right, columns=result_columns,
                           show="headings", height=7)
for col, title in zip(result_columns, result_titles):
    result_tree.heading(col, text=title)
    result_tree.column(col, width=110, anchor="center")
result_tree.pack(fill="both", expand=True)

# Performance summary (three "cards")
summary = tk.Frame(right, bg=BG_COLOR)
summary.pack(fill="x", pady=(10, 0))


def make_card(parent, title, variable, color):
    """Creates one summary card with a title and a big value."""
    card = tk.Frame(parent, bg="white", highlightbackground=color,
                    highlightthickness=2)
    card.pack(side="left", expand=True, fill="x", padx=4)
    tk.Label(card, text=title, bg="white", fg=GREY_COLOR,
             font=("Segoe UI", 9, "bold")).pack(pady=(5, 0))
    tk.Label(card, textvariable=variable, bg="white", fg=color,
             font=("Segoe UI", 15, "bold")).pack(pady=(0, 5))


make_card(summary, "AVERAGE WAITING TIME", avg_wt_var, ACCENT_COLOR)
make_card(summary, "AVERAGE TURNAROUND TIME", avg_tat_var, ORANGE_COLOR)
make_card(summary, "TOTAL EXECUTION TIME", total_var, GREEN_COLOR)

# ---- Gantt chart ----
gantt_frame = tk.LabelFrame(root, text=" 3. Gantt Chart ", bg=BG_COLOR,
                            font=("Segoe UI", 11, "bold"), fg=HEADER_COLOR,
                            padx=10, pady=6)
gantt_frame.pack(fill="x", padx=15, pady=10)

canvas = tk.Canvas(gantt_frame, height=115, bg="white", highlightthickness=0)
scrollbar = ttk.Scrollbar(gantt_frame, orient="horizontal", command=canvas.xview)
canvas.configure(xscrollcommand=scrollbar.set)
canvas.pack(fill="x")
scrollbar.pack(fill="x")

# Status line (shows CPU state during simulation)
tk.Label(root, textvariable=status_var, bg="#e8eef7", fg=HEADER_COLOR,
         font=("Segoe UI", 10, "bold"), anchor="w", padx=10, pady=6
         ).pack(fill="x", padx=15)

# ---- Bottom button bar ----
buttons = tk.Frame(root, bg=BG_COLOR)
buttons.pack(pady=12)

make_button(buttons, "Calculate Scheduling", ACCENT_COLOR, calculate_scheduling
            ).pack(side="left", padx=6)
make_button(buttons, "Simulate (Animated)", ORANGE_COLOR, start_simulation
            ).pack(side="left", padx=6)

tk.Label(buttons, text="Speed:", bg=BG_COLOR, font=("Segoe UI", 10)
         ).pack(side="left", padx=(10, 2))
speed_box = ttk.Combobox(buttons, values=list(SPEEDS.keys()),
                         state="readonly", width=16)
speed_box.set("Normal (0.6 sec)")
speed_box.pack(side="left", padx=(0, 10))

make_button(buttons, "Clear All", RED_COLOR, clear_all
            ).pack(side="left", padx=6)
make_button(buttons, "Exit", GREY_COLOR, exit_app
            ).pack(side="left", padx=6)

root.protocol("WM_DELETE_WINDOW", exit_app)   # window X button also asks
root.mainloop()
