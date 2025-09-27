#!/usr/bin/env python3
"""
ChordMaster Simple GUI
A basic Tkinter GUI that actually works with the ChordMaster functionality.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import subprocess
import threading
import os
import sys
from pathlib import Path

class ChordMasterGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("ChordMaster - Simple GUI")
        self.root.geometry("800x600")

        # Create main frame
        self.main_frame = ttk.Frame(self.root, padding="10")
        self.main_frame.grid(row=0, column=0, sticky="nsew")

        # Configure grid
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        self.main_frame.columnconfigure(1, weight=1)
        self.main_frame.rowconfigure(5, weight=1)

        # Parameters
        self.create_parameter_controls()

        # Control buttons
        self.create_control_buttons()

        # Output area
        self.create_output_area()

        # Status bar
        self.status_var = tk.StringVar()
        self.status_var.set("Ready")
        self.status_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN)
        self.status_bar.grid(row=1, column=0, sticky="we")

    def create_parameter_controls(self):
        # Key selection
        ttk.Label(self.main_frame, text="Key:").grid(row=0, column=0, sticky="w", pady=5)
        self.key_var = tk.StringVar(value="C")
        key_combo = ttk.Combobox(self.main_frame, textvariable=self.key_var,
                                values=["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])
        key_combo.grid(row=0, column=1, sticky="we", pady=5)

        # Mode selection
        ttk.Label(self.main_frame, text="Mode:").grid(row=1, column=0, sticky="w", pady=5)
        self.mode_var = tk.StringVar(value="major")
        mode_combo = ttk.Combobox(self.main_frame, textvariable=self.mode_var,
                                 values=["major", "minor", "dorian", "phrygian", "lydian", "mixolydian", "locrian", "harmonic_minor"])
        mode_combo.grid(row=1, column=1, sticky="we", pady=5)

        # Length
        ttk.Label(self.main_frame, text="Length:").grid(row=2, column=0, sticky="w", pady=5)
        self.length_var = tk.IntVar(value=8)
        length_spin = ttk.Spinbox(self.main_frame, from_=4, to=32, textvariable=self.length_var)
        length_spin.grid(row=2, column=1, sticky="we", pady=5)

        # Complexity
        ttk.Label(self.main_frame, text="Complexity:").grid(row=3, column=0, sticky="w", pady=5)
        self.complexity_var = tk.IntVar(value=3)
        complexity_spin = ttk.Spinbox(self.main_frame, from_=1, to=5, textvariable=self.complexity_var)
        complexity_spin.grid(row=3, column=1, sticky="we", pady=5)

        # Randomness
        ttk.Label(self.main_frame, text="Randomness:").grid(row=4, column=0, sticky="w", pady=5)
        self.randomness_var = tk.DoubleVar(value=0.5)
        randomness_scale = ttk.Scale(self.main_frame, from_=0.0, to=1.0, variable=self.randomness_var, orient=tk.HORIZONTAL)
        randomness_scale.grid(row=4, column=1, sticky="we", pady=5)

        # Extensions checkbox
        self.extensions_var = tk.BooleanVar(value=False)
        extensions_check = ttk.Checkbutton(self.main_frame, text="Use chord extensions", variable=self.extensions_var)
        extensions_check.grid(row=5, column=0, columnspan=2, sticky="w", pady=5)

    def create_control_buttons(self):
        button_frame = ttk.Frame(self.main_frame)
        button_frame.grid(row=6, column=0, columnspan=2, pady=10)

        generate_btn = ttk.Button(button_frame, text="Generate Progression", command=self.generate_progression)
        generate_btn.pack(side=tk.LEFT, padx=5)

        clear_btn = ttk.Button(button_frame, text="Clear Output", command=self.clear_output)
        clear_btn.pack(side=tk.LEFT, padx=5)

    def create_output_area(self):
        ttk.Label(self.main_frame, text="Output:").grid(row=7, column=0, sticky="w", pady=5)

        self.output_text = scrolledtext.ScrolledText(self.main_frame, height=15, width=80)
        self.output_text.grid(row=8, column=0, columnspan=2, sticky="nsew", pady=5)

        # Make output read-only
        self.output_text.config(state=tk.DISABLED)

    def append_output(self, text):
        self.output_text.config(state=tk.NORMAL)
        self.output_text.insert(tk.END, text + "\n")
        self.output_text.see(tk.END)
        self.output_text.config(state=tk.DISABLED)

    def clear_output(self):
        self.output_text.config(state=tk.NORMAL)
        self.output_text.delete(1.0, tk.END)
        self.output_text.config(state=tk.DISABLED)

    def generate_progression(self):
        # Build command
        cmd = [
            sys.executable,
            "chord_progression_generator.py",
            "--key", self.key_var.get(),
            "--mode", self.mode_var.get(),
            "--length", str(self.length_var.get()),
            "--complexity", str(self.complexity_var.get()),
            "--randomness", str(self.randomness_var.get())
        ]

        if self.extensions_var.get():
            cmd.append("--use-extensions")

        self.status_var.set("Generating...")
        self.root.update()

        # Run in thread to avoid blocking GUI
        thread = threading.Thread(target=self.run_command, args=(cmd,))
        thread.daemon = True
        thread.start()

    def run_command(self, cmd):
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, cwd=os.getcwd())

            self.root.after(0, lambda: self.status_var.set("Ready"))

            if result.returncode == 0:
                self.root.after(0, lambda: self.append_output("SUCCESS:"))
                self.root.after(0, lambda: self.append_output(result.stdout))

                # Check for MIDI file creation
                lines = result.stdout.split('\n')
                for line in lines:
                    if line.startswith('MIDI file created:'):
                        midi_file = line.split(': ')[1]
                        self.root.after(0, lambda: self.append_output(f"MIDI file saved: {midi_file}"))
                        break
            else:
                self.root.after(0, lambda: self.append_output("ERROR:"))
                self.root.after(0, lambda: self.append_output(result.stderr))

        except Exception as e:
            self.root.after(0, lambda: self.status_var.set("Error"))
            self.root.after(0, lambda: self.append_output(f"Exception: {str(e)}"))

def main():
    root = tk.Tk()
    app = ChordMasterGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()