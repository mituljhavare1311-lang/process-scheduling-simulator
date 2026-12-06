# Process Scheduling Simulator - FCFS

Operating Systems mini-project. Simulates the First Come First Served (FCFS)
CPU scheduling algorithm with a results table, Gantt chart, performance
summary and an animated step-by-step simulation.

Two versions are included:

| Folder | What it is | How to run |
|---|---|---|
| `public/` | Web app (plain HTML, CSS, JavaScript; no build step, no dependencies) | Deploy to Vercel, or open `public/index.html` in a browser |
| `desktop/` | Python + Tkinter desktop app | `python main.py` |

## Run the web app locally
    npx serve public
Then open the address shown (usually http://localhost:3000).

## Formulas
- Turnaround Time = Completion Time - Arrival Time
- Waiting Time = Turnaround Time - Burst Time

## Sample test
P1 (AT 0, BT 5), P2 (AT 1, BT 3), P3 (AT 2, BT 2)
Expected: CT = 5, 8, 10 | TAT = 5, 7, 8 | WT = 0, 4, 6
Average WT = 3.33, Average TAT = 6.67, Total time = 10

## Project structure
    process-scheduling-simulator/
    |-- public/
    |   |-- index.html      (the complete web app)
    |   `-- favicon.svg
    |-- desktop/
    |   |-- main.py         (Tkinter version)
    |   `-- requirements.txt
    |-- package.json
    |-- vercel.json
    |-- .gitignore
    `-- README.md
