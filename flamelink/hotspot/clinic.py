import json

from collections import Counter


def read_clinic_report(html_path: str) -> str:
    with open(html_path, 'r', encoding='utf-8') as f:
        content = f.read()
    return content


def parse_clinic_report(html_path: str) -> dict:
    content = read_clinic_report(html_path)
    marker = '"merged":{'
    idx = content.find(marker)
    if idx == -1:
        raise ValueError("Could not find the merged data in the clinic report.")

    start_idx = idx + len(marker) - 1
    depth = 0
    in_string = False
    escaped = False

    for i in range(start_idx, len(content)):
        ch = content[i]

        if in_string:
            if escaped:
                escaped = False
            elif ch == '\\':
                escaped = True
            elif ch == '"':
                in_string = False
            continue

        if ch == '"':
            in_string = True
        elif ch == '{':
            depth += 1
        elif ch == '}':
            depth -= 1
            if depth == 0:
                return json.loads(content[start_idx:i + 1])

    raise ValueError("Could not parse the merged data in the clinic report.")


def rank_clinic_hotspots(root: dict) -> list[dict]:
    self_times = Counter()
    total_times = Counter()
    # The root is a container, not a function, so the walk starts at its children
    stack = [(child, frozenset()) for child in root.get("children", [])]
    while stack:
        node, keys_above = stack.pop()
        key = (node["functionName"], node["fileName"], node["lineNumber"])
        children = node.get("children", [])
        self_times[key] += node["onStackTop"]["base"]
        if key not in keys_above:
            total_times[key] += node["value"]
        stack.extend([(child, keys_above | {key}) for child in children])
    
    sorted_frames = sorted(self_times.items(), key=lambda item: item[1], reverse=True)
    sorted_frames = [
        {
            'name': name,
            'file': file,
            'line': line,
            'self_time': self_time,
            'total_time': total_times[(name, file, line)]
        } for (name, file, line), self_time in sorted_frames]
    return sorted_frames


def clinic_hotspots(html_path: str) -> list[dict]:
    root = parse_clinic_report(html_path)
    rows = rank_clinic_hotspots(root)
    samples = root["value"]
    if samples == 0:
        raise ValueError(f"{html_path!r} has 0 samples in its root frame")

    hotspot_rows = []
    for row in rows:
        hotspot_rows.append({
            'fn': row['name'],
            'file': row['file'],
            'line': row['line'],
            'self_pct': round(100 * row['self_time'] / samples, 2),
            'total_pct': round(100 * row['total_time'] / samples, 2),
        })

    return hotspot_rows
