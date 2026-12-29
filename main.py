import tkinter as tk
from tkinter import scrolledtext, messagebox
import re
import time
import threading
import os
import sys

# Suspicious keywords with individual weights
SUSPICIOUS_WORDS = {
    "urgent": 10,
    "verify": 10,
    "password": 15,
    "click here": 15,
    "bank": 10,
    "login": 10,
    "immediately": 10,
    "suspended": 15,
    "account": 8,
    "confirm": 8,
    "security": 8,
    "winner": 20,
    "free": 10,
    "credit card": 15,
    "limited time": 15,
    "bitcoin": 12,
    "payment": 10,
    "reset password": 20,
    "dear customer": 15,
    "act now": 15,
}

# Colors
BG = "#0d0d0d"
CARD = "#1a1a2e"
ACCENT = "#00fff7"
RED = "#ff4444"
GREEN = "#00ff88"
YELLOW = "#ffcc00"
WHITE = "#ffffff"
GRAY = "#888888"

def count_urls(text):
    return re.findall(r'https?://[^\s]+', text)

def caps_ratio(text):
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return 0
    return sum(1 for c in letters if c.isupper()) / len(letters)

def analyze_email(email):
    email_lower = email.lower()
    risk_score = 0
    detected = []

    for word, weight in SUSPICIOUS_WORDS.items():
        count = email_lower.count(word)
        if count > 0:
            score = weight + (count - 1) * (weight // 2)
            risk_score += score
            detected.append((word, count))

    exclamations = email.count("!")
    if exclamations >= 3:
        risk_score += min(exclamations * 3, 20)

    ratio = caps_ratio(email)
    if ratio > 0.6:
        risk_score += 20
    elif ratio > 0.4:
        risk_score += 10

    urls = count_urls(email)
    if urls:
        risk_score += len(urls) * 10

    risk_score = min(risk_score, 100)
    return risk_score, detected, urls

def get_threat_level(score):
    if score >= 80:
        return "CRITICAL", RED
    elif score >= 50:
        return "HIGH", YELLOW
    elif score >= 25:
        return "MEDIUM", ACCENT
    else:
        return "LOW", GREEN

def play_alert(score):
    if os.name == 'nt':  
        import winsound
        if score >= 80:
            for _ in range(3):
                winsound.Beep(1000, 400)
                time.sleep(0.2)
        elif score >= 50:
            winsound.Beep(600, 500)
    else:  # Mac
        if score >= 80:
            os.system("say -r 180 -v Bruce 'Mr Lado, WARNING! WARNING! Critical phishing threat detected! Do not click any links! Do not share your password!'")
        elif score >= 50:
            os.system("say -v Bruce 'Caution. Suspicious email detected.Mr Lado, please verify the sender.'")

class PhishingScanner:
    def __init__(self, root):
        self.root = root
        self.root.title("CYBER AI THREAT SCANNER")
        self.root.geometry("800x700")
        self.root.configure(bg=BG)
        self.root.resizable(False, False)
        self.build_ui()

    def build_ui(self):
        # Title
        title_frame = tk.Frame(self.root, bg=BG)
        title_frame.pack(pady=20)

        tk.Label(
            title_frame,
            text="⚡ CYBER AI THREAT SCANNER",
            font=("Courier", 20, "bold"),
            fg=ACCENT,
            bg=BG
        ).pack()

        tk.Label(
            title_frame,
            text="Phishing Email Detection System",
            font=("Courier", 10),
            fg=GRAY,
            bg=BG
        ).pack()

        # Input
        input_frame = tk.Frame(self.root, bg=CARD, padx=15, pady=15)
        input_frame.pack(padx=20, fill="x")

        tk.Label(
            input_frame,
            text="PASTE EMAIL TEXT:",
            font=("Courier", 10, "bold"),
            fg=ACCENT,
            bg=CARD
        ).pack(anchor="w")

        self.email_input = scrolledtext.ScrolledText(
            input_frame,
            height=8,
            font=("Courier", 10),
            bg="#111122",
            fg=WHITE,
            insertbackground=ACCENT,
            relief="flat",
            padx=10,
            pady=10
        )
        self.email_input.pack(fill="x", pady=8)

        # Buttons
        btn_frame = tk.Frame(self.root, bg=BG)
        btn_frame.pack(pady=10)

        tk.Button(
            btn_frame,
            text="  🔍  SCAN EMAIL  ",
            font=("Courier", 12, "bold"),
            bg=ACCENT,
            fg=BG,
            relief="flat",
            cursor="hand2",
            command=self.start_scan,
            padx=10,
            pady=8
        ).pack(side="left", padx=5)

        tk.Button(
            btn_frame,
            text="  🗑  CLEAR  ",
            font=("Courier", 12, "bold"),
            bg=CARD,
            fg=GRAY,
            relief="flat",
            cursor="hand2",
            command=self.clear_all,
            padx=10,
            pady=8
        ).pack(side="left", padx=5)

        # Progress bar
        progress_frame = tk.Frame(self.root, bg=BG)
        progress_frame.pack(padx=20, fill="x")

        self.progress_label = tk.Label(
            progress_frame,
            text="",
            font=("Courier", 9),
            fg=GRAY,
            bg=BG
        )
        self.progress_label.pack(anchor="w")

        self.progress_bar_bg = tk.Frame(progress_frame, bg=CARD, height=8)
        self.progress_bar_bg.pack(fill="x", pady=2)

        self.progress_bar = tk.Frame(self.progress_bar_bg, bg=ACCENT, height=8, width=0)
        self.progress_bar.place(x=0, y=0, relheight=1)

        # Results
        result_frame = tk.Frame(self.root, bg=CARD, padx=15, pady=15)
        result_frame.pack(padx=20, pady=10, fill="both", expand=True)

        tk.Label(
            result_frame,
            text="SCAN RESULTS:",
            font=("Courier", 10, "bold"),
            fg=ACCENT,
            bg=CARD
        ).pack(anchor="w")

        self.result_box = scrolledtext.ScrolledText(
            result_frame,
            height=12,
            font=("Courier", 10),
            bg="#111122",
            fg=WHITE,
            relief="flat",
            padx=10,
            pady=10,
            state="disabled"
        )
        self.result_box.pack(fill="both", expand=True, pady=8)

        # Tags for colors
        self.result_box.tag_config("red", foreground=RED)
        self.result_box.tag_config("green", foreground=GREEN)
        self.result_box.tag_config("yellow", foreground=YELLOW)
        self.result_box.tag_config("cyan", foreground=ACCENT)
        self.result_box.tag_config("gray", foreground=GRAY)
        self.result_box.tag_config("white", foreground=WHITE)
        self.result_box.tag_config("bold_red", foreground=RED, font=("Courier", 12, "bold"))
        self.result_box.tag_config("bold_green", foreground=GREEN, font=("Courier", 12, "bold"))

    def write_result(self, text, tag="white"):
        self.result_box.config(state="normal")
        self.result_box.insert("end", text, tag)
        self.result_box.config(state="disabled")
        self.result_box.see("end")

    def clear_results(self):
        self.result_box.config(state="normal")
        self.result_box.delete("1.0", "end")
        self.result_box.config(state="disabled")

    def clear_all(self):
        self.email_input.delete("1.0", "end")
        self.clear_results()
        self.progress_label.config(text="")
        self.progress_bar.config(width=0)

    def animate_progress(self, score, color):
        bar_width = self.progress_bar_bg.winfo_width()
        target = int((score / 100) * bar_width)
        self.progress_bar.config(bg=color)

        def step(current):
            if current <= target:
                self.progress_bar.place(x=0, y=0, relheight=1, width=current)
                self.root.after(8, lambda: step(current + 3))

        step(0)

    def start_scan(self):
        email = self.email_input.get("1.0", "end").strip()
        if not email:
            messagebox.showwarning("Empty Input", "Please paste an email to scan.")
            return
        threading.Thread(target=self.run_scan, args=(email,), daemon=True).start()

    def run_scan(self, email):
        self.clear_results()
        self.progress_bar.config(width=0)

        messages = [
            "Initializing scanner...",
            "Checking keywords...",
            "Analyzing patterns...",
            "Calculating risk score..."
        ]
        for msg in messages:
            self.progress_label.config(text=msg)
            time.sleep(0.4)

        score, detected, urls = analyze_email(email)
        threat_level, color_name = get_threat_level(score)

        tag_map = {RED: "red", GREEN: "green", YELLOW: "yellow", ACCENT: "cyan"}
        score_tag = tag_map.get(color_name, "white")

        self.progress_label.config(text=f"Scan complete — Risk Score: {score}%")
        self.animate_progress(score, color_name)

        # Text-to-speech / sound alert
        threading.Thread(target=play_alert, args=(score,), daemon=True).start()

        self.write_result("=" * 44 + "\n", "gray")

        if score >= 50:
            self.write_result("⚠️  PHISHING EMAIL DETECTED\n\n", "bold_red")
        else:
            self.write_result("✅  EMAIL APPEARS SAFE\n\n", "bold_green")

        self.write_result("Threat Level : ", "gray")
        self.write_result(f"{threat_level}\n", score_tag)

        self.write_result("Risk Score   : ", "gray")
        self.write_result(f"{score}%\n", score_tag)

        if detected:
            self.write_result("\nDetected suspicious patterns:\n", "cyan")
            for word, count in detected:
                freq = f" (x{count})" if count > 1 else ""
                self.write_result(f"  - {word}{freq}\n", "yellow")

        if urls:
            self.write_result(f"\nSuspicious URLs ({len(urls)}):\n", "cyan")
            for url in urls:
                self.write_result(f"  - {url}\n", "red")

        self.write_result("\nRecommendation:\n", "cyan")
        if score >= 80:
            self.write_result("  ⛔ DO NOT click links or share personal information.\n", "red")
        elif score >= 50:
            self.write_result("  ⚠️  Treat with caution. Verify the sender independently.\n", "yellow")
        else:
            self.write_result("  ✅ No major threats detected. Stay cautious.\n", "green")

        self.write_result("=" * 44 + "\n", "gray")

# --- Main ---
root = tk.Tk()
app = PhishingScanner(root)
root.mainloop()