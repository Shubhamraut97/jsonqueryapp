import json
import time
import re

def _navigate_path(obj, segments):
    current = obj
    matched = []
    for seg in segments:
        seg_lower = seg.lower()
        if isinstance(current, dict):
            found = False
            for key in current:
                if key.lower() == seg_lower:
                    current = current[key]
                    matched.append(key)
                    found = True
                    break
            if not found:
                for key in current:
                    if seg_lower in key.lower():
                        current = current[key]
                        matched.append(key)
                        found = True
                        break
            if not found:
                for key, val in current.items():
                    if isinstance(val, dict) and any(
                        seg_lower == k.lower() or seg_lower in k.lower()
                        for k in val
                    ):
                        for k2 in val:
                            if seg_lower == k2.lower() or seg_lower in k2.lower():
                                current = val[k2]
                                matched.extend([key, k2])
                                found = True
                                break
                        if found:
                            break
            if not found:
                return None, matched
        elif isinstance(current, list):
            try:
                idx = int(seg)
                current = current[idx]
                matched.append(seg)
            except (ValueError, IndexError):
                return None, matched
        else:
            return None, matched
    return current, matched

with open("TypeSense-Style-Delta-4690304.json", "r") as f:
    data = json.load(f)

print("Starting query benchmark...")
queries = ["Root", "Root dataModel repo", "Font_Style", "Anchor Embeddings", "NotThere"]
for q in queries:
    t0 = time.time()
    segments = re.split(r'[\s./]+', q.strip())
    result, matched = _navigate_path(data, [s for s in segments if s])
    t1 = time.time()
    
    if result is not None:
        formatted = json.dumps(result, indent=2) if isinstance(result, (dict, list)) else json.dumps(result)
        t2 = time.time()
        print(f"Query '{q}': Nav={t1-t0:.4f}s, JsonDump={t2-t1:.4f}s, TotalLen={len(formatted)}")
    else:
        print(f"Query '{q}': Nav={t1-t0:.4f}s (NOT FOUND)")

