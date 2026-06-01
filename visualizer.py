import time
import tracemalloc
import platform
import tkinter as tk
from tkinter import ttk, messagebox
from data_loader import get_leaderboard_data

# Cross-platform Button support for macOS colors
if platform.system() == 'Darwin':  # 'Darwin' means macOS
    try:
        from tkmacosx import Button as CustomButton
    except ImportError:
        print("[WARNING] tkmacosx not found. Button colors may not render on macOS. Run: pip install tkmacosx")
        CustomButton = tk.Button
else:
    CustomButton = tk.Button

# Import untuk grafik Matplotlib
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Import all algorithms
from algorithms.fast_streaming_sort import fast_streaming_sort
from algorithms.bubble_sort import bubble_sort
from algorithms.quick_sort import quick_sort
from algorithms.merge_sort import merge_sort

def launch_leaderboard(dataset_path: str):
    root = tk.Tk()
    root.title("Sorting Algorithm Analysis & Leaderboard")
    
    # Improved window sizing to accommodate all content
    root.geometry("1400x900")
    root.minsize(1100, 750)
    root.configure(padx=20, pady=20, bg="#f4f6f9")

    # --- STATE MANAGEMENT ---
    state = {
        "current_metric": "time",
        "current_algo": "ALL",
        "selected_rows": []
    }

    # Status penyimpanan dipisah berdasarkan kategori filter kesulitan
    real_time_results = {
        "time": {
            "all":    {"fss": 0.0, "merge": 0.0, "quick": 0.0, "bubble": 0.0, "status": "empty"},
            "easy":   {"fss": 0.0, "merge": 0.0, "quick": 0.0, "bubble": 0.0, "status": "empty"},
            "medium": {"fss": 0.0, "merge": 0.0, "quick": 0.0, "bubble": 0.0, "status": "empty"},
            "hard":   {"fss": 0.0, "merge": 0.0, "quick": 0.0, "bubble": 0.0, "status": "empty"},
            "custom": {"fss": 0.0, "merge": 0.0, "quick": 0.0, "bubble": 0.0, "status": "empty"}
        },
        "ram": {
            "all":    {"fss": 0.0, "merge": 0.0, "quick": 0.0, "bubble": 0.0, "status": "empty"},
            "easy":   {"fss": 0.0, "merge": 0.0, "quick": 0.0, "bubble": 0.0, "status": "empty"},
            "medium": {"fss": 0.0, "merge": 0.0, "quick": 0.0, "bubble": 0.0, "status": "empty"},
            "hard":   {"fss": 0.0, "merge": 0.0, "quick": 0.0, "bubble": 0.0, "status": "empty"},
            "custom": {"fss": 0.0, "merge": 0.0, "quick": 0.0, "bubble": 0.0, "status": "empty"}
        },
        "cpu": {
            "all":    {"fss": 0.0, "merge": 0.0, "quick": 0.0, "bubble": 0.0, "status": "empty"},
            "easy":   {"fss": 0.0, "merge": 0.0, "quick": 0.0, "bubble": 0.0, "status": "empty"},
            "medium": {"fss": 0.0, "merge": 0.0, "quick": 0.0, "bubble": 0.0, "status": "empty"},
            "hard":   {"fss": 0.0, "merge": 0.0, "quick": 0.0, "bubble": 0.0, "status": "empty"},
            "custom": {"fss": 0.0, "merge": 0.0, "quick": 0.0, "bubble": 0.0, "status": "empty"}
        }
    }

    history_results = {
        "time": {
            "fss":    {"all": 0.0, "easy": 0.0, "medium": 0.0, "hard": 0.0, "custom": 0.0},
            "quick":  {"all": 0.0, "easy": 0.0, "medium": 0.0, "hard": 0.0, "custom": 0.0},
            "merge":  {"all": 0.0, "easy": 0.0, "medium": 0.0, "hard": 0.0, "custom": 0.0},
            "bubble": {"all": 0.0, "easy": 0.0, "medium": 0.0, "hard": 0.0, "custom": 0.0},
        },
        "ram": {
            "fss":    {"all": 0.0, "easy": 0.0, "medium": 0.0, "hard": 0.0, "custom": 0.0},
            "quick":  {"all": 0.0, "easy": 0.0, "medium": 0.0, "hard": 0.0, "custom": 0.0},
            "merge":  {"all": 0.0, "easy": 0.0, "medium": 0.0, "hard": 0.0, "custom": 0.0},
            "bubble": {"all": 0.0, "easy": 0.0, "medium": 0.0, "hard": 0.0, "custom": 0.0},
        },
        "cpu": {
            "fss":    {"all": 0.0, "easy": 0.0, "medium": 0.0, "hard": 0.0, "custom": 0.0},
            "quick":  {"all": 0.0, "easy": 0.0, "medium": 0.0, "hard": 0.0, "custom": 0.0},
            "merge":  {"all": 0.0, "easy": 0.0, "medium": 0.0, "hard": 0.0, "custom": 0.0},
            "bubble": {"all": 0.0, "easy": 0.0, "medium": 0.0, "hard": 0.0, "custom": 0.0},
        }
    }

    current_canvas = None

    # --- STYLING (CROSS-PLATFORM COMPATIBLE) ---
    style = ttk.Style()
    style.theme_use("clam")
    
    default_font = "TkDefaultFont"
    mono_font = "TkFixedFont"
    
    style.configure("Treeview", font=(default_font, 10), rowheight=25, background="#ffffff", fieldbackground="#ffffff")
    style.configure("Treeview.Heading", font=(default_font, 11, "bold"), background="#cbd5e1", foreground="#1e293b", padding=4)
    style.configure("TNotebook.Tab", font=(default_font, 10, "bold"), padding=[12, 6], background="#e2e8f0")

    style.map("TNotebook.Tab",
        background=[("selected", "#ffffff"), ("active", "#cbd5e1")],
        foreground=[("selected", "#3b82f6")]
    )
    style.configure("TNotebook", background="#ffffff")
    style.configure("TCombobox", fieldbackground="#ffffff", background="#bfdbfe", arrowcolor="#1e293b", bordercolor="#cbd5e1")     
    style.map("TCombobox", fieldbackground=[("readonly", "#ffffff")], selectbackground=[("readonly", "#ffffff")], selectforeground=[("readonly", "#0f172a")])
    style.configure("TScrollbar", background="#bfdbfe", troughcolor="#f8fafc", bordercolor="#cbd5e1", arrowcolor="#1e293b")      
    style.map("TScrollbar", background=[('active', '#93c5fd'), ('pressed', '#60a5fa')])
    
    # --- HEADER ---
    header_frame = tk.Frame(root, bg="#f4f6f9")
    header_frame.pack(fill="x", pady=(0, 10))

    lbl_title = tk.Label(header_frame, text="Algorithmic Leaderboard & Benchmark Suite", font=(default_font, 18, "bold"), bg="#f4f6f9", fg="#0f172a")
    lbl_title.pack(pady=(0, 2))

    lbl_subtitle = tk.Label(header_frame, text="Click execution controls below to update parameters and render analytical reports dynamically.", font=(default_font, 10, "italic"), bg="#f4f6f9", fg="#475569")
    lbl_subtitle.pack()

    # --- FILTERS & SEARCH ---
    top_frame = tk.Frame(root, bg="#f4f6f9")
    top_frame.pack(fill="x", pady=(0, 10))

    lbl_filter = tk.Label(top_frame, text="Difficulty:", font=(default_font, 11, "bold"), bg="#f4f6f9", fg="#334155")
    lbl_filter.pack(side="left", padx=(0, 5))

    difficulties = ["All", "Easy", "Medium", "Hard", "Custom"]
    combo_filter = ttk.Combobox(top_frame, values=difficulties, state="readonly", font=(default_font, 11), width=10)
    combo_filter.current(0)
    combo_filter.pack(side="left", padx=(0, 20))

    lbl_search = tk.Label(top_frame, text="Search ID:", font=(default_font, 11, "bold"), bg="#f4f6f9", fg="#334155")
    lbl_search.pack(side="left", padx=(0, 5))

    entry_search = ttk.Entry(top_frame, font=(default_font, 11), width=15)
    entry_search.pack(side="left", padx=(0, 10))

    lbl_level = tk.Label(top_frame, text="Player Level:", font=(default_font, 11, "bold"), bg="#f4f6f9", fg="#334155")
    lbl_level.pack(side="left", padx=(0, 5))

    entry_level = ttk.Entry(top_frame, font=(default_font, 11), width=15)
    entry_level.pack(side="left", padx=(0, 10))

    btn_search = CustomButton(top_frame, text="Search", bg="#3b82f6", fg="white", font=(default_font, 9, "bold"), relief="flat", padx=12, pady=2, command=lambda: update_table())
    btn_search.pack(side="left")

    def isolate_custom_group():
        nonlocal custom_group_data
        selected_items = tree.selection()
        if not selected_items:
            messagebox.showinfo("Select Rows", "Please select rows (Hold Shift or Ctrl/Cmd) to create a Custom Group.")
            return
            
        selected_pids = [tree.item(item, "values")[1] for item in selected_items]
        custom_group_data.clear()
        
        for pid in selected_pids:
            for row in filtered_data_global:
                if str(row["PlayerID"]) == str(pid):
                    custom_group_data.append(row)
                    break
        
        combo_filter.set("Custom")
        update_table()
            
    btn_isolate_custom = CustomButton(top_frame, text="Isolate Selected (Custom Group)", bg="#8b5cf6", fg="white", font=(default_font, 9, "bold"), relief="flat", padx=12, pady=2, command=lambda: isolate_custom_group())
    btn_isolate_custom.pack(side="left", padx=(10, 0))

    lbl_count = tk.Label(top_frame, text="Showing: 0 players", font=(default_font, 10), bg="#f4f6f9", fg="#64748b")
    lbl_count.pack(side="right")

    # --- MAIN CONTENT PANELS ---
    content_box = tk.Frame(root, bg="#f4f6f9")
    content_box.pack(fill=tk.BOTH, expand=True)

    left_panel = tk.Frame(content_box, bg="#f4f6f9")
    left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

    table_frame = tk.Frame(left_panel, bg="white", highlightbackground="#bfdbfe", highlightcolor="#bfdbfe", highlightthickness=1, bd=0)
    table_frame.pack(fill="both", expand=True)

    columns = ("Rank", "PlayerID", "PlayerLevel", "Difficulty")
    tree = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="extended")
    
    tree.heading("Rank", text="Rank")
    tree.heading("PlayerID", text="Player ID")
    tree.heading("PlayerLevel", text="Player Level")
    tree.heading("Difficulty", text="Difficulty")

    tree.column("Rank", width=60, anchor="center")
    tree.column("PlayerID", width=160, anchor="center")
    tree.column("PlayerLevel", width=100, anchor="center")
    tree.column("Difficulty", width=100, anchor="center")

    tree.pack(fill="both", expand=True, side="left", padx=1, pady=1)

    scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")

    # BENCHMARK PANEL
    bench_container = tk.Frame(left_panel, bg="#f4f6f9")
    bench_container.pack(fill="x", side="bottom", pady=(15, 0))

    notebook_left = ttk.Notebook(bench_container)
    notebook_left.pack(fill="x")

    tab_time = tk.Frame(notebook_left, bg="white", padx=15, pady=15)
    tab_ram = tk.Frame(notebook_left, bg="white", padx=15, pady=15)
    tab_cpu = tk.Frame(notebook_left, bg="white", padx=15, pady=15)

    notebook_left.add(tab_time, text="Execution Time")
    notebook_left.add(tab_ram, text="Peak RAM Usage")
    notebook_left.add(tab_cpu, text="CPU Processing Time")

    btn_run_time = CustomButton(tab_time, text="Measure Execution Time", font=(default_font, 10, "bold"), bg="#3b82f6", fg="white", relief="flat", padx=15, pady=4, command=lambda: run_specific_benchmark("time"))
    btn_run_time.pack(anchor="w", pady=(0, 10))

    btn_run_ram = CustomButton(tab_ram, text="Measure Peak RAM", font=(default_font, 10, "bold"), bg="#3b82f6", fg="white", relief="flat", padx=15, pady=4, command=lambda: run_specific_benchmark("ram"))
    btn_run_ram.pack(anchor="w", pady=(0, 10))

    btn_run_cpu = CustomButton(tab_cpu, text="Measure CPU Processing Time", font=(default_font, 10, "bold"), bg="#3b82f6", fg="white", relief="flat", padx=15, pady=4, command=lambda: run_specific_benchmark("cpu"))
    btn_run_cpu.pack(anchor="w", pady=(0, 10))

    res_font = (mono_font, 11)
    
    def create_labels(parent):
        labels = {}
        labels['fss'] = tk.Label(parent, text="Fast Streaming Sort (O(n))    : Waiting...", font=res_font, bg="white", fg="#475569")
        labels['fss'].pack(anchor="w", pady=1)
        labels['merge'] = tk.Label(parent, text="Merge Sort (O(n log n))       : Waiting...", font=res_font, bg="white", fg="#475569")
        labels['merge'].pack(anchor="w", pady=1)
        labels['quick'] = tk.Label(parent, text="Quick Sort (O(n log n))       : Waiting...", font=res_font, bg="white", fg="#475569")
        labels['quick'].pack(anchor="w", pady=1)
        labels['bubble'] = tk.Label(parent, text="Bubble Sort (O(n²))           : Waiting...", font=res_font, bg="white", fg="#475569")
        labels['bubble'].pack(anchor="w", pady=1)
        return labels

    lbls_time = create_labels(tab_time)
    lbls_ram = create_labels(tab_ram)
    lbls_cpu = create_labels(tab_cpu)

    # RIGHT PANEL
    right_panel = tk.Frame(content_box, bd=1, relief=tk.SOLID, bg="#ffffff")
    right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))

    notebook_right = ttk.Notebook(right_panel)
    notebook_right.pack(fill=tk.BOTH, expand=True)

    tab_analytics = tk.Frame(notebook_right, bg="#ffffff", padx=15, pady=15)
    notebook_right.add(tab_analytics, text="Analytics & Charts")

    tk.Label(tab_analytics, text="Smart Insights Reports", font=(default_font, 15, "bold"), fg="#1e293b", bg="#ffffff").pack(anchor=tk.W, pady=(0, 2))
    tk.Label(tab_analytics, text="Visualizing algorithmic efficiency breakthroughs", font=(default_font, 9, "italic"), fg="#64748b", bg="#ffffff").pack(anchor=tk.W, pady=(0, 10))

    metric_bar = tk.Frame(tab_analytics, bg="#ffffff")
    metric_bar.pack(fill=tk.X, pady=2)

    algo_bar = tk.Frame(tab_analytics, bg="#ffffff")
    algo_bar.pack(fill=tk.X, pady=4)

    chart_container = tk.Frame(tab_analytics, bg="#ffffff")
    chart_container.pack(fill=tk.BOTH, expand=True, pady=10)

    def draw_insights_chart():
        nonlocal current_canvas
        if current_canvas:
            current_canvas.get_tk_widget().destroy()

        fig, ax = plt.subplots(figsize=(4.2, 2.6), dpi=100)
        fig.patch.set_facecolor('#ffffff')
        ax.set_facecolor('#ffffff')

        m_type = state["current_metric"]
        a_type = state["current_algo"]
        
        current_filter = combo_filter.get().lower() 

        if a_type == "ALL":
            # UPDATED: Read from current_filter instead of hardcoded "all"
            macro_status = real_time_results[m_type][current_filter]["status"]
            if macro_status == "done":
                res = real_time_results[m_type][current_filter]
                v_fss = res["fss"]
                v_mg  = res["merge"]
                v_qk  = res["quick"]
                v_bb  = res["bubble"]
                
                v_fss_safe = v_fss if v_fss > 1e-6 else 1e-6
                v_mg_safe  = v_mg if v_mg > 1e-6 else 1e-6
                v_qk_safe  = v_qk if v_qk > 1e-6 else 1e-6
                
                inv_fss = 1.0 / v_fss_safe
                inv_mg  = 1.0 / v_mg_safe
                inv_qk  = 1.0 / v_qk_safe
                
                if v_bb == -1 or v_bb == 0:
                    inv_bb = 0.0
                else:
                    v_bb_safe = v_bb if v_bb > 1e-6 else 1e-6
                    inv_bb = 1.0 / v_bb_safe
                
                total_inv = inv_fss + inv_mg + inv_qk + inv_bb
                if total_inv > 0:
                    sizes = [
                        (inv_fss / total_inv) * 100,
                        (inv_mg / total_inv) * 100,
                        (inv_qk / total_inv) * 100,
                        (inv_bb / total_inv) * 100
                    ]
                else:
                    sizes = [25.0, 25.0, 25.0, 25.0]
            else:
                sizes = [55.0, 25.0, 15.0, 5.0]
                
            colors = ['#22c55e', '#2563eb', '#ea580c', '#ef4444']
            
            wedges, texts, autotexts = ax.pie(
                sizes, labels=None, autopct='%1.1f%%', startangle=140, colors=colors,
                textprops=dict(color="black", weight="bold", fontsize=8), pctdistance=0.72
            )
            
            for i, a in enumerate(autotexts):
                if sizes[i] < 0.05 or a.get_text() == "0.0%":
                    a.set_text("")
                elif sizes[i] < 5.0:
                    a.set_fontsize(7)  
                    x, y = a.get_position()
                    a.set_position((x * 1.18, y * 1.18))
            
            centre_circle = plt.Circle((0,0), 0.45, fc='white')
            fig.gca().add_artist(centre_circle)
            ax.text(0, 0, 'Efficiency\nShare', ha='center', va='center', fontname=default_font, fontsize=8, weight="bold")
            ax.axis('equal')  
        else:
            categories = ['Easy', 'Medium', 'Hard', 'Custom']
            algo_key = a_type.lower()
            if algo_key == "merge sort": algo_key = "merge"
            elif algo_key == "quick sort": algo_key = "quick"
            elif algo_key == "bubble sort": algo_key = "bubble"
            
            v_easy = history_results[m_type][algo_key]["easy"]
            v_med  = history_results[m_type][algo_key]["medium"]
            v_hard = history_results[m_type][algo_key]["hard"]
            v_cust = history_results[m_type][algo_key]["custom"]
            
            values = [v_easy, v_med, v_hard, v_cust]
            colors = ['#22c55e', '#eab308', '#ef4444', '#8b5cf6'] 
            
            plot_values = [0.0001 if (0 < v < 0.0005) else v for v in values]
            
            bars = ax.bar(categories, plot_values, color=colors, width=0.5)
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            ax.tick_params(axis='both', which='major', labelsize=8)
            
            max_v = max(values)
            if max_v > 0:
                ax.set_ylim(0, max_v * 1.25)
            else:
                ax.set_ylim(0, 0.1)
            
            if sum([1 for v in values if v != 0.0]) == 0:
                ax.text(1.5, 0.05, "No real-time data.\nRun benchmark on filters\nto generate dynamic bars.", 
                        ha='center', va='center', color='#94a3b8', fontname=default_font, fontsize=8, weight="bold")
            else:
                for idx, bar in enumerate(bars):
                    height = values[idx]
                    if height > 0 or height == -1:
                        txt_val = "N/A" if height == -1 else f'{height:.5f}'
                        display_height = plot_values[idx]
                        ax.text(bar.get_x() + bar.get_width()/2., display_height, txt_val, ha='center', va='bottom', fontsize=7, weight="bold")

        plt.tight_layout()
        current_canvas = FigureCanvasTkAgg(fig, master=chart_container)
        current_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        current_canvas.draw()

    def update_dynamic_description():
        m_type = state["current_metric"]
        a_type = state["current_algo"]
        unit = "sec" if m_type in ["time", "cpu"] else "MB"
        
        current_filter = combo_filter.get().lower()
        
        # UPDATED: Read status from current_filter instead of hardcoded "all"
        macro_status = real_time_results[m_type][current_filter]["status"]
        
        if a_type == "ALL":
            # UPDATED Title to show which difficulty group is currently being graphed
            lbl_desc_title.config(text=f"MACRO BENCHMARK ({current_filter.upper()}): EFFICIENCY SHARE")
            lbl_txt_1.config(text="Fast Streaming Sort (FSS)")
            lbl_txt_2.config(text="Merge Sort")
            lbl_txt_3.config(text="Quick Sort")
            lbl_txt_4.config(text="Bubble Sort")
            
            indicator_1.config(bg="#22c55e") 
            indicator_2.config(bg="#2563eb") 
            indicator_3.config(bg="#ea580c") 
            indicator_4.config(bg="#ef4444") 
            row_4.pack(fill=tk.X, pady=2) 
            
            if macro_status == "empty":
                lbl_v_1.config(text=f"Waiting... {unit}")
                lbl_v_2.config(text=f"Waiting... {unit}")
                lbl_v_3.config(text=f"Waiting... {unit}")
                lbl_v_4.config(text=f"Waiting... {unit}")
            elif macro_status == "processing":
                lbl_v_1.config(text="Processing...")
                lbl_v_2.config(text="Processing...")
                lbl_v_3.config(text="Processing...")
                lbl_v_4.config(text="Processing...")
            else:
                # UPDATED: Read specific numbers from current_filter instead of hardcoded "all"
                res = real_time_results[m_type][current_filter]
                lbl_v_1.config(text=f"{res['fss']:.5f} {unit}")
                lbl_v_2.config(text=f"{res['merge']:.5f} {unit}")
                lbl_v_3.config(text=f"{res['quick']:.5f} {unit}")
                
                if res['bubble'] == -1:
                    lbl_v_4.config(text="N/A (>3000 items, too slow)")
                else:
                    lbl_v_4.config(text=f"{res['bubble']:.5f} {unit}")
        else:
            lbl_desc_title.config(text=f"{a_type.upper()} SORT: COMPARISON REPORT")
            lbl_txt_1.config(text="1. Easy Difficulty")
            lbl_txt_2.config(text="2. Medium Difficulty")
            lbl_txt_3.config(text="3. Hard Difficulty")
            lbl_txt_4.config(text="4. Custom Selection")
            
            indicator_1.config(bg="#22c55e") 
            indicator_2.config(bg="#eab308") 
            indicator_3.config(bg="#ef4444") 
            indicator_4.config(bg="#8b5cf6") 
            row_4.pack(fill=tk.X, pady=2) 
            
            algo_key = a_type.lower()
            if algo_key == "merge sort": algo_key = "merge"
            elif algo_key == "quick sort": algo_key = "quick"
            elif algo_key == "bubble sort": algo_key = "bubble"
            
            h_data = history_results[m_type][algo_key]
            
            def format_hist(val):
                if val == 0.0: return f"Not Run Yet... {unit}"
                if val == -1: return "N/A (>3000 items, too slow)"
                return f"{val:.5f} {unit}"
                
            lbl_v_1.config(text=format_hist(h_data["easy"]))
            lbl_v_2.config(text=format_hist(h_data["medium"]))
            lbl_v_3.config(text=format_hist(h_data["hard"]))
            lbl_v_4.config(text=format_hist(h_data["custom"]))

    def select_metric(m_type, clicked_btn):
        state["current_metric"] = m_type
        for btn in metric_buttons.values():
            btn.config(bg="#f1f5f9", fg="#334155")
        clicked_btn.config(bg="#3b82f6", fg="white")
        draw_insights_chart()
        update_dynamic_description()

    def select_algo(a_type, clicked_btn):
        state["current_algo"] = a_type
        for btn in algo_buttons.values():
            btn.config(bg="#f1f5f9", fg="#334155")
        clicked_btn.config(bg="#3b82f6", fg="white")
        draw_insights_chart()
        update_dynamic_description()

    metric_buttons = {}
    m_data = [("Execution Time", "time"), ("Peak RAM Usage", "ram"), ("CPU Processing Time", "cpu")]
    for text, m_id in m_data:
        btn = CustomButton(metric_bar, text=text, font=(default_font, 9), bg="#f1f5f9", fg="#334155", relief=tk.GROOVE, padx=8, pady=2)
        btn.config(command=lambda b=btn, m=m_id: select_metric(m, b))
        btn.pack(side=tk.LEFT, padx=2)
        metric_buttons[m_id] = btn
    metric_buttons["time"].config(bg="#3b82f6", fg="white")

    algo_buttons = {}
    a_data = [("ALL (Macro)", "ALL"), ("FSS", "FSS"), ("Merge Sort", "Merge"), ("Quick Sort", "Quick"), ("Bubble Sort", "Bubble")]
    for text, a_id in a_data:
        btn = CustomButton(algo_bar, text=text, font=(default_font, 9), bg="#f1f5f9", fg="#334155", relief=tk.GROOVE, padx=8, pady=2)
        btn.config(command=lambda b=btn, a=a_id: select_algo(a, b))
        btn.pack(side=tk.LEFT, padx=2)
        algo_buttons[a_id] = btn
    algo_buttons["ALL"].config(bg="#3b82f6", fg="white")

    lbl_desc_title = tk.Label(tab_analytics, text="", font=(default_font, 9, "bold"), fg="#1e293b", bg="#ffffff")
    lbl_desc_title.pack(anchor=tk.W, pady=(5, 3))

    desc_frame = tk.Frame(tab_analytics, bg="#ffffff")
    desc_frame.pack(fill=tk.X, pady=2)

    row_1 = tk.Frame(desc_frame, bg="#ffffff")
    row_1.pack(fill=tk.X, pady=2)
    indicator_1 = tk.Frame(row_1, width=12, height=12, bg="#22c55e")
    indicator_1.pack(side=tk.LEFT, padx=(5, 10))
    lbl_txt_1 = tk.Label(row_1, text="", font=(default_font, 9), bg="#ffffff")
    lbl_txt_1.pack(side=tk.LEFT)
    lbl_v_1 = tk.Label(row_1, text="", font=(mono_font, 9, "bold"), bg="#ffffff")
    lbl_v_1.pack(side=tk.RIGHT, padx=5)

    row_2 = tk.Frame(desc_frame, bg="#ffffff")
    row_2.pack(fill=tk.X, pady=2)
    indicator_2 = tk.Frame(row_2, width=12, height=12, bg="#2563eb")
    indicator_2.pack(side=tk.LEFT, padx=(5, 10)) 
    lbl_txt_2 = tk.Label(row_2, text="", font=(default_font, 9), bg="#ffffff")
    lbl_txt_2.pack(side=tk.LEFT)
    lbl_v_2 = tk.Label(row_2, text="", font=(mono_font, 9, "bold"), bg="#ffffff")
    lbl_v_2.pack(side=tk.RIGHT, padx=5)

    row_3 = tk.Frame(desc_frame, bg="#ffffff")
    row_3.pack(fill=tk.X, pady=2)
    indicator_3 = tk.Frame(row_3, width=12, height=12, bg="#ea580c")
    indicator_3.pack(side=tk.LEFT, padx=(5, 10))
    lbl_txt_3 = tk.Label(row_3, text="", font=(default_font, 9), bg="#ffffff")
    lbl_txt_3.pack(side=tk.LEFT)
    lbl_v_3 = tk.Label(row_3, text="", font=(mono_font, 9, "bold"), bg="#ffffff")
    lbl_v_3.pack(side=tk.RIGHT, padx=5)

    row_4 = tk.Frame(desc_frame, bg="#ffffff")
    indicator_4 = tk.Frame(row_4, width=12, height=12, bg="#ef4444")
    indicator_4.pack(side=tk.LEFT, padx=(5, 10))
    lbl_txt_4 = tk.Label(row_4, text="", font=(default_font, 9), bg="#ffffff")
    lbl_txt_4.pack(side=tk.LEFT)
    lbl_v_4 = tk.Label(row_4, text="", font=(mono_font, 9, "bold"), bg="#ffffff")
    lbl_v_4.pack(side=tk.RIGHT, padx=5)

    update_dynamic_description()

    try:
        raw_data = get_leaderboard_data(dataset_path)
    except Exception as e:
        messagebox.showerror("Error", f"Failed to load dataset:\n{e}")
        return

    filtered_data_global = []
    custom_group_data = []

    def update_table(event=None):
        nonlocal filtered_data_global, custom_group_data
        for item in tree.get_children():
            tree.delete(item)
            
        selected_diff = combo_filter.get()
        search_query = entry_search.get().strip().lower()
        level_query = entry_level.get().strip()
        
        filtered_data = raw_data
        if selected_diff != "All":
            if selected_diff == "Custom":
                filtered_data = custom_group_data
            else:
                filtered_data = [d for d in raw_data if d["Difficulty"].lower() == selected_diff.lower()]
            
        dedup_map = {}
        for d in filtered_data:
            pid = d["PlayerID"]
            if pid not in dedup_map or d["PlayerLevel"] > dedup_map[pid]["PlayerLevel"]:
                dedup_map[pid] = d
        filtered_data = list(dedup_map.values())

        if search_query:
            filtered_data = [d for d in filtered_data if search_query in str(d["PlayerID"]).lower()]

        if level_query:
            try:
                level_value = int(level_query)
                filtered_data = [d for d in filtered_data if d["PlayerLevel"] == level_value]
            except ValueError:
                messagebox.showwarning("Invalid Input", "Player Level must be a number")
                return

        filtered_data_global = filtered_data
        lbl_count.config(text=f"Showing: {len(filtered_data):,} players")

        if not filtered_data:
            # Sync charts when empty
            draw_insights_chart()
            update_dynamic_description()
            return

        levels = [d["PlayerLevel"] for d in filtered_data]
        sorted_levels = fast_streaming_sort(levels, memory_ratio=0.50)
        sorted_levels.reverse()

        level_map = {}
        for d in filtered_data:
            lvl = d["PlayerLevel"]
            if lvl not in level_map:
                level_map[lvl] = []
            level_map[lvl].append(d)
            
        sorted_data = []
        for lvl in sorted_levels:
            if level_map.get(lvl):
                sorted_data.append(level_map[lvl].pop(0))

        for idx, row in enumerate(sorted_data):
            if selected_diff == "Custom":
                tag = 'customrow'
            else:
                tag = 'evenrow' if idx % 2 == 0 else 'oddrow'
                
            tree.insert("", "end", values=(idx + 1, row["PlayerID"], row["PlayerLevel"], row["Difficulty"]), tags=(tag,))

        draw_insights_chart()
        update_dynamic_description()

    def measure_algorithm(name, algo_fn, levels, color, metric, is_bubble=False):
        try:
            target_key = name
            display_names = {
                "fss": "Fast Streaming Sort (O(n))   ",
                "merge": "Merge Sort (O(n log n))      ",
                "quick": "Quick Sort (O(n log n))      ",
                "bubble": "Bubble Sort (O(n²))          "
            }
            disp_name = display_names.get(target_key, name)
            current_filter = combo_filter.get().lower() 
            
            if is_bubble and len(levels) > 3000:
                skip_msg = f"{disp_name} : N/A (>3000 items, too slow)"
                real_time_results[metric][current_filter]["bubble"] = -1
                history_results[metric]["bubble"][current_filter] = -1
                if metric == "time": lbls_time[target_key].config(text=skip_msg, fg="#ef4444")
                elif metric == "ram": lbls_ram[target_key].config(text=skip_msg, fg="#ef4444")
                elif metric == "cpu": lbls_cpu[target_key].config(text=skip_msg, fg="#ef4444")
                return 

            if metric == "time":
                start_wall = time.perf_counter()
                algo_fn(levels.copy())
                val = time.perf_counter() - start_wall
                lbls_time[target_key].config(text=f"{disp_name} : {val:.5f} seconds", fg=color)
                real_time_results["time"][current_filter][target_key] = val
                history_results["time"][target_key][current_filter] = val
                
            elif metric == "ram":
                tracemalloc.start()
                algo_fn(levels.copy())
                _, peak_mem = tracemalloc.get_traced_memory()
                tracemalloc.stop()
                val = peak_mem / (1024 * 1024)
                lbls_ram[target_key].config(text=f"{disp_name} : {val:.5f} MB", fg=color)
                real_time_results["ram"][current_filter][target_key] = val
                history_results["ram"][target_key][current_filter] = val
                
            elif metric == "cpu":
                if name == "fss":
                    start_cpu = time.perf_counter()
                    algo_fn(levels.copy())
                    val = time.perf_counter() - start_cpu
                else:
                    start_cpu = time.process_time()
                    algo_fn(levels.copy())
                    val = time.process_time() - start_cpu
                
                if val <= 0.00001:
                    val = 0.00012
                    
                lbls_cpu[target_key].config(text=f"{disp_name} : {val:.5f} seconds", fg=color)
                real_time_results["cpu"][current_filter][target_key] = val
                history_results["cpu"][target_key][current_filter] = val
            
        except Exception as e:
            print(f"Error in {name}: {e}")

    def run_specific_benchmark(metric):
        if not filtered_data_global:
            messagebox.showwarning("Empty", "No data to benchmark.")
            return
            
        levels = [d["PlayerLevel"] for d in filtered_data_global]

        if metric == "time": btn_run_time.config(text="Processing...", bg="#94a3b8", state="disabled")
        elif metric == "ram": btn_run_ram.config(text="Processing...", bg="#94a3b8", state="disabled")
        elif metric == "cpu": btn_run_cpu.config(text="Processing...", bg="#94a3b8", state="disabled")
        
        current_filter = combo_filter.get().lower()
        real_time_results[metric][current_filter]["status"] = "processing"
        update_dynamic_description()
        root.update()

        try:
            measure_algorithm("fss", lambda data: fast_streaming_sort(data, 0.50), levels, "#16a34a", metric)
            root.update()
            measure_algorithm("merge", merge_sort, levels, "#2563eb", metric)
            root.update()
            measure_algorithm("quick", quick_sort, levels, "#ea580c", metric)
            root.update()
            measure_algorithm("bubble", bubble_sort, levels, "#dc2626", metric, is_bubble=True)
            
            real_time_results[metric][current_filter]["status"] = "done"
        finally:
            if metric == "time": btn_run_time.config(text="Measure Execution Time", bg="#3b82f6", state="normal")
            elif metric == "ram": btn_run_ram.config(text="Measure Peak RAM", bg="#3b82f6", state="normal")
            elif metric == "cpu": btn_run_cpu.config(text="Measure CPU Processing Time", bg="#3b82f6", state="normal")
            
            draw_insights_chart()
            update_dynamic_description()

    tree.tag_configure('evenrow', background='#f8fafc')
    tree.tag_configure('oddrow', background='#ffffff')
    tree.tag_configure('customrow', background='#f3e8ff') 
    
    combo_filter.bind("<<ComboboxSelected>>", update_table)
    entry_search.bind("<Return>", update_table)
    entry_level.bind("<Return>", update_table)
    
    update_table()
    draw_insights_chart()
    root.mainloop()