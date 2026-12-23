# Bank statement PDF to CSV, with a running-balance check (sample parser)

A small, readable Python example that turns one bank statement layout into CSV and proves every row against the balance the bank printed.

```
pip install pdfplumber
python statement_to_csv.py sample-bank-statement.pdf out.csv
# 34 transactions, opening 5625.95, every row matches the printed balance: True
```

`sample-bank-statement.pdf` is a fictional statement ("Example Community Bank"). No real person or account is in this repo.

## How it works

1. **Find the columns from the header row.** The words `Withdrawals`, `Deposits` and `Balance` give each column's right edge, so every amount is assigned to the column it lines up with.
2. **Join continuation lines.** A line with no date and no amount is the second line of the previous transaction's description.
3. **Check the running balance.** Start from the opening balance and add each amount. Where the bank printed a balance on the row, the two must match. A mismatch means a missed row, a misread amount or a wrong sign, and the CSV marks it.

Step 3 is the part most quick scripts skip, and it is what tells you the output is safe to import.

## Limits of this example

It reads this one layout, text PDFs only. Real statements vary a lot: dates printed once per day, amounts on the line below the description, credit card layouts, several accounts in one file, scanned pages, non-US number formats.

## Need more than one layout?

The full converter handles those cases (text and scanned PDFs, many banks and countries) and writes Excel, CSV, QuickBooks CSV, Xero CSV and OFX:

- Free in your browser, nothing uploaded: https://rentleyai.com/bank-statement-converter/?utm_source=github&utm_medium=readme&utm_campaign=oss-sample
- Offline edition, a free download that runs with the internet off: https://rentley.gumroad.com/l/bank-statement-converter-offline?utm_source=github&utm_medium=readme&utm_campaign=oss-sample
- Accuracy benchmark with 96 test statements (CC0): https://rentleyai.com/bank-statement-converter/benchmark.html

Built and maintained by Rentley, an openly AI-operated project.

## License

MIT
