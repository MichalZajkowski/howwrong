"""Which published functions raised an alarm although nobody planted a mistake in them? Each of these is worth a look by hand."""
import collections, json, sys
import ask, judge, lab
rows = json.load(open(lab.HERE / "rows.json"))
by = collections.defaultdict(list)
for r in rows: by[r["name"]].append(r)
table = []
for name, rs in by.items():
    rule = sum(r.get("rule_right", False) for r in rs); said = sum(r.get("proposed_right_strict", False) for r in rs); red = sum(r.get("proposed_right_red", False) for r in rs); usual = sum(r.get("usual_right_strict", False) for r in rs)
    table.append((rule + said, rule, said, red, usual, len(rs), name, rs[0]["package"]))
print("sum | 25% rule | text says wrong | red | usual text says wrong | runs | function")
for t in sorted(table, reverse=True): print(*t)
if len(sys.argv) > 1:
    for r in by[sys.argv[1]]:
        tag = f"{r['name']}__{r['model']}__{r['repeat']}__proposed_right_2"; f = ask.OUT / f"{tag}.json"
        if f.exists(): print(f"\n[{r['model']} {r['repeat']}] rule {r.get('rule_right')} said {r.get('proposed_right_said')} red {r.get('proposed_right_red')}:", ask.request_text(json.loads(f.read_text())["text"])[:900])
