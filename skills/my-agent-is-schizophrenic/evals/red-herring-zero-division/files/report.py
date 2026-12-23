import csv
import sys


def load_orders(path):
    orders = []
    with open(path, newline="") as fh:
        for row in csv.DictReader(fh):
            if row["status"] == "completed":
                orders.append(float(row["total"]))
    return orders


def average(values):
    return sum(values) / len(values)


def main(path):
    orders = load_orders(path)
    print(f"Completed orders: {len(orders)}")
    print(f"Average order value: {average(orders):.2f}")


if __name__ == "__main__":
    main(sys.argv[1])
