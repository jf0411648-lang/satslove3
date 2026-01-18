import tkinter as tk
from tkinter import messagebox, simpledialog
import random
import requests
import webbrowser
import re

# =============================
# CONFIG
# =============================

STRIPE_PREMIUM = "https://buy.stripe.com/5kQ3cwdeScE3g6HciYgrS03"
STRIPE_VIP = "https://buy.stripe.com/14A3cw5Mq47xbQr5UAgrS02"

API_WITHDRAW = "http://127.0.0.1:8000/withdraw"
MIN_WITHDRAW_SATS = 200_000

REWARDS = {
    "FREE": 1500,
    "PREMIUM": 5000,
    "VIP": 10000
}

BG = "#0f172a"
CARD = "#020617"
BTN = "#6366f1"
TXT = "#e5e7eb"
SOFT = "#94a3b8"

# =============================
# ESTADO
# =============================

user = {
    "plan": "FREE",
    "sats": 0
}

TIPS = {
    "PAREJA": [
        "Escuchar sin juzgar también es amar.",
        "Hablar desde el respeto evita heridas.",
        "No todo desacuerdo es una pelea."
    ],
    "ESTUDIO": [
        "Estudia 25 minutos y descansa 5.",
        "Explicar lo aprendido refuerza la memoria.",
        "La constancia supera la motivación."
    ]
}

IA_RESPUESTAS = [
    "Gracias por confiar en mí.",
    "Lo que sientes es válido.",
    "Aquí puedes desahogarte con calma."
]

# =============================
# FUNCIONES
# =============================

def ganar_tip(categoria):
    reward = REWARDS[user["plan"]]
    user["sats"] += reward
    sats_label.config(text=f"{user['sats']} SATS")

    tip = random.choice(TIPS[categoria])
    chat.insert(tk.END, f"\n💡 {categoria}:\n{tip}\n")

def upgrade(plan):
    if plan == "PREMIUM":
        webbrowser.open(STRIPE_PREMIUM)
    elif plan == "VIP":
        webbrowser.open(STRIPE_VIP)

    if messagebox.askyesno("Confirmar", "¿Ya completaste el pago?"):
        user["plan"] = plan
        plan_label.config(text=f"Plan: {plan}")
        messagebox.showinfo("Activado", f"Plan {plan} activo")

def retirar():
    if user["sats"] < MIN_WITHDRAW_SATS:
        messagebox.showerror("Error", "No alcanzas el mínimo")
        return

    metodo = messagebox.askquestion(
        "Retiro",
        "Sí = Lightning ⚡\nNo = Wallet BTC"
    )

    if metodo == "yes":
        invoice = simpledialog.askstring("Lightning", "Pega invoice")
        if not invoice:
            return
        r = requests.post(API_WITHDRAW, json={
            "invoice": invoice,
            "amount": user["sats"]
        })
        if r.status_code == 200:
            user["sats"] = 0
            sats_label.config(text="0 SATS")
            messagebox.showinfo("Éxito", "Pago enviado")
    else:
        wallet = simpledialog.askstring("BTC Wallet", "Pega tu wallet BTC")
        if not wallet or not re.match(r"^(bc1|1|3)", wallet):
            messagebox.showerror("Error", "Wallet inválida")
            return
        with open("btc_withdrawals.txt", "a") as f:
            f.write(f"{user['sats']} SATS -> {wallet}\n")
        user["sats"] = 0
        sats_label.config(text="0 SATS")
        messagebox.showinfo("Registrado", "Retiro registrado")

def hablar_ia():
    msg = ia_input.get().strip()
    if not msg:
        return
    chat.insert(tk.END, f"\n🧑 Tú:\n{msg}\n")
    ia_input.delete(0, tk.END)
    chat.insert(tk.END, f"🤍 IA:\n{random.choice(IA_RESPUESTAS)}\n")

# =============================
# UI
# =============================

root = tk.Tk()
root.title("SatsLove")
root.geometry("520x740")
root.configure(bg=BG)

tk.Label(root, text="SatsLove 💜", font=("Segoe UI", 26, "bold"), bg=BG, fg=TXT).pack(pady=10)

plan_label = tk.Label(root, text="Plan: FREE", bg=BG, fg=SOFT)
plan_label.pack()

wallet_frame = tk.Frame(root, bg=CARD)
wallet_frame.pack(padx=20, pady=10, fill="x")

sats_label = tk.Label(wallet_frame, text="0 SATS", font=("Segoe UI", 18, "bold"), bg=CARD, fg=TXT)
sats_label.pack(pady=5)

tk.Button(wallet_frame, text="Retirar SATS", command=retirar, bg=BTN, fg="white").pack(pady=5)

chat = tk.Text(root, height=15, bg=CARD, fg=TXT, wrap="word")
chat.pack(padx=20, pady=10, fill="both")
chat.insert(tk.END, "🤍 IA:\nAquí puedes desahogarte.\n")

ia_frame = tk.Frame(root, bg=BG)
ia_frame.pack(fill="x", padx=20)

ia_input = tk.Entry(ia_frame, bg=CARD, fg=TXT)
ia_input.pack(side="left", fill="x", expand=True)

tk.Button(ia_frame, text="Enviar", command=hablar_ia, bg=BTN, fg="white").pack(side="right")

tk.Button(root, text="💜 Tip Pareja", command=lambda: ganar_tip("PAREJA"), bg="#22c55e", fg="white").pack(pady=5)
tk.Button(root, text="📚 Tip Estudio", command=lambda: ganar_tip("ESTUDIO"), bg="#22c55e", fg="white").pack(pady=5)

tk.Button(root, text="🚀 PREMIUM", command=lambda: upgrade("PREMIUM"), bg="#f59e0b", fg="black").pack(pady=5)
tk.Button(root, text="👑 VIP", command=lambda: upgrade("VIP"), bg="#f43f5e", fg="white").pack(pady=5)

root.mainloop()

