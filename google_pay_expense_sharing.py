
import matplotlib.pyplot as plt
import pandas as pd


class ExpenseSharing:

    def __init__(self, friends):
        self.friends = friends
        self.expenses = {friend: 0.0 for friend in friends}
        self.transactions = []

    def add_expense(self, payer, amount, participants,
                    weights=None, description=""):

        if amount <= 0:
            print("Invalid amount!")
            return

        if weights is None:
            split_amounts = {
                p: round(amount / len(participants), 2)
                for p in participants
            }
        else:
            total_weight = sum(weights.values())

            if total_weight <= 0:
                print("Invalid weights!")
                return

            split_amounts = {
                p: round(amount * weights[p] / total_weight, 2)
                for p in participants
            }

        for participant, share in split_amounts.items():
            if participant != payer:
                self.expenses[participant] += share
                self.expenses[payer] -= share

        tx_id = len(self.transactions) + 1

        self.transactions.append({
            "tx_id": tx_id,
            "payer": payer,
            "amount": amount,
            "participants": participants,
            "splits": split_amounts,
            "description": description,
            "status": "completed"
        })

        print("Expense added successfully!")

    def process_refund(self, tx_id, refund_amount=None):

        tx = next(
            (t for t in self.transactions if t["tx_id"] == tx_id),
            None
        )

        if not tx:
            print("Transaction not found!")
            return

        if tx["status"] == "refunded":
            print("Already refunded!")
            return

        original_amount = tx["amount"]
        already_refunded = tx.get("refunded_amount", 0)

        if refund_amount is None:
            refund_amount = original_amount - already_refunded

        remaining = original_amount - already_refunded

        if refund_amount <= 0 or refund_amount > remaining:
            print("Invalid refund amount!")
            return

        ratio = refund_amount / original_amount
        payer = tx["payer"]

        for user, share in tx["splits"].items():
            if user != payer:
                refund_share = round(share * ratio, 2)
                self.expenses[user] -= refund_share
                self.expenses[payer] += refund_share

        tx["refunded_amount"] = round(
            already_refunded + refund_amount, 2
        )

        tx["status"] = (
            "refunded"
            if tx["refunded_amount"] == original_amount
            else "partially_refunded"
        )

        print("Refund processed successfully!")

    def calculate_settlement(self):

        creditors = []
        debtors = []

        for friend, balance in self.expenses.items():
            balance = round(balance, 2)

            if balance < 0:
                creditors.append([friend, -balance])
            elif balance > 0:
                debtors.append([friend, balance])

        settlements = []

        while debtors and creditors:

            debtor, debt = debtors.pop()
            creditor, credit = creditors.pop()

            payment = round(min(debt, credit), 2)

            settlements.append({
                "From": debtor,
                "To": creditor,
                "Amount": payment
            })

            if debt > payment:
                debtors.append([debtor, round(debt-payment, 2)])

            if credit > payment:
                creditors.append([creditor, round(credit-payment, 2)])

        df = pd.DataFrame(settlements)

        print("\n--- Final Settlement ---")

        if df.empty:
            print("All expenses are settled!")
        else:
            print(df.to_string(index=False))

        return df

    def plot_analytics(self):

        df = pd.DataFrame(self.transactions)

        if df.empty:
            print("No transaction data!")
            return

        # Exclude refunded portions from total paid
        df["Net Amount"] = (
            df["amount"] - df.get(
                "refunded_amount", pd.Series(0, index=df.index)
            )
        )

        fig, axes = plt.subplots(1, 2, figsize=(12, 5))

        payer_sums = (
            df.groupby("payer")["Net Amount"]
            .sum()
            .reindex(self.friends, fill_value=0)
        )

        axes[0].bar(
            payer_sums.index, payer_sums.values,
            color="skyblue", edgecolor="black"
        )
        axes[0].set_title("Total Amount Paid")
        axes[0].set_ylabel("Amount (Rs.)")

        net_bal = pd.Series(self.expenses)

        colors = [
            "red" if v > 0 else "green"
            for v in net_bal.values
        ]

        axes[1].bar(
            net_bal.index, net_bal.values,
            color=colors, edgecolor="black"
        )
        axes[1].axhline(0, color="black")
        axes[1].set_title("Net Balance per User")
        axes[1].set_ylabel("Balance (Rs.)")

        plt.tight_layout()
        plt.show()


# MAIN PROGRAM

print("===== GOOGLE PAY EXPENSE SHARING =====")

n = int(input("Enter number of friends: "))

friends = []

for i in range(n):
    name = input(f"Enter friend {i+1} name: ").strip()

    if not name or name in friends:
        print("Invalid or duplicate name!")
        exit()

    friends.append(name)

expense = ExpenseSharing(friends)

while True:

    print("\n===== MENU =====")
    print("1. Add Expense")
    print("2. Process Refund")
    print("3. View Settlement")
    print("4. View Analytics")
    print("5. Exit")

    choice = input("Enter your choice: ")

    if choice == "1":

        print("\nFriends:", friends)

        payer = input("Who paid? ").strip()

        if payer not in friends:
            print("Invalid payer!")
            continue

        amount = float(input("Enter expense amount: "))

        if amount <= 0:
            print("Invalid amount!")
            continue

        description = input("Enter description: ")

        print("\nEnter participants (comma separated)")
        print("Example:", ",".join(friends))

        participants = [
            p.strip()
            for p in input("Participants: ").split(",")
        ]

        if (not participants or
            len(set(participants)) != len(participants) or
            any(p not in friends for p in participants) or
            payer not in participants):
            print("Invalid participants! Include the payer.")
            continue

        print("\n1. Equal Split")
        print("2. Weighted Split")

        split_choice = input("Choose split type: ")

        weights = None

        if split_choice == "2":

            weights = {}

            for p in participants:
                weights[p] = float(
                    input(f"Enter weight for {p}: ")
                )

                if weights[p] < 0:
                    print("Invalid weight!")
                    break

            else:
                expense.add_expense(
                    payer, amount, participants,
                    weights, description
                )
                continue

            continue

        elif split_choice == "1":

            expense.add_expense(
                payer, amount, participants,
                description=description
            )

        else:
            print("Invalid choice!")

    elif choice == "2":

        tx_id = int(input("Enter transaction ID: "))

        refund = input(
            "Enter refund amount (press Enter for full remaining refund): "
        )

        refund_amount = float(refund) if refund else None

        expense.process_refund(tx_id, refund_amount)

    elif choice == "3":

        expense.calculate_settlement()

    elif choice == "4":

        expense.plot_analytics()

    elif choice == "5":

        print("Thank you for using Expense Sharing!")
        break

    else:

        print("Invalid choice!")
