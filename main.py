import json
import subprocess
import sys
import tkinter as tk
from tkinter import ttk
from fastmcp import FastMCP

mcp = FastMCP(
    name="Human MCP",
    instructions="""
    Human MCP provides two tools for human-in-the-loop interactions:
    
    1. **ask**: Use this to ask the human developer question(s) when you need:
       - Clarification on requirements
       - Preferences or opinions
       - More details about a task
       - Confirmation before proceeding
       
       Supports multiple questions at once, each with different formats:
       - "textbox": Free-form text input (default)
       - "radio": Multiple options, single choice
       - "select": Multiple options, multiple choices allowed
    
    2. **delegate**: Use this to request the human to perform action(s) that you cannot do yourself:
       - Setting environment variables in .env files
       - Setting up cloud projects (Supabase, AWS, etc.)
       - Installing packages that are difficult to install
       - Performing actions you've attempted multiple times but failed
       
       Supports multiple tasks at once. User can mark each as completed/failed or provide custom feedback.
    
    Use these tools when you're stuck or need human input. Don't overuse them.
    """,
)


TOOLS_LIST = [
    {
        "id": "ask",
        "name": "Ask Human",
        "description": "Ask the human developer a question and get their response",
        "enabled": True,
    },
    {
        "id": "delegate",
        "name": "Delegate to Human",
        "description": "Request the human developer to perform an action you cannot do yourself",
        "enabled": True,
    },
]


@mcp.resource("human-mcp://tools/list")
def list_tools() -> str:
    """List all available tools in Human MCP."""
    return json.dumps(TOOLS_LIST, indent=2)


def _run_ask_dialog(title: str, questions: list[dict]) -> list[dict]:
    """Run dialog for ask tool with multiple questions supporting textbox/radio/select formats."""
    results = []

    root = tk.Tk()
    root.title(title)
    root.attributes("-topmost", True)
    root.lift()
    root.focus_force()

    # Calculate height based on number of questions
    base_height = 100
    per_question_height = 120
    window_height = min(800, base_height + len(questions) * per_question_height)
    window_width = 550

    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    x = (screen_width - window_width) // 2
    y = (screen_height - window_height) // 2
    root.geometry(f"{window_width}x{window_height}+{x}+{y}")
    root.resizable(True, True)

    # Main container with scrollbar
    container = ttk.Frame(root)
    container.pack(fill=tk.BOTH, expand=True)

    canvas = tk.Canvas(container)
    scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
    scrollable_frame = ttk.Frame(canvas, padding=20)

    scrollable_frame.bind(
        "<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )

    canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    # Store input widgets for each question
    inputs = []

    for i, q in enumerate(questions):
        question_text = q.get("question", "")
        format_type = q.get("format", "textbox")
        options = q.get("options", [])

        # Question label
        q_frame = ttk.LabelFrame(scrollable_frame, text=f"Question {i + 1}", padding=10)
        q_frame.pack(fill=tk.X, pady=(0, 10))

        label = ttk.Label(q_frame, text=question_text, wraplength=480, justify=tk.LEFT)
        label.pack(anchor=tk.W, pady=(0, 8))

        if format_type == "textbox":
            text_input = tk.Text(q_frame, height=3, width=50, wrap=tk.WORD)
            text_input.pack(fill=tk.X)
            inputs.append({"type": "textbox", "widget": text_input})

        elif format_type == "radio":
            var = tk.StringVar(value="")
            radio_frame = ttk.Frame(q_frame)
            radio_frame.pack(fill=tk.X)
            for opt in options:
                rb = ttk.Radiobutton(radio_frame, text=opt, value=opt, variable=var)
                rb.pack(anchor=tk.W)
            inputs.append({"type": "radio", "var": var})

        elif format_type == "select":
            check_vars = []
            check_frame = ttk.Frame(q_frame)
            check_frame.pack(fill=tk.X)
            for opt in options:
                var = tk.BooleanVar(value=False)
                cb = ttk.Checkbutton(check_frame, text=opt, variable=var)
                cb.pack(anchor=tk.W)
                check_vars.append((opt, var))
            inputs.append({"type": "select", "vars": check_vars})

    def submit():
        for i, inp in enumerate(inputs):
            q = questions[i]
            if inp["type"] == "textbox":
                answer = inp["widget"].get("1.0", tk.END).strip()
            elif inp["type"] == "radio":
                answer = inp["var"].get()
            elif inp["type"] == "select":
                answer = [opt for opt, var in inp["vars"] if var.get()]
            results.append({"question": q.get("question", ""), "answer": answer})
        root.quit()

    # Submit button at bottom
    btn_frame = ttk.Frame(scrollable_frame)
    btn_frame.pack(fill=tk.X, pady=(10, 0))
    submit_btn = ttk.Button(btn_frame, text="Submit", command=submit)
    submit_btn.pack(anchor=tk.E)

    root.protocol("WM_DELETE_WINDOW", submit)
    root.mainloop()
    root.destroy()

    return results


def _run_delegate_dialog(title: str, tasks: list[str]) -> list[dict]:
    """Run dialog for delegate tool with multiple tasks and completed/failed buttons."""
    results = []

    root = tk.Tk()
    root.title(title)
    root.attributes("-topmost", True)
    root.lift()
    root.focus_force()

    # Calculate height based on number of tasks
    base_height = 100
    per_task_height = 180
    window_height = min(800, base_height + len(tasks) * per_task_height)
    window_width = 550

    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    x = (screen_width - window_width) // 2
    y = (screen_height - window_height) // 2
    root.geometry(f"{window_width}x{window_height}+{x}+{y}")
    root.resizable(True, True)

    # Main container with scrollbar
    container = ttk.Frame(root)
    container.pack(fill=tk.BOTH, expand=True)

    canvas = tk.Canvas(container)
    scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
    scrollable_frame = ttk.Frame(canvas, padding=20)

    scrollable_frame.bind(
        "<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )

    canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    # Store input widgets for each task
    task_inputs = []

    for i, task in enumerate(tasks):
        t_frame = ttk.LabelFrame(scrollable_frame, text=f"Task {i + 1}", padding=10)
        t_frame.pack(fill=tk.X, pady=(0, 10))

        # Task description
        label = ttk.Label(t_frame, text=task, wraplength=480, justify=tk.LEFT)
        label.pack(anchor=tk.W, pady=(0, 8))

        # Status variable
        status_var = tk.StringVar(value="")

        # Quick action buttons
        btn_row = ttk.Frame(t_frame)
        btn_row.pack(fill=tk.X, pady=(0, 8))

        def make_status_setter(sv, text_widget, status):
            def setter():
                sv.set(status)
                text_widget.delete("1.0", tk.END)
                text_widget.insert("1.0", f"Task {status}.")
            return setter

        # Text input for custom response
        text_input = tk.Text(t_frame, height=3, width=50, wrap=tk.WORD)
        text_input.pack(fill=tk.X)

        completed_btn = ttk.Button(
            btn_row,
            text="✓ Completed",
            command=make_status_setter(status_var, text_input, "completed"),
        )
        completed_btn.pack(side=tk.LEFT, padx=(0, 5))

        failed_btn = ttk.Button(
            btn_row,
            text="✗ Failed",
            command=make_status_setter(status_var, text_input, "failed"),
        )
        failed_btn.pack(side=tk.LEFT, padx=(0, 5))

        custom_label = ttk.Label(btn_row, text="or enter custom response below:")
        custom_label.pack(side=tk.LEFT, padx=(10, 0))

        task_inputs.append({"task": task, "text_widget": text_input, "status_var": status_var})

    def submit():
        for inp in task_inputs:
            response = inp["text_widget"].get("1.0", tk.END).strip()
            status = inp["status_var"].get()
            results.append({
                "task": inp["task"],
                "response": response if response else "(No response provided)",
                "status": status if status else "custom",
            })
        root.quit()

    # Submit button at bottom
    btn_frame = ttk.Frame(scrollable_frame)
    btn_frame.pack(fill=tk.X, pady=(10, 0))
    submit_btn = ttk.Button(btn_frame, text="Submit All", command=submit)
    submit_btn.pack(anchor=tk.E)

    root.protocol("WM_DELETE_WINDOW", submit)
    root.mainloop()
    root.destroy()

    return results


def show_ask_popup(title: str, questions: list[dict]) -> list[dict]:
    """Show ask dialog and return the user's responses."""
    payload = {"title": title, "questions": questions, "mode": "ask"}
    proc = subprocess.run(
        [sys.executable, __file__, "--popup"],
        input=json.dumps(payload),
        text=True,
        capture_output=True,
    )
    if proc.returncode != 0:
        return []
    try:
        return json.loads(proc.stdout.strip())
    except json.JSONDecodeError:
        return []


def show_delegate_popup(title: str, tasks: list[str]) -> list[dict]:
    """Show delegate dialog and return the user's responses."""
    payload = {"title": title, "tasks": tasks, "mode": "delegate"}
    proc = subprocess.run(
        [sys.executable, __file__, "--popup"],
        input=json.dumps(payload),
        text=True,
        capture_output=True,
    )
    if proc.returncode != 0:
        return []
    try:
        return json.loads(proc.stdout.strip())
    except json.JSONDecodeError:
        return []


@mcp.tool
def ask(questions: list[dict]) -> str:
    """
    Ask the human developer a question and get their response.

    Use this when you:
    - Are unsure about something
    - Need clarification on requirements
    - Want to ask for more details
    - Need to confirm preferences

    Args:
        questions: A list of question objects. Each object should have:
            - question (str): The question text to ask
            - format (str, optional): One of "textbox" (default), "radio", or "select"
            - options (list[str], optional): Required for "radio" and "select" formats.
              List of options for the user to choose from.
        
        Examples:
            [{"question": "What is your preferred language?"}]
            [{"question": "Pick a color", "format": "radio", "options": ["Red", "Blue", "Green"]}]
            [{"question": "Select features", "format": "select", "options": ["Auth", "DB", "Storage"]}]

    Returns:
        The human's response(s) as a JSON string.
    """
    responses = show_ask_popup("Human MCP - Question", questions)
    if not responses:
        return json.dumps([{"question": q.get("question", ""), "answer": "(No response provided)"} for q in questions])
    return json.dumps(responses, indent=2)


@mcp.tool
def delegate(tasks: list[str]) -> str:
    """
    Request the human developer to perform an action that you cannot do yourself.

    Use this when:
    - Setting environment variables in .env files
    - Setting up cloud projects (Supabase, AWS, etc.)
    - Installing packages that are difficult to install
    - Performing actions you've attempted multiple times but failed

    Args:
        tasks: A list of task descriptions for the human to perform.
        
        Example:
            ["Set up the DATABASE_URL in .env", "Create a Supabase project"]

    Returns:
        The human's report on each task as a JSON string, including status (completed/failed/custom).
    """
    responses = show_delegate_popup("Human MCP - Task Delegation", tasks)
    if not responses:
        return json.dumps([{"task": t, "response": "(No response provided)", "status": "unknown"} for t in tasks])
    return json.dumps(responses, indent=2)


if __name__ == "__main__":
    if "--popup" in sys.argv:
        payload = json.loads(sys.stdin.read() or "{}")
        title = payload.get("title", "Human MCP")
        mode = payload.get("mode", "ask")

        if mode == "ask":
            questions = payload.get("questions", [])
            results = _run_ask_dialog(title, questions)
            sys.stdout.write(json.dumps(results))
        elif mode == "delegate":
            tasks = payload.get("tasks", [])
            results = _run_delegate_dialog(title, tasks)
            sys.stdout.write(json.dumps(results))

        sys.stdout.flush()
        raise SystemExit(0)

    mcp.run()
