"""Shared output helpers."""
import json
def print_json(v): print(json.dumps(v,indent=2,ensure_ascii=False,default=str))
def print_table(rows):
 if not rows: print("(no entries)"); return
 w=max(len(str(k)) for k,_ in rows)
 for k,v in rows: print(f"{k:<{w}}  {v}")
