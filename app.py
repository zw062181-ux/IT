import platform
import subprocess
import threading
import tkinter as tk
from tkinter import messagebox, scrolledtext


class ITAssistantApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("IT Assistant - Windows")
        self.root.geometry("900x620")

        if platform.system() != "Windows":
            messagebox.showwarning(
                "Unsupported OS",
                "This tool is designed for Windows. Some commands may not work on this OS.",
            )

        self._build_ui()

    def _build_ui(self) -> None:
        header = tk.Label(
            self.root,
            text="IT Assistant for Windows",
            font=("Segoe UI", 18, "bold"),
            pady=10,
        )
        header.pack()

        controls = tk.Frame(self.root)
        controls.pack(fill="x", padx=10)

        tk.Button(controls, text="IP Config", width=16, command=lambda: self.run_command("ipconfig /all")).grid(row=0, column=0, padx=5, pady=5)
        tk.Button(controls, text="Ping 8.8.8.8", width=16, command=lambda: self.run_command("ping 8.8.8.8 -n 4")).grid(row=0, column=1, padx=5, pady=5)
        tk.Button(controls, text="Flush DNS", width=16, command=lambda: self.run_command("ipconfig /flushdns")).grid(row=0, column=2, padx=5, pady=5)
        tk.Button(controls, text="Network Reset", width=16, command=self.network_reset).grid(row=0, column=3, padx=5, pady=5)
        tk.Button(controls, text="Task List", width=16, command=lambda: self.run_command("tasklist")).grid(row=1, column=0, padx=5, pady=5)
        tk.Button(controls, text="System Info", width=16, command=lambda: self.run_command("systeminfo")).grid(row=1, column=1, padx=5, pady=5)
        tk.Button(controls, text="Open Device Manager", width=16, command=lambda: self.run_command("devmgmt.msc", shell=True)).grid(row=1, column=2, padx=5, pady=5)
        tk.Button(controls, text="Open Services", width=16, command=lambda: self.run_command("services.msc", shell=True)).grid(row=1, column=3, padx=5, pady=5)

        ticket_frame = tk.LabelFrame(self.root, text="Quick Ticket Note", padx=8, pady=8)
        ticket_frame.pack(fill="x", padx=10, pady=10)

        tk.Label(ticket_frame, text="User/Device:").grid(row=0, column=0, sticky="w")
        tk.Label(ticket_frame, text="Issue:").grid(row=1, column=0, sticky="w")
        tk.Label(ticket_frame, text="Action Taken:").grid(row=2, column=0, sticky="w")

        self.user_entry = tk.Entry(ticket_frame, width=70)
        self.issue_entry = tk.Entry(ticket_frame, width=70)
        self.action_entry = tk.Entry(ticket_frame, width=70)

        self.user_entry.grid(row=0, column=1, padx=5, pady=4)
        self.issue_entry.grid(row=1, column=1, padx=5, pady=4)
        self.action_entry.grid(row=2, column=1, padx=5, pady=4)

        tk.Button(ticket_frame, text="Generate Note", command=self.generate_note).grid(row=3, column=1, sticky="e", pady=6)

        self.output = scrolledtext.ScrolledText(self.root, wrap=tk.WORD, font=("Consolas", 10))
        self.output.pack(fill="both", expand=True, padx=10, pady=10)
        self.output.insert(tk.END, "Ready. Click a task button to run a command.\n")

    def append_output(self, text: str) -> None:
        self.output.insert(tk.END, text + "\n")
        self.output.see(tk.END)

    def run_command(self, cmd: str, shell: bool = False) -> None:
        self.append_output(f"\n>>> {cmd}")

        def worker() -> None:
            try:
                completed = subprocess.run(
                    cmd,
                    shell=True if shell else False,
                    text=True,
                    capture_output=True,
                    check=False,
                ) if shell else subprocess.run(
                    cmd.split(),
                    text=True,
                    capture_output=True,
                    check=False,
                )

                if completed.stdout:
                    self.append_output(completed.stdout.strip())
                if completed.stderr:
                    self.append_output("[stderr] " + completed.stderr.strip())

                self.append_output(f"[exit code] {completed.returncode}")
            except Exception as exc:
                self.append_output(f"[error] {exc}")

        threading.Thread(target=worker, daemon=True).start()

    def network_reset(self) -> None:
        commands = [
            "ipconfig /release",
            "ipconfig /renew",
            "netsh winsock reset",
            "netsh int ip reset",
        ]

        for cmd in commands:
            self.run_command(cmd)

        self.append_output("Network reset commands executed. You may need to restart the machine.")

    def generate_note(self) -> None:
        user_device = self.user_entry.get().strip() or "N/A"
        issue = self.issue_entry.get().strip() or "N/A"
        action = self.action_entry.get().strip() or "N/A"

        note = (
            "\n--- Ticket Note ---\n"
            f"User/Device: {user_device}\n"
            f"Issue: {issue}\n"
            f"Action Taken: {action}\n"
            "Status: Pending user confirmation\n"
            "-------------------\n"
        )
        self.append_output(note)


def main() -> None:
    root = tk.Tk()
    app = ITAssistantApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
