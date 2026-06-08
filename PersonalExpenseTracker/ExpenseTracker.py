import os

# --- Configuration & File Constants ---
EXPENSES_FILE = "expenses.txt"
BUDGET_FILE = "budget.txt"

# Global runtime list to store expense dictionaries in memory
expenses_list = []


# ==========================================
# 1. CORE FUNCTIONALITIES
# ==========================================

def load_all_expenses():
    """Loads all saved expenses from the CSV file into memory at startup."""
    global expenses_list
    expenses_list = []  # Reset list
    
    if not os.path.exists(EXPENSES_FILE):
        return

    with open(EXPENSES_FILE, "r") as f:
        for line in f:
            parts = line.strip().split(",")
            if len(parts) == 4:
                try:
                    expense_item = {
                        'date': parts[0],
                        'category': parts[1],
                        'amount': float(parts[2]),
                        'description': parts[3]
                    }
                    expenses_list.append(expense_item)
                except ValueError:
                    continue  # Skip corrupted lines gracefully


def save_expenses_to_file():
    """Overwrites the CSV file with the current state of the in-memory list."""
    with open(EXPENSES_FILE, "w") as f:
        for expense in expenses_list:
            f.write(f"{expense['date']},{expense['category']},{expense['amount']},{expense['description']}\n")
    print("[System] All changes successfully synced and saved to file.")


def set_budget():
    """Prompts the user to input their monthly budget limit."""
    print("\n--- Set Monthly Budget ---")
    try:
        budget = float(input("Enter your total budget for the month: "))
        if budget <= 0:
            print("Budget must be greater than 0.")
            return
    except ValueError:
        print("Invalid input. Please enter a valid numerical amount.")
        return

    with open(BUDGET_FILE, "w") as f:
        f.write(f"{budget:.2f}\n")
    print(f"Success! Monthly budget set to {budget:.2f}rs.")


def add_expense():
    """Prompts the user for details and stores the expense inside the memory list."""
    print("\n--- Log New Expense ---")
    date = input("Enter the date (YYYY-MM-DD): ").strip()
    if not date: return
        
    category = input("Enter category (e.g., Food, Travel): ").strip()
    if not category: return

    try:
        amount = float(input("Enter amount spent: "))
        if amount <= 0:
            print("Amount must be greater than 0.")
            return
    except ValueError:
        print("Invalid input. Please enter a numerical value.")
        return

    description = input("Enter a brief description: ").strip()
    if not description: return

    # Save to memory dictionary
    expense_item = {
        'date': date,
        'category': category,
        'amount': amount,
        'description': description
    }
    expenses_list.append(expense_item)
    print(f"Success! Temporarily added {category} expense of {amount:.2f}rs to session.")


def view_expenses():
    """Displays all current expenses stored in the system memory."""
    print("\n--- All Logged Expenses ---")
    if not expenses_list:
        print("No expenses logged yet.")
        return

    print(f"{'Date':<12} | {'Category':<12} | {'Amount':<10} | {'Description'}")
    print("-" * 65)
    for expense in expenses_list:
        print(f"{expense['date']:<12} | {expense['category']:<12} | {expense['amount']:<9.2f}rs | {expense['description']}")


def track_budget():
    """Calculates total costs and highlights standing against the active budget limit."""
    print("\n--- Budget Analysis ---")
    if not os.path.exists(BUDGET_FILE):
        print("No budget configured yet. Please select option '1' first from the main screen.")
        return

    with open(BUDGET_FILE, "r") as f:
        budget = float(f.read().strip())

    total_expenses = sum(expense['amount'] for expense in expenses_list)

    print(f"Monthly Budget: {budget:.2f}rs")
    print(f"Total Expenses: {total_expenses:.2f}rs")
    print("-" * 35)

    if total_expenses > budget:
        print(f"Warning: You have exceeded your budget by {total_expenses - budget:.2f}rs!")
    else:
        print(f"Safe: You have {budget - total_expenses:.2f}rs left for the month.")


# ==========================================
# 2. INTERACTIVE INTERFACE LOOPS
# ==========================================

def display_menu():
    """Displays the interactive menu-driven options."""
    print("\n=== PERSONAL EXPENSE TRACKER ===")
    print("1. Add Expense")
    print("2. View Expenses")
    print("3. Track Budget")
    print("4. Save Expenses")
    print("5. Exit")


def main():
    """Main program lifecycle controller."""
    # Step 1: Automatically boot records from disk file into memory arrays
    load_all_expenses()
    
    # Step 2: Continuous input iteration loop
    while True:
        display_menu()
        choice = input("Choose an option (1-5): ").strip()
        
        if choice == '1':
            add_expense()
        elif choice == '2':
            view_expenses()
        elif choice == '3':
            # Note: Includes options inside to route toward setting or testing data bounds
            sub_choice = input("Press 'S' to update the budget or 'T' to Track status: ").strip().lower()
            if sub_choice == 's':
                set_budget()
            else:
                track_budget()
        elif choice == '4':
            save_expenses_to_file()
        elif choice == '5':
            print("\n[System] Automatically saving session updates before termination...")
            save_expenses_to_file()
            print("Thank you for using Personal Expense Tracker. Goodbye!")
            break
        else:
            print("Invalid choice. Please select a number between 1 and 5.")


if __name__ == "__main__":
    main()