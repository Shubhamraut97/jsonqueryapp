import json
import time

with open("TypeSense-Style-Delta-4690304.json", "r") as f:
    data = json.load(f)

t0 = time.time()
formatted = json.dumps(data, indent=2)
t1 = time.time()
print(f"json dump: {t1-t0:.4f}s")
print(f"formatted len: {len(formatted)}")

# simulate tk text insert
class DummyText:
    def __init__(self):
        self.text = ""
    def insert(self, idx, txt):
        t0 = time.time()
        self.text += txt
        t1 = time.time()
        # Tkinter insert is slow as string grows, but string concat here is fast.
        # Let's see python string concat time.
        pass

dt = DummyText()
t_start = time.time()
# The issue might be that UI updates take forever when tk.Text has millions of characters
# and the query result is also huge.
text_to_insert = formatted
if len(text_to_insert) > 50000:
    text_to_insert = text_to_insert[:50000] + "\n\n... [Content truncated for preview. Full content loaded.]"
dt.insert('1.0', text_to_insert)
t_end = time.time()
print(f"simulate tk insert (truncated): {t_end-t_start:.4f}s")

