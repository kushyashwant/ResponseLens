import json, os, sys
from decimal import Decimal, ROUND_HALF_UP
def err(msg, code):
    print("invoicer: " + msg, file=sys.stderr); sys.exit(code)
def cents(s): return int((Decimal(str(s)) * 100).to_integral_value(ROUND_HALF_UP))
def fmt(c): return "{:,}.{:02d}".format(c // 100, c % 100)
def main():
    if len(sys.argv) < 2: err("usage: invoicer.py FILE", 2)
    try: data = json.load(open(sys.argv[1]))
    except OSError as e: err(str(e), 1)
    lines=[]; sub=0
    for it in data["items"]:
        u=cents(it["unit_price"]); lt=u*it["qty"]; sub+=lt
        lines.append("{} x{} @ {} = {}".format(it["desc"], it["qty"], fmt(u), fmt(lt)))
    rate=Decimal(os.environ.get("INVOICER_TAX_RATE","0.20"))
    tax=int((Decimal(sub)*rate).to_integral_value(ROUND_HALF_UP))
    lines += ["Subtotal: "+fmt(sub), "Tax: "+fmt(tax), "Total: "+fmt(sub+tax)]
    text="\n".join(lines)+"\n"
    path="invoice-{}.txt".format(data["number"])
    try:
        with open(path,"w") as f: f.write(text)
    except FileExistsError: err(path+" already exists", 3)
    sys.stdout.write(text)
main()
