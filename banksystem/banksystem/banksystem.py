import mysql.connector
import tkinter as tk
from tkinter import messagebox, ttk

# الألوان المستخدمة في التصميم
BG_LIGHT = '#F8F9FA'
CARD_WHITE = '#FFFFFF'
ACCENT_VIOLET = '#A29BFE'
ACCENT_BLUE = '#74B9FF'
ACCENT_GREEN = '#55E6C1'
ACCENT_RED = '#FF7675'
TEXT_DARK = '#2D3436'
TEXT_SOFT = '#636E72'

# --- Database Connection ---
def get_db_connection():
    try:
        return mysql.connector.connect(
            host="localhost",
            user="root",
            password="kb104731",
            database="bank_system"
        )
    except mysql.connector.Error as err:
        messagebox.showerror("Database Error", f"Ensure Server is Running\nError: {err}")
        return None

# --- Database Operations ---
def save_new_user(name, acc_num, initial_bal, window):
    if not name or not acc_num or not initial_bal:
        messagebox.showwarning("Warning", "Please fill all fields")
        return
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        try:
            query = "INSERT INTO customers (name, account_number, balance) VALUES (%s, %s, %s)"
            cursor.execute(query, (name, acc_num, initial_bal))
            conn.commit()
            messagebox.showinfo("Success", f"Account created for {name}")
            window.destroy()
        except mysql.connector.Error as err:
            messagebox.showerror("Error", f"Could not create account: {err}")
        finally:
            conn.close()

def update_balance_db(acc_num, amount_str, is_deposit, balance_var, text_var, window):
    if not amount_str.strip():
        messagebox.showwarning("Warning", "Enter amount first")
        return 
    try:
        amount = float(amount_str)
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            if is_deposit:
                query = "UPDATE customers SET balance = balance + %s WHERE account_number = %s"
                cursor.execute(query, (amount, acc_num))
            else:
                query = "UPDATE customers SET balance = balance - %s WHERE account_number = %s AND balance >= %s"
                cursor.execute(query, (amount, acc_num, amount))
            
            conn.commit()
            if cursor.rowcount > 0:
                new_val = balance_var.get() + amount if is_deposit else balance_var.get() - amount
                balance_var.set(new_val)
                text_var.set(f"${new_val:,.2f}")
                messagebox.showinfo("Success", "Transaction Completed")
                window.destroy()
            else:
                messagebox.showerror("Error", "Insufficient funds or Invalid Account")
            conn.close()
    except ValueError:
        messagebox.showerror("Error", "Enter numbers only")

def delete_account_db(acc_num, window, main_app):
    if messagebox.askyesno("Confirm", "Delete account permanently?"):
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            query = "DELETE FROM customers WHERE account_number = %s"
            cursor.execute(query, (acc_num,))
            conn.commit()
            conn.close()
            messagebox.showinfo("Deleted", "Account deleted successfully")
            window.destroy()
            main_app.deiconify()

# --- GUI Windows ---

def open_manage_window(acc_num, main_app, dash_window):
    mng_win = tk.Toplevel()
    mng_win.title("Manage Account")
    mng_win.geometry("400x450")
    mng_win.configure(bg=BG_LIGHT)

    tk.Button(mng_win, text="← Back", bg=BG_LIGHT, fg=TEXT_SOFT, bd=0, command=mng_win.destroy).pack(anchor='w', padx=20, pady=10)
    tk.Label(mng_win, text="ACCOUNT SETTINGS", font=("Segoe UI", 16, "bold"), bg=BG_LIGHT, fg=TEXT_DARK).pack(pady=20)

    tk.Button(mng_win, text="UPDATE INFO", bg=ACCENT_BLUE, fg=CARD_WHITE, font=("Segoe UI", 10, "bold"), 
              bd=0, command=lambda: messagebox.showinfo("Info", "Update logic ready")).pack(fill='x', padx=60, pady=10, ipady=10)
    
    tk.Button(mng_win, text="DELETE ACCOUNT", bg=ACCENT_RED, fg=CARD_WHITE, font=("Segoe UI", 10, "bold"), 
              bd=0, command=lambda: [delete_account_db(acc_num, mng_win, main_app), dash_window.destroy()]).pack(fill='x', padx=60, pady=10, ipady=10)

def open_dashboard(user_name, initial_balance, acc_num, main_app):
    dash = tk.Toplevel()
    dash.title("Dashboard")
    dash.geometry("450x750")
    dash.configure(bg=BG_LIGHT)

    balance_val = tk.DoubleVar(value=initial_balance)
    balance_txt = tk.StringVar(value=f"${initial_balance:,.2f}")

    tk.Button(dash, text="← Back", bg=BG_LIGHT, fg=ACCENT_VIOLET, bd=0, font=("Segoe UI", 10),
              command=lambda: [dash.destroy(), main_app.deiconify()]).pack(anchor='w', padx=20, pady=10)

    tk.Label(dash, text=f"Welcome, {user_name}", font=("Segoe UI", 18), bg=BG_LIGHT, fg=TEXT_DARK).pack(pady=20)
    
    card = tk.Frame(dash, bg=CARD_WHITE, padx=20, pady=25, highlightthickness=1, highlightbackground='#E1E4E8')
    card.pack(padx=40, fill='x')
    tk.Label(card, text="CURRENT BALANCE", font=("Segoe UI", 9, "bold"), bg=CARD_WHITE, fg=TEXT_SOFT).pack()
    tk.Label(card, textvariable=balance_txt, font=("Consolas", 26, "bold"), bg=CARD_WHITE, fg=ACCENT_VIOLET).pack(pady=10)

    tk.Button(dash, text="DEPOSIT FUNDS", bg=ACCENT_GREEN, fg=CARD_WHITE, font=("Segoe UI", 10, "bold"), bd=0,
              command=lambda: open_trans_win("DEPOSIT", ACCENT_GREEN, balance_val, balance_txt, acc_num, True)).pack(fill='x', padx=60, pady=15, ipady=12)

    tk.Button(dash, text="WITHDRAW CASH", bg=ACCENT_BLUE, fg=CARD_WHITE, font=("Segoe UI", 10, "bold"), bd=0,
              command=lambda: open_trans_win("WITHDRAW", ACCENT_BLUE, balance_val, balance_txt, acc_num, False)).pack(fill='x', padx=60, pady=5, ipady=12)

    tk.Button(dash, text="MANAGE ACCOUNT", bg=TEXT_SOFT, fg=CARD_WHITE, font=("Segoe UI", 10, "bold"), bd=0,
              command=lambda: open_manage_window(acc_num, main_app, dash)).pack(fill='x', padx=60, pady=15, ipady=12)

def open_trans_win(title, color, b_val, b_txt, acc, is_dep):
    tw = tk.Toplevel()
    tw.geometry("350x400")
    tw.configure(bg=BG_LIGHT)
    tk.Button(tw, text="← Back", bg=BG_LIGHT, fg=TEXT_SOFT, bd=0, command=tw.destroy).pack(anchor='w', padx=20, pady=10)
    
    tk.Label(tw, text=title, font=("Segoe UI", 14, "bold"), bg=BG_LIGHT, fg=color).pack(pady=10)
    ent = tk.Entry(tw, font=("Consolas", 18), justify='center', bd=1, relief="flat", highlightthickness=1)
    ent.pack(pady=20, padx=50, fill='x', ipady=10)
    tk.Button(tw, text="CONFIRM", bg=color, fg=CARD_WHITE, font=("Segoe UI", 11, "bold"), bd=0,
              command=lambda: update_balance_db(acc, ent.get(), is_dep, b_val, b_txt, tw)).pack(pady=25, padx=70, fill='x', ipady=10)

def open_signup_window(main_app):
    sign_win = tk.Toplevel()
    sign_win.title("Signup")
    sign_win.geometry("400x600")
    sign_win.configure(bg=BG_LIGHT)

    tk.Button(sign_win, text="← Back", bg=BG_LIGHT, fg=TEXT_SOFT, bd=0, command=sign_win.destroy).pack(anchor='w', padx=20, pady=10)
    tk.Label(sign_win, text="ADD NEW USER", font=("Segoe UI", 16, "bold"), bg=BG_LIGHT, fg=ACCENT_VIOLET).pack(pady=20)
    
    def create_field(lbl):
        tk.Label(sign_win, text=lbl, bg=BG_LIGHT, fg=TEXT_SOFT).pack()
        e = tk.Entry(sign_win, font=("Segoe UI", 12), justify='center')
        e.pack(pady=5, padx=50, fill='x', ipady=5)
        return e

    name_e = create_field("FULL NAME")
    acc_e = create_field("ACCOUNT NUMBER")
    bal_e = create_field("INITIAL BALANCE")

    tk.Button(sign_win, text="CREATE ACCOUNT", bg=ACCENT_GREEN, fg=CARD_WHITE, font=("Segoe UI", 11, "bold"), bd=0,
              command=lambda: save_new_user(name_e.get(), acc_e.get(), bal_e.get(), sign_win)).pack(pady=30, padx=60, fill='x', ipady=12)

# --- Main App Logic ---

def login_action(acc_entry):
    acc_num = acc_entry.get().strip()
    if not acc_num:
        messagebox.showwarning("Warning", "Please enter account number")
        return

    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        query = "SELECT name, balance FROM customers WHERE account_number = %s"
        cursor.execute(query, (acc_num,))
        result = cursor.fetchone()
        conn.close()

        if result:
            u_name = result[0]
            u_balance = float(result[1])
            app.withdraw()
            open_dashboard(u_name, u_balance, acc_num, app)
        else:
            messagebox.showerror("Error", "Account number not found")

# --- UI Setup ---
app = tk.Tk()
app.title("🪶 Premium Bank")
app.geometry("450x700")
app.configure(bg=BG_LIGHT)

tk.Label(app, text="🪶 Premium Bank", font=("Segoe UI", 26, "bold"), bg=BG_LIGHT, fg=ACCENT_VIOLET).pack(pady=(100, 50))

card = tk.Frame(app, bg=CARD_WHITE, padx=40, pady=40, highlightthickness=1, highlightbackground='#E1E4E8')
card.pack(padx=50, fill='x')

tk.Label(card, text="ACCOUNT NUMBER", bg=CARD_WHITE, fg=TEXT_SOFT).pack(anchor='w')
acc_input = tk.Entry(card, font=("Segoe UI", 12), bg=BG_LIGHT, bd=0)
acc_input.pack(fill='x', pady=(5, 20), ipady=8)

tk.Button(app, text="SIGN IN", bg=ACCENT_VIOLET, fg=CARD_WHITE, font=("Segoe UI", 12, "bold"), bd=0, 
          command=lambda: login_action(acc_input)).pack(pady=30, padx=80, fill='x', ipady=15)

tk.Button(app, text="Create New Account", bg=BG_LIGHT, fg=ACCENT_VIOLET, bd=0, 
          command=lambda: open_signup_window(app)).pack()

app.mainloop()