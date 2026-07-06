#!/usr/bin/env python3
"""
Personal Expense Tracker CLI Application
=========================================

A menu-driven command-line tool to add, view, edit, delete and summarize
daily expenses. Data is persisted to a CSV file so it survives between runs.

Run it with:  python expense_tracker.py
"""

import csv
import os
from datetime import datetime, timedelta

# ---------------------------------------------------------------------------
# Configuration / constants
# ---------------------------------------------------------------------------

DATA_FILE = "expenses.csv"
CATEGORY_FILE = "categories.csv"
DATE_FORMAT = "%Y-%m-%d"

DEFAULT_CATEGORIES = [
    "Food",
    "Transport",
    "Entertainment",
    "Shopping",
    "Bills",
    "Healthcare",
    "Education",
    "Others",
]

PAYMENT_MODES = [
    "Cash",
    "UPI",
    "Credit Card",
    "Debit Card",
    "Net Banking",
]

CSV_FIELDS = ["id", "date", "category", "amount", "description", "payment_mode"]


# ---------------------------------------------------------------------------
# Persistence helpers (CSV read/write)
# ---------------------------------------------------------------------------

def load_expenses():
    """Read expenses.csv into a list of dictionaries.

    Each expense dict has keys: id, date, category, amount, description,
    payment_mode. Returns an empty list if the file does not exist yet.
    """
    expenses = []
    if not os.path.exists(DATA_FILE):
        return expenses

    with open(DATA_FILE, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                row["id"] = int(row["id"])
                row["amount"] = float(row["amount"])
                expenses.append(row)
            except (ValueError, KeyError):
                # Skip malformed rows instead of crashing the whole app
                continue
    return expenses


def save_expenses(expenses):
    """Write the full list of expense dicts back to expenses.csv."""
    with open(DATA_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        writer.writeheader()
        for expense in expenses:
            writer.writerow(expense)


def load_categories():
    """Load the list of known categories, creating the file with defaults
    the first time the program runs."""
    if not os.path.exists(CATEGORY_FILE):
        save_categories(DEFAULT_CATEGORIES)
        return list(DEFAULT_CATEGORIES)

    with open(CATEGORY_FILE, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        categories = [row[0] for row in reader if row]
    return categories if categories else list(DEFAULT_CATEGORIES)


def save_categories(categories):
    with open(CATEGORY_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        for category in categories:
            writer.writerow([category])


# ---------------------------------------------------------------------------
# Validation helpers
# ---------------------------------------------------------------------------

def validate_date(date_str):
    """Return True if date_str matches YYYY-MM-DD and is a real date."""
    try:
        datetime.strptime(date_str, DATE_FORMAT)
        return True
    except ValueError:
        return False


def validate_amount(amount_str):
    """Return True if amount_str is a positive number."""
    try:
        amount = float(amount_str)
        return amount > 0
    except ValueError:
        return False


def next_id(expenses):
    """Compute the next available integer id."""
    if not expenses:
        return 1
    return max(e["id"] for e in expenses) + 1


def prompt_nonempty(prompt_text):
    """Keep asking until the user types something other than blank."""
    while True:
        value = input(prompt_text).strip()
        if value:
            return value
        print("  This field can't be empty. Please try again.")


def prompt_date(prompt_text, allow_blank=False, default=None):
    """Ask for a date in YYYY-MM-DD format, re-prompting on bad input."""
    while True:
        value = input(prompt_text).strip()
        if allow_blank and value == "":
            return default
        if validate_date(value):
            return value
        print("  Invalid date. Please use the format YYYY-MM-DD (e.g. 2026-07-06).")


def prompt_amount(prompt_text):
    """Ask for a positive amount, re-prompting on bad input."""
    while True:
        value = input(prompt_text).strip()
        if validate_amount(value):
            return round(float(value), 2)
        print("  Invalid amount. Please enter a positive number (e.g. 12.50).")


def prompt_category(categories):
    """Show the category list and let the user pick one by number or name."""
    print("\nCategories:")
    for i, cat in enumerate(categories, start=1):
        print(f"  {i}. {cat}")

    while True:
        choice = input("Choose a category (number or name): ").strip()
        if choice.isdigit():
            index = int(choice) - 1
            if 0 <= index < len(categories):
                return categories[index]
        elif choice in categories:
            return choice
        print("  Not a valid category. Try again.")


def prompt_payment_mode():
    """Show the payment mode list and let the user pick one by number or name."""
    print("\nPayment modes:")
    for i, mode in enumerate(PAYMENT_MODES, start=1):
        print(f"  {i}. {mode}")

    while True:
        choice = input("Choose a payment mode (number or name): ").strip()
        if choice.isdigit():
            index = int(choice) - 1
            if 0 <= index < len(PAYMENT_MODES):
                return PAYMENT_MODES[index]
        else:
            for mode in PAYMENT_MODES:
                if choice.lower() == mode.lower():
                    return mode
        print("  Not a valid payment mode. Try again.")


# ---------------------------------------------------------------------------
# Core features
# ---------------------------------------------------------------------------

def add_expense(expenses, categories):
    print("\n--- Add New Expense ---")
    date = prompt_date("Date (YYYY-MM-DD) [blank = today]: ", allow_blank=True,
                        default=datetime.today().strftime(DATE_FORMAT))
    category = prompt_category(categories)
    amount = prompt_amount("Amount: ")
    description = input("Description (optional): ").strip()
    payment_mode = prompt_payment_mode()

    expense = {
        "id": next_id(expenses),
        "date": date,
        "category": category,
        "amount": amount,
        "description": description,
        "payment_mode": payment_mode,
    }
    expenses.append(expense)
    save_expenses(expenses)
    print(f"\nAdded expense #{expense['id']}: {category} - {amount:.2f} on {date} ({payment_mode})")


def print_expense_table(expenses):
    if not expenses:
        print("No expenses to show.")
        return

    print(f"{'ID':<5}{'Date':<12}{'Category':<14}{'Amount':>10}   {'Payment':<13}Description")
    print("-" * 80)
    for e in sorted(expenses, key=lambda x: x["date"]):
        payment = e.get("payment_mode", "")
        print(f"{e['id']:<5}{e['date']:<12}{e['category']:<14}{e['amount']:>10.2f}   {payment:<13}{e['description']}")
    total = sum(e["amount"] for e in expenses)
    print("-" * 80)
    print(f"{'Total':<31}{total:>10.2f}")


def view_expenses(expenses):
    print("\n--- View Expenses ---")
    print("1. View all")
    print("2. Filter by date range")
    print("3. Filter by category")
    print("4. Filter by payment mode")
    choice = input("Choose an option: ").strip()

    if choice == "2":
        start = prompt_date("Start date (YYYY-MM-DD): ")
        end = prompt_date("End date (YYYY-MM-DD): ")
        filtered = [e for e in expenses if start <= e["date"] <= end]
        print(f"\nExpenses from {start} to {end}:")
        print_expense_table(filtered)
    elif choice == "3":
        category = input("Category to filter by: ").strip()
        filtered = [e for e in expenses if e["category"].lower() == category.lower()]
        print(f"\nExpenses in category '{category}':")
        print_expense_table(filtered)
    elif choice == "4":
        payment_mode = input("Payment mode to filter by: ").strip()
        filtered = [e for e in expenses if e.get("payment_mode", "").lower() == payment_mode.lower()]
        print(f"\nExpenses paid via '{payment_mode}':")
        print_expense_table(filtered)
    else:
        print("\nAll expenses:")
        print_expense_table(expenses)


def find_expense_by_id(expenses, expense_id):
    for e in expenses:
        if e["id"] == expense_id:
            return e
    return None


def edit_expense(expenses, categories):
    print("\n--- Edit Expense ---")
    if not expenses:
        print("No expenses to edit.")
        return

    print_expense_table(expenses)
    raw_id = input("\nEnter the ID of the expense to edit: ").strip()
    if not raw_id.isdigit():
        print("Invalid ID.")
        return

    expense = find_expense_by_id(expenses, int(raw_id))
    if expense is None:
        print("No expense found with that ID.")
        return

    print("Leave a field blank to keep its current value.")

    new_date = input(f"Date [{expense['date']}]: ").strip()
    if new_date:
        if validate_date(new_date):
            expense["date"] = new_date
        else:
            print("  Invalid date, keeping original value.")

    change_cat = input(f"Change category? Current: {expense['category']} (y/n): ").strip().lower()
    if change_cat == "y":
        expense["category"] = prompt_category(categories)

    new_amount = input(f"Amount [{expense['amount']:.2f}]: ").strip()
    if new_amount:
        if validate_amount(new_amount):
            expense["amount"] = round(float(new_amount), 2)
        else:
            print("  Invalid amount, keeping original value.")

    new_desc = input(f"Description [{expense['description']}]: ").strip()
    if new_desc:
        expense["description"] = new_desc

    change_payment = input(f"Change payment mode? Current: {expense.get('payment_mode', '')} (y/n): ").strip().lower()
    if change_payment == "y":
        expense["payment_mode"] = prompt_payment_mode()

    save_expenses(expenses)
    print(f"\nExpense #{expense['id']} updated.")


def delete_expense(expenses):
    print("\n--- Delete Expense ---")
    if not expenses:
        print("No expenses to delete.")
        return

    print_expense_table(expenses)
    raw_id = input("\nEnter the ID of the expense to delete: ").strip()
    if not raw_id.isdigit():
        print("Invalid ID.")
        return

    expense = find_expense_by_id(expenses, int(raw_id))
    if expense is None:
        print("No expense found with that ID.")
        return

    confirm = input(f"Delete '{expense['category']}' expense of {expense['amount']:.2f} on "
                     f"{expense['date']}? (y/n): ").strip().lower()
    if confirm == "y":
        expenses.remove(expense)
        save_expenses(expenses)
        print("Expense deleted.")
    else:
        print("Cancelled.")


def manage_categories(categories):
    while True:
        print("\n--- Manage Categories ---")
        for i, cat in enumerate(categories, start=1):
            print(f"  {i}. {cat}")
        print("\n1. Add category")
        print("2. Remove category")
        print("3. Back to main menu")
        choice = input("Choose an option: ").strip()

        if choice == "1":
            new_cat = prompt_nonempty("New category name: ")
            if new_cat in categories:
                print("That category already exists.")
            else:
                categories.append(new_cat)
                save_categories(categories)
                print(f"Added category '{new_cat}'.")
        elif choice == "2":
            raw = input("Number of category to remove: ").strip()
            if raw.isdigit() and 1 <= int(raw) <= len(categories):
                removed = categories.pop(int(raw) - 1)
                save_categories(categories)
                print(f"Removed category '{removed}'.")
            else:
                print("Invalid selection.")
        elif choice == "3":
            break
        else:
            print("Invalid option.")


# ---------------------------------------------------------------------------
# Summaries
# ---------------------------------------------------------------------------

def summarize(expenses, group_key_fn, title):
    """Generic helper: group expenses by whatever group_key_fn returns,
    then print totals per group and per category within each group."""
    if not expenses:
        print(f"No expenses to summarize for {title}.")
        return

    groups = {}
    for e in expenses:
        key = group_key_fn(e)
        groups.setdefault(key, []).append(e)

    print(f"\n--- {title} ---")
    for key in sorted(groups.keys()):
        group_expenses = groups[key]
        group_total = sum(e["amount"] for e in group_expenses)
        print(f"\n{key}  (total: {group_total:.2f})")

        by_category = {}
        for e in group_expenses:
            by_category[e["category"]] = by_category.get(e["category"], 0) + e["amount"]
        print("  By category:")
        for category, amount in sorted(by_category.items()):
            print(f"    {category:<15}{amount:>10.2f}")

        by_payment = {}
        for e in group_expenses:
            mode = e.get("payment_mode", "Unknown")
            by_payment[mode] = by_payment.get(mode, 0) + e["amount"]
        print("  By payment mode:")
        for mode, amount in sorted(by_payment.items()):
            print(f"    {mode:<15}{amount:>10.2f}")


def monthly_summary(expenses):
    def month_key(e):
        return e["date"][:7]  # "YYYY-MM"
    summarize(expenses, month_key, "Monthly Summary")


def weekly_summary(expenses):
    def week_key(e):
        d = datetime.strptime(e["date"], DATE_FORMAT)
        # ISO year-week, e.g. "2026-W27"
        iso_year, iso_week, _ = d.isocalendar()
        return f"{iso_year}-W{iso_week:02d}"
    summarize(expenses, week_key, "Weekly Summary")


# ---------------------------------------------------------------------------
# Main menu loop
# ---------------------------------------------------------------------------

MENU_TEXT = """
==============================
   PERSONAL EXPENSE TRACKER
==============================
1. Add expense
2. View expenses
3. Edit expense
4. Delete expense
5. Manage categories
6. Monthly summary
7. Weekly summary
8. Exit
"""


def main():
    expenses = load_expenses()
    categories = load_categories()

    print("Welcome to your Personal Expense Tracker!")
    print(f"Loaded {len(expenses)} existing expense(s) from '{DATA_FILE}'.")

    while True:
        print(MENU_TEXT)
        choice = input("Choose an option (1-8): ").strip()

        if choice == "1":
            add_expense(expenses, categories)
        elif choice == "2":
            view_expenses(expenses)
        elif choice == "3":
            edit_expense(expenses, categories)
        elif choice == "4":
            delete_expense(expenses)
        elif choice == "5":
            manage_categories(categories)
        elif choice == "6":
            monthly_summary(expenses)
        elif choice == "7":
            weekly_summary(expenses)
        elif choice == "8":
            print("Goodbye! Your data has been saved to", DATA_FILE)
            break
        else:
            print("Invalid option, please choose a number from 1 to 8.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nInterrupted. Your saved data is safe in the CSV file. Goodbye!")