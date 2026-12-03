import csv
from datetime import datetime
from pathlib import Path

VALID_DATE_FORMAT = "%Y-%m-%d"


def validate_date(date_str: str) -> str:
    """Validate YYYY-MM-DD format and return normalized date string."""
    cleaned = date_str.strip()
    parsed = datetime.strptime(cleaned, VALID_DATE_FORMAT)
    return parsed.strftime(VALID_DATE_FORMAT)


def validate_amount(amount_str: str) -> float:
    """Validate that amount is a positive finite number."""
    amount = float(amount_str.strip())
    if amount <= 0:
        raise ValueError("Amount must be greater than 0.")
    return round(amount, 2)


def build_expense_row(date_str: str, category: str, amount_str: str) -> dict:
    """Validate fields and return an expense row stored as a dictionary."""
    cleaned_category = category.strip().title()
    if not cleaned_category:
        raise ValueError("Category cannot be empty.")

    return {
        "date": validate_date(date_str),
        "category": cleaned_category,
        "amount": validate_amount(amount_str),
    }


def total_by_category(expenses: list[dict]) -> dict[str, float]:
    """Return total spending per category."""
    totals: dict[str, float] = {}
    for row in expenses:
        cat = row["category"]
        totals[cat] = round(totals.get(cat, 0.0) + row["amount"], 2)
    return totals


def write_expenses_csv(expenses: list[dict], output_path: Path) -> None:
    """Write expense dictionaries to a CSV file."""
    fieldnames = ["date", "category", "amount"]
    with output_path.open(mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in expenses:
            writer.writerow(row)


def collect_expenses_interactive() -> list[dict]:
    """Prompt the user to enter expenses until they choose to finish."""
    expenses: list[dict] = []
    print("Enter expenses (leave date blank to finish):")

    while True:
        date_input = input("Date (YYYY-MM-DD): ").strip()
        if date_input == "":
            break

        category_input = input("Category: ").strip()
        amount_input = input("Amount: ").strip()

        try:
            row = build_expense_row(date_input, category_input, amount_input)
            expenses.append(row)
            print(f"Added: {row}\n")
        except ValueError as exc:
            print(f"Invalid entry ({exc}). Please try again.\n")

    return expenses


def main() -> None:
    output_file = Path("expenses.csv")
    expenses = collect_expenses_interactive()

    if not expenses:
        print("No valid expenses recorded. Exiting without creating CSV.")
        return

    write_expenses_csv(expenses, output_file)
    totals = total_by_category(expenses)

    print(f"\nSaved {len(expenses)} row(s) to {output_file.resolve()}")
    print("\nSpending by category:")
    for category, total in sorted(totals.items()):
        print(f"  - {category}: {total:.2f}")


if __name__ == "__main__":
    main()
