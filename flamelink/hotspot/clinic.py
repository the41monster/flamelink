import json

from flamelink.hotspot.common import rank, to_pct_rows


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


def clinic_node_info(node):
    key = (node["functionName"], node["fileName"], node["lineNumber"])
    children = node.get("children", [])
    return key, node["onStackTop"]["base"], node["value"], children


def rank_clinic_hotspots(root: dict) -> list[dict]:
    # The root is a container, not a function, so the walk starts at its children
    roots = root.get("children", [])
    sorted_frames = rank(roots, clinic_node_info)
    return sorted_frames


def clinic_hotspots(html_path: str) -> list[dict]:
    root = parse_clinic_report(html_path)
    rows = rank_clinic_hotspots(root)
    samples = root["value"]
    if samples == 0:
        raise ValueError(f"{html_path!r} has 0 samples in its root frame")

    hotspot_rows = to_pct_rows(rows, samples)
    return hotspot_rows
