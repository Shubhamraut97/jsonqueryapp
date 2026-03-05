import json
data = {
    "large_list": [{"id": i, "data": "A" * 1000} for i in range(10000)],
    "large_dict": {f"key_{i}": "B" * 1000 for i in range(10000)}
}
with open("large.json", "w") as f:
    json.dump(data, f)
