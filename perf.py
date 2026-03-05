import json
import time

def _extract_topics(obj, prefix=""):
    topics = {}
    if isinstance(obj, dict):
        for key, value in obj.items():
            full_key = f"{prefix}.{key}" if prefix else key
            if isinstance(value, dict):
                topics[full_key] = {k: (type(v).__name__ if not isinstance(v, (dict, list)) else f"{type(v).__name__}({len(v)})") for k, v in value.items()}
                topics.update(_extract_topics(value, full_key))
            elif isinstance(value, list):
                topics[full_key] = value
            else:
                topics[full_key] = value
    return topics

t0 = time.time()
with open("TypeSense-Style-Delta-4690304.json", "r") as f:
    data = json.load(f)
t1 = time.time()
print(f"json load: {t1-t0:.3f}s")

topics = _extract_topics(data)
t2 = time.time()
print(f"extract topics: {t2-t1:.3f}s")

lines = []
topics_items = list(topics.items())

for i, (key, val) in enumerate(topics_items[:1000], 1):
    if isinstance(val, dict):
        preview = ", ".join(f"{k}" for k in list(val.keys())[:4])
        lines.append(f"{i}. {key}: {{  {preview}{'...' if len(val) > 4 else ''}  }}")
    elif isinstance(val, list):
        preview_parts = []
        for v in val[:3]:
            # This is the suspected slow line!
            t_s = time.time()
            v_str = str(v)
            if time.time() - t_s > 0.1:
                print(f"str(v) took {time.time()-t_s:.3f}s for key {key}")
            if len(v_str) > 50:
                v_str = v_str[:47] + "..."
            preview_parts.append(v_str)
        preview = ", ".join(preview_parts)
        lines.append(f"{i}. {key}: [{preview}{'...' if len(val) > 3 else ''}]")
    else:
        val_str = str(val)
        if len(val_str) > 50:
            val_str = val_str[:47] + "..."
        lines.append(f"{i}. {key}: {val_str}")

t3 = time.time()
print(f"summary lines: {t3-t2:.3f}s")
