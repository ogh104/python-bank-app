import pickle
import os
import logging

# Setup logging format and level
logging.basicConfig(
    level=logging.INFO,
    format='[%(levelname)s] %(message)s'
)

DATA_FILE = "bank_data.pkl"  # File to save/load data

class Account:

    def __init__(self, acc_number, balance=0):

        self.acc_number = acc_number
        self.balance = balance

    def credit(self, amount):

        self.balance += amount
        logging.info(f"Credited {amount}. New balance: {self.balance}")

    def debit(self, amount):

        if self.balance >= amount:
            self.balance -= amount
            logging.info(f"Debited {amount}. New balance: {self.balance}")
        else:
            logging.error("Insufficient balance.")

    def check_balance(self):

        return self.balance

    def get_details(self):
        # Return account info
        return {
            "Account Number": self.acc_number,
            "Balance": self.balance,
            "Type": self.__class__.__name__
        }

class CreditAccount(Account):

    def debit(self, amount):

        # Credit accounts allow overdraft (no check)
        self.balance -= amount
        logging.info(f"Debited {amount}. New balance: {self.balance}")

class DebitAccount(Account):

    pass  # Same behavior as base Account

class HybridAccount(Account):
    
    def __init__(self, acc_number, debit_balance=0, credit_limit=1000):
        
        super().__init__(acc_number)
        self.debit_balance = debit_balance
        self.credit_balance = credit_limit

    def credit(self, amount):
        # Repay credit first, then add to debit balance

        if self.credit_balance < 1000:
            used_credit = 1000 - self.credit_balance
            repay = min(used_credit, amount)
            self.credit_balance += repay
            amount -= repay
        self.debit_balance += amount
        logging.info(f"Credited amount. Debit: {self.debit_balance}, Credit: {self.credit_balance}")

    def debit(self, amount):
        # Use debit balance first, then credit if needed

        if self.debit_balance >= amount:
            self.debit_balance -= amount
        elif self.debit_balance + self.credit_balance >= amount:
            remainder = amount - self.debit_balance
            self.debit_balance = 0
            self.credit_balance -= remainder
        else:
            logging.error("Insufficient funds.")
            return
        logging.info(f"Debited {amount}. Debit: {self.debit_balance}, Credit: {self.credit_balance}")

    def check_balance(self):
        # Return both balances

        return f"Debit: {self.debit_balance}, Credit: {self.credit_balance}"

    def get_details(self):
        # Return detailed info for hybrid account

        return {
            "Account Number": self.acc_number,
            "Debit Balance": self.debit_balance,
            "Credit Balance": self.credit_balance,
            "Type": self.__class__.__name__
        }

class Customer:

    def __init__(self, customer_number, name):
        self.customer_number = customer_number
        self.name = name
        self.accounts = []  # List of accounts

    def add_account(self, account):

        self.accounts.append(account)

    def get_all_accounts(self):

        return [acc.get_details() for acc in self.accounts]

    def get_details(self):

        # Return customer info with accounts
        return {
            "Customer Number": self.customer_number,
            "Name": self.name,
            "Accounts": self.get_all_accounts()
        }

class BankSystem:

    def __init__(self):
        self.customers = self.load_data()  # Load saved customers

    def load_data(self):

        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "rb") as f:
                    data = pickle.load(f)
                    logging.info("Data loaded successfully.")
                    return data
            except (EOFError, pickle.UnpicklingError):
                logging.warning("Data file empty or corrupted. Starting fresh.")
        return {}  # Return empty if no data

    def save_data(self):

        try:
            with open(DATA_FILE, "wb") as f:
                pickle.dump(self.customers, f)
            logging.info("Data saved successfully.")
        except Exception as e:
            logging.error(f"Failed to save data: {e}")

    def create_customer(self, cust_number, name):

        if cust_number in self.customers:
            logging.error("Customer already exists.")
            return
        self.customers[cust_number] = Customer(cust_number, name)
        self.save_data()
        logging.info("Customer created.")

    def add_account(self, cust_number, acc_type, acc_number):

        customer = self.customers.get(cust_number)
        if not customer:
            logging.error("Customer not found.")
            return
        # Create account based on type
        if acc_type == "credit":
            acc = CreditAccount(acc_number)
        elif acc_type == "debit":
            acc = DebitAccount(acc_number)
        elif acc_type == "hybrid":
            acc = HybridAccount(acc_number)
        else:
            logging.error("Invalid account type.")
            return
        customer.add_account(acc)
        self.save_data()
        logging.info("Account added.")

    def find_by_customer(self, cust_number):

        cust = self.customers.get(cust_number)
        if cust:
            logging.info(f"Customer details: {cust.get_details()}")
        else:
            logging.error("Customer not found.")

    def find_by_account(self, acc_number):

        for customer in self.customers.values():
            for acc in customer.accounts:
                if acc.acc_number == acc_number:
                    logging.info(f"Account found. Customer details: {customer.get_details()}")
                    return
        logging.error("Account not found.")

    def perform_transaction(self, acc_number, action, amount=0):

        for customer in self.customers.values():
            for acc in customer.accounts:
                if acc.acc_number == acc_number:
                    if action == "credit":
                        acc.credit(amount)
                    elif action == "debit":
                        acc.debit(amount)
                    elif action == "check":
                        logging.info(f"Balance: {acc.check_balance()}")
                    self.save_data()
                    return
        logging.error("Account not found.")

# --- Test Cases ---
def run_tests():

    bank = BankSystem()

    logging.info("\n[TEST] Creating customers...")
    bank.create_customer("C001", "Alice")
    bank.create_customer("C002", "Bob")

    logging.info("\n[TEST] Adding accounts...")
    bank.add_account("C001", "debit", "A100")
    bank.add_account("C001", "hybrid", "A101")
    bank.add_account("C002", "credit", "A200")

    logging.info("\n[TEST] Performing transactions...")
    bank.perform_transaction("A100", "credit", 500)
    bank.perform_transaction("A100", "debit", 200)
    bank.perform_transaction("A101", "debit", 200)  # Uses credit
    bank.perform_transaction("A101", "credit", 300) # Repays credit
    bank.perform_transaction("A200", "debit", 150)  # Credit balance

    logging.info("\n[TEST] Search customer...")
    bank.find_by_customer("C001")

    logging.info("\n[TEST] Search by account...")
    bank.find_by_account("A200")

def main_menu():

    bank = BankSystem()

    while True:
        print("\n====== BANK SYSTEM MENU ======")
        print("1. Create Customer")
        print("2. Add Account")
        print("3. Credit Money")
        print("4. Debit Money")
        print("5. Check Balance")
        print("6. Search Customer by Customer Number")
        print("7. Search Customer by Account Number")
        print("8. Exit")
        choice = input("Select an option (1-8): ")

        if choice == "1":
            cust_num = input("Enter customer number: ").strip()
            name = input("Enter name: ").strip()
            bank.create_customer(cust_num, name)

        elif choice == "2":
            cust_num = input("Enter customer number: ").strip()
            acc_type = input("Enter account type (credit/debit/hybrid): ").strip().lower()
            acc_num = input("Enter new account number: ").strip()
            bank.add_account(cust_num, acc_type, acc_num)

        elif choice == "3":
            acc_num = input("Enter account number: ").strip()
            try:
                amount = float(input("Enter amount to credit: "))
            except ValueError:
                logging.error("Invalid amount entered.")
                continue
            bank.perform_transaction(acc_num, "credit", amount)

        elif choice == "4":
            acc_num = input("Enter account number: ").strip()
            try:
                amount = float(input("Enter amount to debit: "))
            except ValueError:
                logging.error("Invalid amount entered.")
                continue
            bank.perform_transaction(acc_num, "debit", amount)

        elif choice == "5":
            acc_num = input("Enter account number: ").strip()
            bank.perform_transaction(acc_num, "check")

        elif choice == "6":
            cust_num = input("Enter customer number: ").strip()
            bank.find_by_customer(cust_num)

        elif choice == "7":
            acc_num = input("Enter account number: ").strip()
            bank.find_by_account(acc_num)

        elif choice == "8":
            print("Exiting... Goodbye!")
            break

        else:
            logging.error("Invalid option. Please try again.")

if __name__ == "__main__":
    
    mode = input("Enter 'menu' to start the app or 'test' to run test cases: ").strip().lower()
    if mode == "test":
        run_tests()
    else:
        main_menu()
