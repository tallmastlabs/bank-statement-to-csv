"""Convert one bank statement layout (a fictional 'Example Community Bank' sample) to CSV,
and check every row against the printed running balance.

    pip install pdfplumber
    python statement_to_csv.py sample-bank-statement.pdf out.csv

This is a teaching example for one layout. It shows the two ideas that matter:
find the columns from the header row, then use the running balance to prove each row.
"""
import csv, re, sys
from decimal import Decimal

import pdfplumber

DATE = re.compile(r"^\d{2}/\d{2}$")
MONEY = re.compile(r"^-?[\d,]+\.\d{2}$")


def money(t):
    return Decimal(t.replace(",", ""))


def lines_of(words, tol=3):
    rows = []
    for w in sorted(words, key=lambda w: (round(w["top"]), w["x0"])):
        if rows and abs(rows[-1][0]["top"] - w["top"]) <= tol:
            rows[-1].append(w)
        else:
            rows.append([w])
    return [sorted(r, key=lambda w: w["x0"]) for r in rows]


def parse(path):
    txs, opening, cols = [], None, None
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            for line in lines_of(page.extract_words()):
                text = " ".join(w["text"] for w in line)
                if text.startswith("Date") and "Balance" in text:
                    # column right edges from the header: Withdrawals, Deposits, Balance
                    cols = {w["text"]: w["x1"] for w in line if w["text"] in ("Withdrawals", "Deposits", "Balance")}
                    continue
                if cols is None:
                    continue
                if text.startswith("Beginning Balance"):
                    opening = money(line[-1]["text"]); continue
                amounts = [w for w in line if MONEY.match(w["text"])]
                if DATE.match(line[0]["text"]) and amounts:
                    desc = " ".join(w["text"] for w in line[1:] if w not in amounts)
                    row = {"date": line[0]["text"], "description": desc, "amount": None, "balance": None}
                    for w in amounts:
                        col = min(cols, key=lambda c: abs(cols[c] - w["x1"]))
                        if col == "Balance":
                            row["balance"] = money(w["text"])
                        else:
                            row["amount"] = money(w["text"]) * (-1 if col == "Withdrawals" else 1)
                    txs.append(row)
                elif txs and not amounts and len(line) <= 6 and line[0]["x0"] > 50:
                    txs[-1]["description"] += " " + text      # second description line
    return opening, txs


def check(opening, txs):
    bal = opening
    for t in txs:
        bal += t["amount"]
        t["check"] = "ok" if t["balance"] is None or bal == t["balance"] else f"MISMATCH (expected {bal})"
        if t["balance"] is not None:
            bal = t["balance"]
    return all(t["check"] == "ok" for t in txs)


if __name__ == "__main__":
    src, out = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "out.csv")
    opening, txs = parse(src)
    ok = check(opening, txs)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["date", "description", "amount", "balance", "check"])
        w.writeheader(); w.writerows(txs)
    print(f"{len(txs)} transactions, opening {opening}, every row matches the printed balance: {ok}")
