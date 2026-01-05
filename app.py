from flask import Flask, render_template, request, redirect, url_for
import json
import os
import datetime

app = Flask(__name__)
FILENAME = "bank_data.json"

# ==========================================
# 1. THE LOGIC (Same Class, slightly adapted)
# ==========================================
class BankAccount:
    def __init__(self, name, balance=0, history=None):
        self.name = name
        self.balance = balance
        self.transaction_history = history if history else []

    def deposit(self, amount):
        if amount > 0:
            self.balance += amount
            self._add_transaction(f"Deposited ${amount}")
            return True, "Deposit Successful!"
        return False, "Amount must be positive."

    def withdraw(self, amount):
        if amount > self.balance:
            return False, "Insufficient funds!"
        elif amount <= 0:
            return False, "Amount must be positive."
        else:
            self.balance -= amount
            self._add_transaction(f"Withdrew ${amount}")
            return True, "Withdrawal Successful!"

    def _add_transaction(self, message):
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.transaction_history.append(f"[{timestamp}] {message}")

    def to_dict(self):
        return {
            "name": self.name,
            "balance": self.balance,
            "history": self.transaction_history
        }

# ==========================================
# 2. HELPER FUNCTIONS (Save/Load)
# ==========================================
def save_account(account):
    with open(FILENAME, 'w') as file:
        json.dump(account.to_dict(), file)

def load_account():
    if not os.path.exists(FILENAME):
        return None
    try:
        with open(FILENAME, 'r') as file:
            data = json.load(file)
            return BankAccount(data["name"], data["balance"], data["history"])
    except:
        return None

# ==========================================
# 3. THE FLASK ROUTES (The Web Connections)
# ==========================================
@app.route('/')
def home():
    """Shows the login page."""
    return render_template('index.html')

@app.route('/login', methods=['POST'])
def login():
    """Handles creating or loading an account."""
    username = request.form['username']
    
    # Try to load existing, or create new
    account = load_account()
    
    # If no account exists, or names don't match, create a new one (Simplified logic)
    if not account or account.name != username:
        account = BankAccount(username)
        save_account(account)
    
    return redirect(url_for('dashboard'))

@app.route('/dashboard')
def dashboard():
    """Shows the main banking interface."""
    account = load_account()
    if not account:
        return redirect(url_for('home'))
    
    return render_template('dashboard.html', 
                           name=account.name, 
                           balance=account.balance, 
                           history=account.transaction_history)

@app.route('/action', methods=['POST'])
def action():
    """Handles Deposit and Withdraw buttons."""
    account = load_account()
    amount = float(request.form['amount'])
    action_type = request.form['action'] # 'deposit' or 'withdraw'

    if action_type == 'deposit':
        account.deposit(amount)
    elif action_type == 'withdraw':
        account.withdraw(amount)
    
    save_account(account)
    return redirect(url_for('dashboard'))

if __name__ == '__main__':
    app.run(debug=True)

