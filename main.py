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
    
    1. **ask**: Use this to ask the human developer a question when you need:
       - Clarification on requirements
       - Preferences or opinions
       - More details about a task
       - Confirmation before proceeding
    
    2. **delegate**: Use this to request the human to perform an action that you cannot do yourself:
       - Setting environment variables in .env files
       - Setting up cloud projects (Supabase, AWS, etc.)
       - Installing packages that are difficult to install
       - Performing actions you've attempted multiple times but failed
    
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


def _run_popup_dialog(title: str, prompt: str, placeholder: str = "") -> str:
    result = {"value": ""}

    root = tk.Tk()
    root.title(title)
    root.attributes("-topmost", True)
    root.lift()
    root.focus_force()

    window_width = 500
    window_height = 250
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    x = (screen_width - window_width) // 2
    y = (screen_height - window_height) // 2
    root.geometry(f"{window_width}x{window_height}+{x}+{y}")
    root.resizable(False, False)

    main_frame = ttk.Frame(root, padding=20)
    main_frame.pack(fill=tk.BOTH, expand=True)

    prompt_label = ttk.Label(
        main_frame,
        text=prompt,
        wraplength=460,
        justify=tk.LEFT,
    )
    prompt_label.pack(anchor=tk.W, pady=(0, 15))

    text_frame = ttk.Frame(main_frame)
    text_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))

    text_input = tk.Text(text_frame, height=5, width=50, wrap=tk.WORD)
    text_input.pack(fill=tk.BOTH, expand=True)
    text_input.focus_set()

    if placeholder:
        text_input.insert("1.0", placeholder)
        text_input.tag_add("placeholder", "1.0", tk.END)
        text_input.tag_config("placeholder", foreground="gray")

        def on_focus_in(event):
            if text_input.get("1.0", tk.END).strip() == placeholder:
                text_input.delete("1.0", tk.END)
                text_input.tag_remove("placeholder", "1.0", tk.END)

        text_input.bind("<FocusIn>", on_focus_in)

    def submit():
        result["value"] = text_input.get("1.0", tk.END).strip()
        root.quit()

    def on_enter(event):
        if event.state & 0x4:  # Ctrl key
            submit()

    text_input.bind("<Control-Return>", on_enter)

    submit_btn = ttk.Button(main_frame, text="Submit (Ctrl+Enter)", command=submit)
    submit_btn.pack(anchor=tk.E)

    root.protocol("WM_DELETE_WINDOW", submit)
    root.mainloop()
    root.destroy()

    return result["value"]


def show_popup(title: str, prompt: str, placeholder: str = "") -> str:
    """Show a minimalistic popup dialog and return the user's response."""
    payload = {"title": title, "prompt": prompt, "placeholder": placeholder}
    proc = subprocess.run(
        [sys.executable, __file__, "--popup"],
        input=json.dumps(payload),
        text=True,
        capture_output=True,
    )
    if proc.returncode != 0:
        return ""
    return proc.stdout.strip()


@mcp.tool
def ask(question: str) -> str:
    """
    Ask the human developer a question and get their response.
    
    Use this when you:
    - Are unsure about something
    - Need clarification on requirements
    - Want to ask for more details
    - Need to confirm preferences
    
    Args:
        question: The question to ask the human developer.
    
    Returns:
        The human's response to your question.
    """
    response = show_popup("Human MCP - Question", question)
    return response if response else "(No response provided)"


@mcp.tool
def delegate(task: str) -> str:
    """
    Request the human developer to perform an action that you cannot do yourself.
    
    Use this when:
    - Setting environment variables in .env files
    - Setting up cloud projects (Supabase, AWS, etc.)
    - Installing packages that are difficult to install
    - Performing actions you've attempted multiple times but failed
    
    Args:
        task: Description of what you need the human to do.
    
    Returns:
        The human's report on how well the task went.
    """
    prompt = f"The AI is requesting you to perform the following task:\n\n{task}\n\nPlease complete the task and describe the result:"
    response = show_popup("Human MCP - Task Delegation", prompt)
    return response if response else "(No response provided)"


if __name__ == "__main__":
    if "--popup" in sys.argv:
        payload = json.loads(sys.stdin.read() or "{}")
        title = payload.get("title", "Human MCP")
        prompt = payload.get("prompt", "")
        placeholder = payload.get("placeholder", "")
        sys.stdout.write(_run_popup_dialog(title, prompt, placeholder))
        sys.stdout.flush()
        raise SystemExit(0)

    mcp.run()
