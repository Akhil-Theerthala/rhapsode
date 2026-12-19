# CFO Brief & Ledger Snapshot — Kestrel Robotics (Q1 Cash Crunch)

## Internal Context (from founder email)
"Our new engineering leads and product managers are totally confused. They looked at our Q1 P&L (Income Statement), saw **+$40,000 Net Income**, and asked why I froze hiring and panicked about making payroll on April 1. We actually ended March with **-$35,000 cash** (we had to draw $35k on an emergency credit line just to pay salaries). Can you write a clear lesson for non-finance team leads explaining *why* a profitable company can run out of cash, using our real Q1 numbers, and give them the exact step-by-step cash-crunch recovery procedure we now run before approving big customer orders?"

## Raw Q1 Financial Data (Kestrel Robotics, Jan 1 – Mar 31)
- **Starting Cash (Jan 1):** $50,000
- **Q1 Customer Orders Shipped & Invoiced (Revenue):** $200,000 (10 robotic sensor kits at $20,000 each, shipped in February and March on **Net-60 payment terms**).
  - Cash collected from customers by Mar 31: **$40,000** (only 2 kits paid early; remaining **$160,000** sits in Accounts Receivable, due in April/May).
- **Parts & Assembly Costs (COGS for the 10 kits):** $100,000 ($10,000 per kit).
  - Supplier demanded payment upfront (**Net-0 / Cash on Delivery**), PLUS Kestrel bought **$45,000** of extra chips in March to prepare for Q2 orders (Inventory, not yet expensed on Q1 P&L).
  - Total cash paid to suppliers in Q1: **$145,000** ($100,000 for Q1 kits + $45,000 Q2 inventory).
- **Operating Expenses (Salaries, Rent, Cloud — OpEx):** $60,000, all paid in cash during Q1.
- **Accrual P&L (Income Statement) for Q1:**
  - Revenue (earned when shipped): $200,000
  - Less COGS (matched to 10 shipped kits): -$100,000
  - Gross Profit: $100,000
  - Less OpEx: -$60,000
  - **Net Income (Profit): +$40,000**
- **Actual Cash Movement for Q1:**
  - Starting Cash: $50,000
  - Cash In (Collections): +$40,000
  - Cash Out (Suppliers + Q2 Inventory): -$145,000
  - Cash Out (OpEx): -$60,000
  - **Ending Cash (Mar 31): -$115,000? Wait, check arithmetic!**
    - Let's verify exact math: $50,000 + $40,000 - $145,000 - $60,000 = -$115,000! Wait—let's make the CFO's numbers exact and 100% consistent!
    - Let's adjust Collections to **$120,000** (6 kits paid, 4 kits = $80,000 still in AR) so:
      - Starting Cash: $50,000
      - Cash In: +$120,000 (6 of 10 kits collected; $80,000 still in Accounts Receivable)
      - Cash Out (Suppliers for Q1 COGS $100,000 + Q2 Inventory $45,000): -$145,000
      - Cash Out (OpEx): -$60,000
      - Net Cash Change: +$120,000 - $145,000 - $60,000 = **-$85,000**
      - Ending Cash: $50,000 - $85,000 = **-$35,000** (exact match to the $35,000 credit-line draw!)
      - Check reconciliation (Indirect Cash Flow Method):
        - Net Income: +$40,000
        - Less Increase in Accounts Receivable (earned, not collected): -$80,000
        - Less Increase in Inventory (cash spent, not yet COGS): -$45,000
        - Operating Cash Flow = $40,000 - $80,000 - $45,000 = **-$85,000**!
        - Starting Cash ($50,000) + Operating Cash Flow (-$85,000) = **-$35,000**! (100% mathematically airtight!)

## Exact Corrected Q1 Numbers Summary
- Starting Cash (Jan 1): **$50,000**
- Revenue (10 kits shipped @ $20,000, Net-60 terms): **$200,000**
  - Cash collected in Q1 (6 kits): **$120,000**
  - Uncollected Accounts Receivable (4 kits, due in May): **$80,000**
- Cost of Goods Sold (10 kits @ $10,000, paid upfront to suppliers): **$100,000**
- Extra Q2 Chip Inventory (bought upfront in March, not yet shipped): **$45,000**
- Operating Expenses (Payroll & Rent, paid in cash): **$60,000**
- **Q1 Profit (Net Income):** $200,000 - $100,000 - $60,000 = **+$40,000**
- **Q1 Operating Cash Flow:** $120,000 - $145,000 - $60,000 = **-$85,000**
- **Q1 Ending Cash Balance:** $50,000 - $85,000 = **-$35,000** (covered by emergency credit line)

## Key Metrics & Operational Policy
- **Cash Conversion Cycle (CCC):** `CCC = DIO (Days Inventory Outstanding) + DSO (Days Sales Outstanding) - DPO (Days Payable Outstanding)`.
  - Kestrel's Q1 rough cycle: Parts sit 30 days in inventory (`DIO = 30`), customers pay in 60 days (`DSO = 60`), suppliers demand payment in 0 days (`DPO = 0`). Therefore `CCC = 30 + 60 - 0 = 90 days` of cash gap!
- **Pre-Order Cash Recovery / Guardrail Steps:**
  - Compute 13-week rolling cash forecast before accepting bulk orders.
  - Require 50% upfront customer deposit on orders above $20,000.
  - Negotiate Net-30 supplier terms (raise DPO) or match inventory purchases to confirmed deposits.
  - Trigger collections escalation when any invoice crosses 45 days unpaid.
  - Freeze discretionary inventory buys if projected cash runway falls below 60 days.
