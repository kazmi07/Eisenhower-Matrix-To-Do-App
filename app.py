import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime

# ==================== EISENHOWER MATRIX TODO APP ====================

class ModernButton(tk.Button):
    """Custom modern button with hover effects"""
    def __init__(self, parent, text, command, bg_color, hover_color, icon="", **kwargs):
        self.default_bg = bg_color
        self.hover_bg = hover_color
        self.icon = icon
        
        super().__init__(
            parent,
            text=f"{icon} {text}" if icon else text,
            command=command,
            bg=bg_color,
            fg="white",
            font=("Segoe UI", 9, "bold"),
            relief=tk.FLAT,
            cursor="hand2",
            padx=12,
            pady=6,
            bd=0,
            **kwargs
        )
        
        # Bind hover events
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)
        
    def on_enter(self, e):
        self.config(bg=self.hover_bg)
        
    def on_leave(self, e):
        self.config(bg=self.default_bg)


class EisenhowerTodoApp:
    """Todo List App using Eisenhower Matrix (4 Quadrants)"""
    
    DATA_FILE = "eisenhower_todo.json"
    
    def __init__(self, root):
        self.root = root
        self.root.title("Eisenhower Matrix Todo List")
        self.root.geometry("1300x750")
        self.root.configure(bg="#f5f6fa")
        self.root.minsize(1000, 600)
        
        # Data structure for 4 quadrants
        self.tasks = {
            "urgent_important": [],      # Do First
            "not_urgent_important": [],  # Schedule
            "urgent_not_important": [],  # Delegate
            "not_urgent_not_important": []  # Eliminate
        }
        
        # Configure styles
        self.setup_styles()
        
        # Create UI first
        self.create_widgets()
        
        # Then load data (after UI is created)
        self.load_data()
        
    def setup_styles(self):
        """Setup custom styles and colors"""
        self.colors = {
            "bg": "#f5f6fa",
            "header": "#2c3e50",
            "text": "#2c3e50",
            "success": "#27ae60",
            "success_hover": "#2ecc71",
            "danger": "#e74c3c",
            "danger_hover": "#c0392b",
            "warning": "#f39c12",
            "warning_hover": "#e67e22",
            "info": "#3498db",
            "info_hover": "#2980b9",
            "quadrant_red": "#e74c3c",
            "quadrant_blue": "#3498db",
            "quadrant_orange": "#f39c12",
            "quadrant_gray": "#95a5a6"
        }
        
    def save_data_auto(self, action_message="Data saved"):
        """Auto-save data and update status"""
        try:
            with open(self.DATA_FILE, 'w') as f:
                json.dump(self.tasks, f, indent=2)
            self.update_status(f"{action_message} ✨ Auto-saved")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save data: {str(e)}")
    
    def create_widgets(self):
        """Create the main UI with 4 quadrants"""
        
        # Header with gradient effect
        header_frame = tk.Frame(self.root, bg=self.colors["header"], height=80)
        header_frame.pack(fill=tk.X, side=tk.TOP)
        header_frame.pack_propagate(False)
        
        # Title with icon
        title = tk.Label(header_frame, text="📊 Eisenhower Matrix Todo List", 
                        font=("Segoe UI", 20, "bold"), bg=self.colors["header"], fg="white")
        title.pack(pady=(15, 5))
        
        # Subtitle
        subtitle = tk.Label(header_frame, text="Prioritize tasks by urgency and importance", 
                           font=("Segoe UI", 9), bg=self.colors["header"], fg="#ecf0f1")
        subtitle.pack()
        
        # Main container for 4 quadrants - THIS WILL EXPAND TO FILL SPACE
        main_container = tk.Frame(self.root, bg=self.colors["bg"])
        main_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=(10, 15))
        
        # Configure grid: 2x2 with weight to expand
        main_container.grid_rowconfigure(0, weight=1)
        main_container.grid_rowconfigure(1, weight=1)
        main_container.grid_columnconfigure(0, weight=1)
        main_container.grid_columnconfigure(1, weight=1)
        
        # Create 4 quadrants with enhanced styling
        self.create_quadrant(
            main_container, 
            "🔥 URGENT & IMPORTANT", 
            "Do First - Do it now", 
            self.colors["quadrant_red"],
            "#c0392b",
            "urgent_important",
            0, 0,
            "🎯"
        )
        
        self.create_quadrant(
            main_container, 
            "📅 NOT URGENT & IMPORTANT", 
            "Schedule - Plan it", 
            self.colors["quadrant_blue"],
            "#2980b9",
            "not_urgent_important",
            0, 1,
            "📋"
        )
        
        self.create_quadrant(
            main_container, 
            "🤝 URGENT & NOT IMPORTANT", 
            "Delegate - Get help", 
            self.colors["quadrant_orange"],
            "#e67e22",
            "urgent_not_important",
            1, 0,
            "👥"
        )
        
        self.create_quadrant(
            main_container, 
            "🗑️ NOT URGENT & NOT IMPORTANT", 
            "Eliminate - Don't do", 
            self.colors["quadrant_gray"],
            "#7f8c8d",
            "not_urgent_not_important",
            1, 1,
            "❌"
        )
        
        # Bottom control panel
        control_panel = tk.Frame(self.root, bg="#ecf0f1", height=60)
        control_panel.pack(fill=tk.X, side=tk.BOTTOM)
        control_panel.pack_propagate(False)
        
        # Stats label
        self.stats_label = tk.Label(control_panel, text="📊 Total Tasks: 0", 
                                   font=("Segoe UI", 10, "bold"), bg="#ecf0f1", fg="#2c3e50")
        self.stats_label.pack(side=tk.LEFT, padx=20, pady=10)
        
        # Clear all button
        clear_all_btn = ModernButton(
            control_panel, "Clear All Tasks", self.clear_all_tasks,
            self.colors["danger"], self.colors["danger_hover"], "⚠️"
        )
        clear_all_btn.pack(side=tk.RIGHT, padx=20, pady=10)
        
        # Status bar
        self.status_bar = tk.Label(self.root, text="✅ Ready - Auto-save enabled", 
                                   bd=1, relief=tk.SUNKEN, anchor=tk.W, 
                                   bg="#ecf0f1", fg="#2c3e50", font=("Segoe UI", 9))
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def create_quadrant(self, parent, title, subtitle, color, hover_color, data_key, row, col, icon):
        """Create a single quadrant box with proper height distribution"""
        
        # Create a container frame for the entire quadrant that expands
        quadrant_container = tk.Frame(parent, bg=color)
        quadrant_container.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")
        quadrant_container.grid_rowconfigure(0, weight=1)  # The inner frame takes all space
        quadrant_container.grid_columnconfigure(0, weight=1)
        
        # Main quadrant frame with border - expands fully
        quadrant_frame = tk.Frame(quadrant_container, bg=color, bd=2, relief=tk.RAISED)
        quadrant_frame.grid(row=0, column=0, sticky="nsew")
        
        # Configure grid weights for proper height distribution
        # Row 0: Header (fixed height)
        # Row 1: Task list (takes all remaining space - THIS IS KEY)
        # Row 2: Button frame (fixed height)
        quadrant_frame.grid_rowconfigure(0, weight=0)  # Header - fixed
        quadrant_frame.grid_rowconfigure(1, weight=1)  # Task list - expands
        quadrant_frame.grid_rowconfigure(2, weight=0)  # Buttons - fixed
        quadrant_frame.grid_columnconfigure(0, weight=1)
        
        # Header (fixed height)
        header = tk.Frame(quadrant_frame, bg=color, height=75)
        header.grid(row=0, column=0, sticky="ew")
        header.grid_propagate(False)
        
        # Icon and title
        title_label = tk.Label(header, text=f"{icon} {title}", font=("Segoe UI", 12, "bold"), 
                              bg=color, fg="white")
        title_label.pack(pady=(8, 2))
        
        subtitle_label = tk.Label(header, text=subtitle, font=("Segoe UI", 8, "italic"), 
                                 bg=color, fg="white")
        subtitle_label.pack()
        
        # Task count badge
        self.task_count_label = tk.Label(header, text="0 tasks", font=("Segoe UI", 8, "bold"), 
                                        bg="white", fg=color, padx=6, pady=1)
        self.task_count_label.pack(pady=(4, 4))
        self.task_count_label.config(relief=tk.RAISED, bd=1)
        
        # Task list area - THIS WILL EXPAND TO TAKE ALL AVAILABLE HEIGHT
        list_container = tk.Frame(quadrant_frame, bg="white")
        list_container.grid(row=1, column=0, sticky="nsew", padx=5, pady=(5, 5))
        list_container.grid_rowconfigure(0, weight=1)
        list_container.grid_columnconfigure(0, weight=1)
        
        # Create canvas and scrollbar for scrolling tasks
        canvas = tk.Canvas(list_container, bg="white", highlightthickness=0)
        scrollbar = ttk.Scrollbar(list_container, orient=tk.VERTICAL, command=canvas.yview)
        
        # Frame inside canvas to hold tasks
        tasks_frame = tk.Frame(canvas, bg="white")
        tasks_frame.bind("<Configure>", lambda e, c=canvas: c.configure(scrollregion=c.bbox("all")))
        
        canvas.create_window((0, 0), window=tasks_frame, anchor="nw", width=canvas.winfo_reqwidth())
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")
        
        # Update canvas width when resized
        def update_canvas_width(event):
            canvas.itemconfig(1, width=event.width)
        
        canvas.bind("<Configure>", update_canvas_width)
        
        # Button frame (fixed height)
        button_frame = tk.Frame(quadrant_frame, bg=color, height=50)
        button_frame.grid(row=2, column=0, sticky="ew", pady=(0, 5))
        button_frame.grid_propagate(False)
        
        # Add Task button
        add_btn = ModernButton(
            button_frame, "Add Task", 
            lambda k=data_key: self.show_add_task_dialog(k),
            self.colors["success"], self.colors["success_hover"], "➕"
        )
        add_btn.pack(side=tk.LEFT, padx=8, pady=5, expand=True, fill=tk.X)
        
        # Clear Box button
        delete_all_btn = ModernButton(
            button_frame, "Clear Box", 
            lambda k=data_key: self.delete_all_tasks_in_box(k),
            self.colors["danger"], self.colors["danger_hover"], "🗑️"
        )
        delete_all_btn.pack(side=tk.RIGHT, padx=8, pady=5, expand=True, fill=tk.X)
        
        # Store references
        quadrant_data = {
            "frame": quadrant_frame,
            "tasks_frame": tasks_frame,
            "canvas": canvas,
            "color": color,
            "data_key": data_key,
            "task_count_label": self.task_count_label
        }
        
        # Store quadrant reference
        setattr(self, f"quadrant_{data_key}", quadrant_data)
        
        # Load tasks into this quadrant
        self.refresh_quadrant(data_key)
    
    def refresh_quadrant(self, data_key):
        """Refresh the display of a specific quadrant"""
        quadrant = getattr(self, f"quadrant_{data_key}")
        
        # Clear existing tasks
        for widget in quadrant["tasks_frame"].winfo_children():
            widget.destroy()
        
        # Update task count badge
        task_count = len(self.tasks[data_key])
        quadrant["task_count_label"].config(text=f"{task_count} task{'s' if task_count != 1 else ''}")
        
        # Update global stats
        total_tasks = sum(len(tasks) for tasks in self.tasks.values())
        if hasattr(self, 'stats_label'):
            self.stats_label.config(text=f"📊 Total Tasks: {total_tasks}")
        
        # Add each task with proper spacing
        for idx, task in enumerate(self.tasks[data_key]):
            # Task card
            task_frame = tk.Frame(quadrant["tasks_frame"], bg="white", relief=tk.RAISED, bd=1)
            task_frame.pack(fill=tk.X, padx=5, pady=3)
            
            # Inner frame for content
            inner_frame = tk.Frame(task_frame, bg="white")
            inner_frame.pack(fill=tk.X, padx=6, pady=5)
            
            # Checkbox for completion
            var = tk.BooleanVar(value=task.get("completed", False))
            chk = tk.Checkbutton(inner_frame, variable=var, bg="white",
                                command=lambda k=data_key, i=idx, v=var: self.toggle_complete(k, i, v),
                                font=("Segoe UI", 9))
            chk.pack(side=tk.LEFT, padx=3)
            
            # Task text
            text_color = "#888888" if task.get("completed", False) else "#2c3e50"
            font_style = ("Segoe UI", 9, "overstrike" if task.get("completed", False) else "normal")
            task_text = task.get("text", "")
            # Truncate long text
            if len(task_text) > 60:
                task_text = task_text[:57] + "..."
            
            task_label = tk.Label(inner_frame, text=task_text, font=font_style,
                                 bg="white", fg=text_color, anchor=tk.W, justify=tk.LEFT)
            task_label.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
            
            # Priority badge
            if "priority" in task:
                priority_icons = {"High": "🔴", "Medium": "🟡", "Low": "🟢"}
                priority_icon = priority_icons.get(task["priority"], "⚪")
                priority_badge = tk.Label(inner_frame, text=f"{priority_icon} {task['priority']}", 
                                         font=("Segoe UI", 7, "bold"), 
                                         bg="white", fg="#7f8c8d")
                priority_badge.pack(side=tk.RIGHT, padx=3)
            
            # Due date
            if "due_date" in task and task["due_date"]:
                date_label = tk.Label(inner_frame, text=f"📅 {task['due_date']}", 
                                     font=("Segoe UI", 7), bg="white", fg="#7f8c8d")
                date_label.pack(side=tk.RIGHT, padx=3)
            
            # Action buttons
            action_frame = tk.Frame(inner_frame, bg="white")
            action_frame.pack(side=tk.RIGHT, padx=3)
            
            # Edit button
            edit_btn = tk.Button(action_frame, text="✏️", font=("Segoe UI", 8),
                                bg="white", fg=self.colors["info"], bd=0,
                                command=lambda k=data_key, i=idx: self.edit_task(k, i),
                                cursor="hand2", padx=3)
            edit_btn.pack(side=tk.LEFT)
            
            # Delete button
            del_btn = tk.Button(action_frame, text="🗑️", font=("Segoe UI", 8),
                               bg="white", fg=self.colors["danger"], bd=0,
                               command=lambda k=data_key, i=idx: self.delete_task(k, i),
                               cursor="hand2", padx=3)
            del_btn.pack(side=tk.LEFT)
        
        # Update scroll region
        quadrant["canvas"].configure(scrollregion=quadrant["canvas"].bbox("all"))
    
    def delete_all_tasks_in_box(self, data_key):
        """Delete all tasks in a specific quadrant/box"""
        task_count = len(self.tasks[data_key])
        if task_count == 0:
            messagebox.showinfo("No Tasks", f"This box has no tasks to delete! 🎯")
            return
        
        quadrant_name = data_key.replace('_', ' ').title()
        result = messagebox.askyesno(
            "Confirm Delete", 
            f"⚠️ Delete ALL {task_count} task(s) in '{quadrant_name}' box?\n\nThis action cannot be undone!",
            icon='warning'
        )
        
        if result:
            self.tasks[data_key] = []
            self.refresh_quadrant(data_key)
            self.save_data_auto(f"Cleared {task_count} tasks from {quadrant_name}")
    
    def show_add_task_dialog(self, default_quadrant=None):
        """Show dialog to add a new task"""
        dialog = tk.Toplevel(self.root)
        dialog.title("✨ Add New Task")
        dialog.geometry("500x550")
        dialog.configure(bg="#f5f6fa")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Center the dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (500 // 2)
        y = (dialog.winfo_screenheight() // 2) - (550 // 2)
        dialog.geometry(f"+{x}+{y}")
        
        # Dialog header
        header = tk.Frame(dialog, bg=self.colors["header"], height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(header, text="➕ Create New Task", font=("Segoe UI", 16, "bold"),
                bg=self.colors["header"], fg="white").pack(pady=15)
        
        # Main content frame
        content = tk.Frame(dialog, bg="#f5f6fa")
        content.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)
        
        # Task text
        tk.Label(content, text="📝 Task Description:", font=("Segoe UI", 10, "bold"), 
                bg="#f5f6fa", anchor="w").pack(fill=tk.X, pady=(0,5))
        task_entry = tk.Text(content, height=4, width=50, font=("Segoe UI", 10),
                            relief=tk.SOLID, bd=1)
        task_entry.pack(fill=tk.X, pady=(0,15))
        
        # Priority
        tk.Label(content, text="⚡ Priority:", font=("Segoe UI", 10, "bold"), 
                bg="#f5f6fa", anchor="w").pack(fill=tk.X, pady=(0,5))
        priority_var = tk.StringVar(value="Medium")
        priority_frame = tk.Frame(content, bg="#f5f6fa")
        priority_frame.pack(fill=tk.X, pady=(0,15))
        
        for p, icon in [("High", "🔴"), ("Medium", "🟡"), ("Low", "🟢")]:
            rb = tk.Radiobutton(priority_frame, text=f"{icon} {p}", variable=priority_var, 
                               value=p, bg="#f5f6fa", font=("Segoe UI", 10))
            rb.pack(side=tk.LEFT, padx=15)
        
        # Due date
        tk.Label(content, text="📅 Due Date:", font=("Segoe UI", 10, "bold"), 
                bg="#f5f6fa", anchor="w").pack(fill=tk.X, pady=(0,5))
        date_entry = tk.Entry(content, font=("Segoe UI", 10), relief=tk.SOLID, bd=1)
        date_entry.pack(fill=tk.X, pady=(0,15))
        date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        
        # Quadrant selection
        tk.Label(content, text="🎯 Select Quadrant:", font=("Segoe UI", 10, "bold"), 
                bg="#f5f6fa", anchor="w").pack(fill=tk.X, pady=(0,5))
        quadrant_var = tk.StringVar(value=default_quadrant if default_quadrant else "urgent_important")
        
        quadrants_frame = tk.Frame(content, bg="#f5f6fa")
        quadrants_frame.pack(fill=tk.X, pady=(0,20))
        
        quadrants = [
            ("🔥 Urgent & Important (Do First)", "urgent_important"),
            ("📅 Not Urgent & Important (Schedule)", "not_urgent_important"),
            ("🤝 Urgent & Not Important (Delegate)", "urgent_not_important"),
            ("🗑️ Not Urgent & Not Important (Eliminate)", "not_urgent_not_important")
        ]
        
        for text, value in quadrants:
            rb = tk.Radiobutton(quadrants_frame, text=text, variable=quadrant_var, 
                               value=value, bg="#f5f6fa", anchor="w", font=("Segoe UI", 9))
            rb.pack(fill=tk.X, pady=3)
        
        # Buttons
        btn_frame = tk.Frame(content, bg="#f5f6fa")
        btn_frame.pack(fill=tk.X, pady=(10,0))
        
        def save_task():
            task_text = task_entry.get("1.0", tk.END).strip()
            if not task_text:
                messagebox.showwarning("Warning", "Please enter task description! 📝")
                return
            
            task = {
                "text": task_text,
                "priority": priority_var.get(),
                "due_date": date_entry.get().strip(),
                "completed": False,
                "created_at": datetime.now().isoformat()
            }
            
            quadrant = quadrant_var.get()
            self.tasks[quadrant].append(task)
            self.refresh_quadrant(quadrant)
            self.save_data_auto(f"Added task to {quadrant.replace('_', ' ').title()}")
            dialog.destroy()
        
        save_btn = ModernButton(btn_frame, "Save Task", save_task,
                               self.colors["success"], self.colors["success_hover"], "✅")
        save_btn.pack(side=tk.LEFT, padx=5, expand=True, fill=tk.X)
        
        cancel_btn = ModernButton(btn_frame, "Cancel", dialog.destroy,
                                 self.colors["danger"], self.colors["danger_hover"], "❌")
        cancel_btn.pack(side=tk.RIGHT, padx=5, expand=True, fill=tk.X)
    
    def edit_task(self, data_key, task_index):
        """Edit an existing task"""
        task = self.tasks[data_key][task_index]
        
        dialog = tk.Toplevel(self.root)
        dialog.title("✏️ Edit Task")
        dialog.geometry("500x550")
        dialog.configure(bg="#f5f6fa")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Center the dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (500 // 2)
        y = (dialog.winfo_screenheight() // 2) - (550 // 2)
        dialog.geometry(f"+{x}+{y}")
        
        # Dialog header
        header = tk.Frame(dialog, bg=self.colors["header"], height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(header, text="✏️ Edit Task", font=("Segoe UI", 16, "bold"),
                bg=self.colors["header"], fg="white").pack(pady=15)
        
        # Main content frame
        content = tk.Frame(dialog, bg="#f5f6fa")
        content.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)
        
        # Task text
        tk.Label(content, text="📝 Task Description:", font=("Segoe UI", 10, "bold"), 
                bg="#f5f6fa", anchor="w").pack(fill=tk.X, pady=(0,5))
        task_entry = tk.Text(content, height=4, width=50, font=("Segoe UI", 10),
                            relief=tk.SOLID, bd=1)
        task_entry.pack(fill=tk.X, pady=(0,15))
        task_entry.insert("1.0", task.get("text", ""))
        
        # Priority
        tk.Label(content, text="⚡ Priority:", font=("Segoe UI", 10, "bold"), 
                bg="#f5f6fa", anchor="w").pack(fill=tk.X, pady=(0,5))
        priority_var = tk.StringVar(value=task.get("priority", "Medium"))
        priority_frame = tk.Frame(content, bg="#f5f6fa")
        priority_frame.pack(fill=tk.X, pady=(0,15))
        
        for p, icon in [("High", "🔴"), ("Medium", "🟡"), ("Low", "🟢")]:
            rb = tk.Radiobutton(priority_frame, text=f"{icon} {p}", variable=priority_var, 
                               value=p, bg="#f5f6fa", font=("Segoe UI", 10))
            rb.pack(side=tk.LEFT, padx=15)
        
        # Due date
        tk.Label(content, text="📅 Due Date:", font=("Segoe UI", 10, "bold"), 
                bg="#f5f6fa", anchor="w").pack(fill=tk.X, pady=(0,5))
        date_entry = tk.Entry(content, font=("Segoe UI", 10), relief=tk.SOLID, bd=1)
        date_entry.pack(fill=tk.X, pady=(0,15))
        date_entry.insert(0, task.get("due_date", ""))
        
        # Quadrant display
        quadrant_name = data_key.replace('_', ' ').title()
        info_frame = tk.Frame(content, bg="#ecf0f1", relief=tk.SOLID, bd=1)
        info_frame.pack(fill=tk.X, pady=(10,20))
        tk.Label(info_frame, text=f"📌 Current Box: {quadrant_name}", 
                font=("Segoe UI", 10, "italic"), bg="#ecf0f1", fg="#2c3e50",
                padx=10, pady=8).pack()
        
        # Buttons
        btn_frame = tk.Frame(content, bg="#f5f6fa")
        btn_frame.pack(fill=tk.X, pady=(10,0))
        
        def update_task():
            task_text = task_entry.get("1.0", tk.END).strip()
            if not task_text:
                messagebox.showwarning("Warning", "Please enter task description! 📝")
                return
            
            self.tasks[data_key][task_index].update({
                "text": task_text,
                "priority": priority_var.get(),
                "due_date": date_entry.get().strip()
            })
            
            self.refresh_quadrant(data_key)
            self.save_data_auto("Task updated ✨")
            dialog.destroy()
        
        update_btn = ModernButton(btn_frame, "Update Task", update_task,
                                 self.colors["info"], self.colors["info_hover"], "💾")
        update_btn.pack(side=tk.LEFT, padx=5, expand=True, fill=tk.X)
        
        cancel_btn = ModernButton(btn_frame, "Cancel", dialog.destroy,
                                 self.colors["danger"], self.colors["danger_hover"], "❌")
        cancel_btn.pack(side=tk.RIGHT, padx=5, expand=True, fill=tk.X)
    
    def delete_task(self, data_key, task_index):
        """Delete a single task after confirmation"""
        task_text = self.tasks[data_key][task_index].get('text', '')[:50]
        result = messagebox.askyesno(
            "Confirm Delete", 
            f"🗑️ Delete task:\n\n\"{task_text}...\"",
            icon='warning'
        )
        
        if result:
            deleted = self.tasks[data_key].pop(task_index)
            self.refresh_quadrant(data_key)
            self.save_data_auto(f"Deleted: {deleted.get('text', '')[:30]}")
    
    def toggle_complete(self, data_key, task_index, var):
        """Toggle task completion status"""
        self.tasks[data_key][task_index]["completed"] = var.get()
        self.refresh_quadrant(data_key)
        status = "✅ Completed" if var.get() else "🔄 Marked incomplete"
        self.save_data_auto(status)
    
    def clear_all_tasks(self):
        """Clear all tasks from all boxes after confirmation"""
        total = sum(len(tasks) for tasks in self.tasks.values())
        if total == 0:
            messagebox.showinfo("No Tasks", "🎉 No tasks to clear! Everything is done!")
            return
            
        result = messagebox.askyesno(
            "Confirm Clear All", 
            f"⚠️⚠️⚠️ WARNING ⚠️⚠️⚠️\n\nThis will delete ALL {total} tasks from ALL boxes.\n\nThis action cannot be undone!\n\nAre you absolutely sure?",
            icon='warning'
        )
        
        if result:
            self.tasks = {
                "urgent_important": [],
                "not_urgent_important": [],
                "urgent_not_important": [],
                "not_urgent_not_important": []
            }
            for key in self.tasks.keys():
                self.refresh_quadrant(key)
            self.save_data_auto(f"Cleared all {total} tasks")
    
    def load_data(self):
        """Load tasks from JSON file"""
        if os.path.exists(self.DATA_FILE):
            try:
                with open(self.DATA_FILE, 'r') as f:
                    loaded = json.load(f)
                    for key in self.tasks.keys():
                        if key in loaded:
                            self.tasks[key] = loaded[key]
                    for key in self.tasks.keys():
                        self.refresh_quadrant(key)
                    total = sum(len(tasks) for tasks in self.tasks.values())
                    self.update_status(f"📂 Loaded {total} tasks from save file")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load data: {str(e)}")
        else:
            self.update_status("✨ No save file found. Starting fresh!")
    
    def update_status(self, message):
        """Update status bar message"""
        if hasattr(self, 'status_bar'):
            current_time = datetime.now().strftime('%H:%M:%S')
            self.status_bar.config(text=f"{message} - {current_time}")
            self.root.after(3000, lambda: self.status_bar.config(text="✅ Ready - Auto-save enabled"))


# ==================== MAIN APPLICATION ====================

def main():
    root = tk.Tk()
    app = EisenhowerTodoApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()