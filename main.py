import json
import re
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk

# ──────────────────────────── App class ─────────────────────────────────


class JSONQueryApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("JSON Query App")
        self.geometry("1400x720")
        self.minsize(1100, 600)
        self.configure(bg="#1e1e2e")

        self.parsed_data: dict | None = None
        self.parsed_json = None
        self.raw_json: str = ""

        self._build_styles()
        self._build_ui()

    # ────── Styles ──────

    def _build_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure("TFrame", background="#1e1e2e")
        style.configure(
            "Header.TLabel",
            background="#1e1e2e",
            foreground="#cdd6f4",
            font=("Helvetica", 13, "bold"),
        )
        style.configure(
            "Status.TLabel",
            background="#181825",
            foreground="#a6adc8",
            font=("Helvetica", 10),
        )
        style.configure(
            "Accent.TButton",
            background="#89b4fa",
            foreground="#1e1e2e",
            font=("Helvetica", 11, "bold"),
            padding=(12, 6),
        )
        style.map(
            "Accent.TButton",
            background=[("active", "#74c7ec"), ("disabled", "#45475a")],
        )
        style.configure(
            "Secondary.TButton",
            background="#45475a",
            foreground="#cdd6f4",
            font=("Helvetica", 10),
            padding=(10, 5),
        )
        style.map(
            "Secondary.TButton",
            background=[("active", "#585b70")],
        )

    # ────── UI layout ──────

    def _build_ui(self):
        # ── Top bar ──
        top = ttk.Frame(self)
        top.pack(fill="x", padx=16, pady=(12, 0))
        ttk.Label(
            top,
            text="JSON Query App",
            style="Header.TLabel",
            font=("Helvetica", 16, "bold"),
        ).pack(side="left")

        # ── Paned window (left / right) ──
        pane = ttk.PanedWindow(self, orient="horizontal")
        pane.pack(fill="both", expand=True, padx=16, pady=12)

        # ── Left: JSON input ──
        left = ttk.Frame(pane)
        pane.add(left, weight=1)

        lbl_bar = ttk.Frame(left)
        lbl_bar.pack(fill="x", pady=(0, 6))
        ttk.Label(lbl_bar, text="JSON Input", style="Header.TLabel").pack(side="left")
        ttk.Button(
            lbl_bar,
            text="Load File",
            style="Secondary.TButton",
            command=self._load_file,
        ).pack(side="right", padx=(6, 0))
        ttk.Button(
            lbl_bar,
            text="Paste Sample",
            style="Secondary.TButton",
            command=self._paste_sample,
        ).pack(side="right")

        self.json_input = scrolledtext.ScrolledText(
            left,
            wrap="word",
            font=("Menlo", 11),
            bg="#181825",
            fg="#cdd6f4",
            insertbackground="#cdd6f4",
            relief="flat",
            bd=0,
            padx=10,
            pady=10,
        )
        self.json_input.pack(fill="both", expand=True)
        self.json_input.bind(
            "<Key>", lambda e: setattr(self, "_current_loaded_content", None)
        )

        btn_bar = ttk.Frame(left)
        btn_bar.pack(fill="x", pady=(8, 0))
        self.parse_btn = ttk.Button(
            btn_bar,
            text="Parse JSON",
            style="Accent.TButton",
            command=self._on_parse,
        )
        self.parse_btn.pack(fill="x")

        # ── Right: Query panel ──
        right = ttk.Frame(pane)
        pane.add(right, weight=1)

        ttk.Label(right, text="Query Topics", style="Header.TLabel").pack(
            anchor="w", pady=(0, 6)
        )

        query_bar = ttk.Frame(right)
        query_bar.pack(fill="x", pady=(0, 8))

        self.query_entry = tk.Entry(
            query_bar,
            font=("Menlo", 12),
            bg="#181825",
            fg="#cdd6f4",
            insertbackground="#cdd6f4",
            relief="flat",
            bd=0,
        )
        self.query_entry.pack(side="left", fill="x", expand=True, ipady=6, padx=(0, 6))
        self.query_entry.bind("<Return>", lambda e: self._on_query())

        self.query_btn = ttk.Button(
            query_bar,
            text="Search",
            style="Accent.TButton",
            command=self._on_query,
        )
        self.query_btn.pack(side="right")
        self.query_btn.state(["disabled"])

        res_lbl_frame = ttk.Frame(right)
        res_lbl_frame.pack(fill="x", pady=(0, 4))
        ttk.Label(res_lbl_frame, text="Results", style="Header.TLabel").pack(
            side="left"
        )
        ttk.Label(
            res_lbl_frame,
            text="(Double-click a match to copy its full object)",
            style="Status.TLabel",
        ).pack(side="left", padx=(8, 0))

        self.result_box = scrolledtext.ScrolledText(
            right,
            wrap="word",
            font=("Menlo", 11),
            bg="#181825",
            fg="#a6e3a1",
            insertbackground="#cdd6f4",
            relief="flat",
            bd=0,
            padx=10,
            pady=10,
            state="disabled",
        )
        self.result_box.pack(fill="both", expand=True)
        self.result_box.bind("<Double-Button-1>", self._on_result_double_click)

        # ── Topics list label ──
        self.topics_label = ttk.Label(
            right,
            text="",
            style="Status.TLabel",
            wraplength=480,
        )
        self.topics_label.pack(fill="x", pady=(6, 0))

        # ── Far Right: Copied Object Sidebar ──
        far_right = ttk.Frame(pane)
        pane.add(far_right, weight=1)

        ttk.Label(far_right, text="Copied Object", style="Header.TLabel").pack(
            anchor="w", pady=(0, 4)
        )

        self.sidebar_box = scrolledtext.ScrolledText(
            far_right,
            wrap="word",
            font=("Menlo", 11),
            bg="#181825",
            fg="#89b4fa",
            insertbackground="#cdd6f4",
            relief="flat",
            bd=0,
            padx=10,
            pady=10,
            state="disabled",
        )
        self.sidebar_box.pack(fill="both", expand=True)

        # ── Status bar ──
        self.status = ttk.Label(self, text="Ready", style="Status.TLabel")
        self.status.pack(fill="x", padx=16, pady=(0, 10))

    # ────── Actions ──────

    def _load_file(self):
        path = filedialog.askopenfilename(
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if path:
            try:
                with open(path, "r", encoding="utf-8") as f:
                    content = f.read()

                self.json_input.delete("1.0", "end")
                if len(content) > 50000:
                    preview = (
                        content[:50000]
                        + "\n\n... [JSON is too large to display entirely. Truncated for UI performance. Full document is loaded in memory for parsing.]"
                    )
                    self.json_input.insert("1.0", preview)
                else:
                    self.json_input.insert("1.0", content)

                self._current_loaded_content = content
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load file:\n{e}")

    def _paste_sample(self):
        sample = json.dumps(
            {
                "project": "Smart Home System",
                "version": "2.1",
                "modules": {
                    "lighting": {
                        "description": "Controls all smart lights in the house",
                        "protocols": ["Zigbee", "WiFi"],
                        "rooms": ["living_room", "bedroom", "kitchen"],
                        "features": ["dimming", "color_change", "scheduling"],
                    },
                    "security": {
                        "description": "Home security and surveillance system",
                        "cameras": 8,
                        "sensors": ["motion", "door", "window", "smoke"],
                        "features": ["live_feed", "alerts", "recording"],
                    },
                    "climate": {
                        "description": "HVAC and temperature management",
                        "zones": 4,
                        "features": [
                            "auto_schedule",
                            "energy_saving",
                            "remote_control",
                        ],
                    },
                },
                "integrations": ["Google Home", "Alexa", "HomeKit"],
                "pricing": {"basic": 29.99, "premium": 79.99, "enterprise": "custom"},
            },
            indent=2,
        )
        self.json_input.delete("1.0", "end")
        self.json_input.insert("1.0", sample)
        self._current_loaded_content = None

    # ────── Parse (native Python — instant) ──────

    def _extract_topics(self, obj, prefix=""):
        """Recursively extract all keys/topics from a JSON object."""
        topics = {}
        if isinstance(obj, dict):
            for key, value in obj.items():
                full_key = f"{prefix}.{key}" if prefix else key
                if isinstance(value, dict):
                    topics[full_key] = {
                        k: (
                            type(v).__name__
                            if not isinstance(v, (dict, list))
                            else f"{type(v).__name__}({len(v)})"
                        )
                        for k, v in value.items()
                    }
                    topics.update(self._extract_topics(value, full_key))
                elif isinstance(value, list):
                    topics[full_key] = value
                else:
                    topics[full_key] = value
        return topics

    def _on_parse(self):
        if getattr(self, "_current_loaded_content", None) is not None:
            raw = self._current_loaded_content
        else:
            raw = self.json_input.get("1.0", "end").strip()

        if not raw:
            messagebox.showwarning("Empty", "Paste or load some JSON first.")
            return
        # Validate JSON
        try:
            data = json.loads(raw)
        except json.JSONDecodeError as e:
            messagebox.showerror("Invalid JSON", f"JSON parse error:\n{e}")
            return

        self.raw_json = raw
        self.parsed_json = data

        # Extract topics instantly with Python
        self.topics = self._extract_topics(data)
        self.parsed_data = {"raw_json": raw, "topics": self.topics}

        # Build summary display
        lines = []
        max_summary_lines = 1000
        topics_items = list(self.topics.items())

        for i, (key, val) in enumerate(topics_items[:max_summary_lines], 1):
            if isinstance(val, dict):
                preview = ", ".join(f"{k}" for k in list(val.keys())[:4])
                lines.append(
                    f"{i}. {key}: {{  {preview}{'...' if len(val) > 4 else ''}  }}"
                )
            elif isinstance(val, list):
                preview_parts = []
                for v in val[:3]:
                    v_str = str(v)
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

        if len(topics_items) > max_summary_lines:
            lines.append(
                f"\n... and {len(topics_items) - max_summary_lines} more topics hidden for preview performance."
            )

        summary = "\n".join(lines)
        self._set_result(
            f"Parsed successfully. Found {len(self.topics)} topics:\n\n{summary}"
        )
        topic_names = ", ".join(list(self.topics.keys())[:8])
        self.topics_label.configure(
            text=f"Topics: {topic_names}{'...' if len(self.topics) > 8 else ''}"
        )
        self.query_btn.state(["!disabled"])
        self._set_status("JSON parsed. You can now query specific topics.")

    # ────── Query (instant, Python-based) ──────

    def _navigate_path(self, obj, segments: list[str]):
        """Walk into nested JSON using path segments. Returns (value, matched_path)."""
        current = obj
        matched = []
        for seg in segments:
            seg_lower = seg.lower()
            if isinstance(current, dict):
                # Exact match first
                found = False
                for key in current:
                    if key.lower() == seg_lower:
                        current = current[key]
                        matched.append(key)
                        found = True
                        break
                if not found:
                    # Partial match
                    for key in current:
                        if seg_lower in key.lower():
                            current = current[key]
                            matched.append(key)
                            found = True
                            break
                if not found:
                    # Search one level deeper (skip intermediate nesting)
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

    def _fuzzy_search(self, obj, query_words: list[str], path=""):
        """Fuzzy search: find any key/value containing ALL query words."""
        results = {}
        if isinstance(obj, dict):
            for key, value in obj.items():
                full_path = f"{path}.{key}" if path else key
                key_lower = key.lower()
                if all(w in key_lower for w in query_words):
                    results[full_path] = value
                elif isinstance(value, str) and all(
                    w in value.lower() for w in query_words
                ):
                    results[full_path] = value
                if isinstance(value, (dict, list)):
                    results.update(self._fuzzy_search(value, query_words, full_path))
        elif isinstance(obj, list):
            for i, item in enumerate(obj):
                if isinstance(item, (dict, list)):
                    results.update(
                        self._fuzzy_search(item, query_words, f"{path}[{i}]")
                    )
                elif isinstance(item, str) and all(
                    w in item.lower() for w in query_words
                ):
                    results[path] = obj
                    break
        return results

    def _on_query(self):
        query = self.query_entry.get().strip()
        if not query:
            return
        if not self.parsed_data:
            messagebox.showinfo(
                "Parse first", "Please parse a JSON document before querying."
            )
            return

        self._set_status(f"Querying: {query}")

        segments = re.split(r"[\s./]+", query.strip())
        segments = [s for s in segments if s]

        # Strategy 1: Navigate as a path (e.g. "datasync type" -> products.datasync.type)
        result, matched_path = self._navigate_path(self.parsed_json, segments)
        if result is not None:
            path_str = " > ".join(matched_path)
            formatted = (
                json.dumps(result, indent=2)
                if isinstance(result, (dict, list))
                else json.dumps(result)
            )
            if len(formatted) > 50000:
                formatted = (
                    formatted[:50000]
                    + "\n\n... [Result truncated for UI performance. To view full data, consider saving to a file.]"
                )
            self._set_result(
                f"Query: {query}\nPath:  {path_str}\n{'─' * 50}\n\n{formatted}"
            )
            self._set_status(f"Found: {path_str}")
            return

        # Strategy 2: Fuzzy search across all keys/values
        query_words = [s.lower() for s in segments]
        fuzzy_results = self._fuzzy_search(self.parsed_json, query_words)
        if fuzzy_results:
            formatted = json.dumps(fuzzy_results, indent=2)
            if len(formatted) > 50000:
                formatted = (
                    formatted[:50000]
                    + "\n\n... [Result truncated for UI performance. To view full data, consider saving to a file.]"
                )
            self._set_result(
                f"Query: {query}\n"
                f"Matches: {len(fuzzy_results)} found\n"
                f"{'─' * 50}\n\n"
                f"{formatted}"
            )
            self._set_status(f"Found {len(fuzzy_results)} match(es).")
            return

        # Strategy 3: Single-word search across all keys at any depth
        all_matches = {}

        def _deep_search(obj, path=""):
            if isinstance(obj, dict):
                for key, value in obj.items():
                    fp = f"{path}.{key}" if path else key
                    if any(w in key.lower() for w in query_words):
                        all_matches[fp] = value
                    if isinstance(value, (dict, list)):
                        _deep_search(value, fp)
            elif isinstance(obj, list):
                for i, item in enumerate(obj):
                    if isinstance(item, (dict, list)):
                        _deep_search(item, f"{path}[{i}]")

        _deep_search(self.parsed_json)
        if all_matches:
            formatted = json.dumps(all_matches, indent=2)
            if len(formatted) > 50000:
                formatted = (
                    formatted[:50000]
                    + "\n\n... [Result truncated for UI performance. To view full data, consider saving to a file.]"
                )
            self._set_result(
                f"Query: {query}\n"
                f"Matches: {len(all_matches)} found\n"
                f"{'─' * 50}\n\n"
                f"{formatted}"
            )
            self._set_status(f"Found {len(all_matches)} match(es).")
            return

        # Nothing found
        self._set_result(
            f"Query: {query}\n"
            f"{'─' * 50}\n\n"
            f"No matching topic found in the JSON.\n\n"
            f"Try queries like:\n"
            f"    - A single key name:   engineering\n"
            f"    - A path:              datasync type\n"
            f"    - Nested value:        marketing head\n"
            f"    - Deep path:           engineering tech_stack"
        )
        self._set_status("No results found.")

    # ────── Helpers ──────

    def _set_status(self, text: str):
        self.status.configure(text=text)

    def _set_result(self, text: str):
        self.result_box.configure(state="normal")
        self.result_box.delete("1.0", "end")
        self.result_box.insert("1.0", text)
        self.result_box.configure(state="disabled")

    def _on_result_double_click(self, event):
        if not self.parsed_json:
            return

        line_idx = self.result_box.index(f"@{event.x},{event.y} linestart")
        line = self.result_box.get(line_idx, f"{line_idx} lineend")

        # Look for a path string in quotes at start of JSON key: "Some.Path[0].Key":
        match = re.search(r'"([^"]+)"\s*:', line)
        if not match:
            return

        full_path = match.group(1)

        parts = re.findall(r"[^.\[\]]+", full_path)
        if not parts:
            return

        # Get the parent object of the matched path
        parent_parts = parts[:-1]
        if not parent_parts:
            return  # Skip top-level keys to avoid copying the entire file unintentionally

        current = self.parsed_json
        for p in parent_parts:
            if isinstance(current, dict) and p in current:
                current = current[p]
            elif isinstance(current, list) and p.isdigit():
                try:
                    current = current[int(p)]
                except IndexError:
                    current = None
                    break
            else:
                current = None
                break

        if current is not None:
            try:
                obj_str = json.dumps(current, indent=2)
                self.clipboard_clear()
                self.clipboard_append(obj_str)

                self.sidebar_box.configure(state="normal")
                self.sidebar_box.delete("1.0", "end")
                self.sidebar_box.insert("1.0", obj_str)
                self.sidebar_box.configure(state="disabled")

                self._set_status(f"Copied object for '{full_path}'!")
            except Exception as e:
                messagebox.showerror(
                    "Error", f"Failed to copy object:\n{e}", parent=self
                )


# ────────────────────────────── Main ────────────────────────────────────

if __name__ == "__main__":
    app = JSONQueryApp()
    app.mainloop()
