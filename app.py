
from flask import Flask, request, redirect, render_template_string

app = Flask(__name__)

expenses = []
next_id = 1

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Expense Tracker</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body {
            font-family: Arial, sans-serif;
            background: #f4f6f9;
            margin: 0;
            padding: 30px;
        }
        .container {
            max-width: 700px;
            margin: auto;
            background: white;
            padding: 25px;
            border-radius: 12px;
            box-shadow: 0 4px 12px #ddd;
        }
        h1 { text-align: center; color: #263238; }
        .total {
            background: #e0f2f1;
            padding: 15px;
            border-radius: 8px;
            text-align: center;
            font-size: 22px;
            color: #00695c;
        }
        form {
            display: grid;
            gap: 10px;
            margin: 20px 0;
        }
        input, select, button {
            padding: 12px;
            font-size: 16px;
            border-radius: 6px;
            border: 1px solid #ccc;
        }
        button {
            background: #00796b;
            color: white;
            cursor: pointer;
            border: none;
        }
        button:hover { background: #004d40; }
        table { width: 100%; border-collapse: collapse; }
        th, td {
            padding: 12px 8px;
            border-bottom: 1px solid #ddd;
            text-align: left;
        }
        th { background: #f0f3f5; }
        .delete {
            background: #c62828;
            padding: 7px 10px;
        }
        .empty { text-align: center; color: #777; }
    </style>
</head>
<body>
<div class="container">
    <h1>💰 Expense Tracker</h1>

    <div class="total">
        Total Expenses: ₹{{ "%.2f"|format(total) }}
    </div>

    <h2>Add New Expense</h2>

    <form method="POST" action="/add">
        <input type="text" name="title"
               placeholder="Expense name" maxlength="100" required>

        <input type="number" name="amount"
               placeholder="Amount (₹)" min="0.01"
               step="0.01" max="100000000" required>

        <select name="category" required>
            <option value="">Select Category</option>
            <option>Food</option>
            <option>Travel</option>
            <option>Shopping</option>
            <option>Education</option>
            <option>Other</option>
        </select>

        <button type="submit">Add Expense</button>
    </form>

    <h2>Expense History</h2>

    <table>
        <tr>
            <th>Name</th>
            <th>Category</th>
            <th>Amount</th>
            <th>Action</th>
        </tr>

        {% for expense in expenses %}
        <tr>
            <td>{{ expense.title }}</td>
            <td>{{ expense.category }}</td>
            <td>₹{{ "%.2f"|format(expense.amount) }}</td>
            <td>
                <form method="POST"
                      action="/delete/{{ expense.id }}">
                    <button class="delete" type="submit">
                        Delete
                    </button>
                </form>
            </td>
        </tr>
        {% else %}
        <tr>
            <td colspan="4" class="empty">
                No expenses added yet.
            </td>
        </tr>
        {% endfor %}
    </table>
</div>
</body>
</html>
"""


@app.route("/")
def home():
    total = sum(expense["amount"] for expense in expenses)

    return render_template_string(
        HTML,
        expenses=expenses,
        total=total
    )


@app.route("/add", methods=["POST"])
def add_expense():
    global next_id

    title = request.form.get("title", "").strip()
    category = request.form.get("category", "").strip()

    try:
        amount = float(request.form.get("amount", "0"))
    except (ValueError, TypeError):
        return "Invalid expense amount", 400

    allowed_categories = {
        "Food", "Travel", "Shopping", "Education", "Other"
    }

    if (
        not title
        or len(title) > 100
        or category not in allowed_categories
        or not 0 < amount <= 100000000
    ):
        return "Invalid expense details", 400

    expenses.append({
        "id": next_id,
        "title": title,
        "category": category,
        "amount": round(amount, 2)
    })

    next_id += 1
    return redirect("/")


@app.route("/delete/<int:expense_id>", methods=["POST"])
def delete_expense(expense_id):
    global expenses

    expenses = [
        expense for expense in expenses
        if expense["id"] != expense_id
    ]

    return redirect("/")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
