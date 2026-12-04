from collections import Counter


def rank(roots, node_info):
    self_times = Counter()
    total_times = Counter()

    stack = [(root, frozenset()) for root in roots]

    while stack:
        node, keys_above = stack.pop()
        key, self_time, total_time, children = node_info(node)

        self_times[key] += self_time

        if key not in keys_above:
            total_times[key] += total_time

        children_keys_above = keys_above | {key}
        for child in children:
            stack.append((child, children_keys_above))

    sorted_frames = sorted(self_times.items(), key=lambda item: item[1], reverse=True)
    sorted_frames = [
        {
            'name': name,
            'file': file,
            'line': line,
            'self_time': self_time,
            'total_time': total_times[(name, file, line)]
        }
        for (name, file, line), self_time in sorted_frames
    ]
    return sorted_frames


def to_pct_rows(rows, samples):
    hotspot_rows = []
    for row in rows:
        hotspot_rows.append({
            'fn': row['name'],
            'file': row['file'],
            'line': row['line'],
            'self_pct': round(100 * row['self_time'] / samples, 2),
            'total_pct': round(100 * row['total_time'] / samples, 2)
        })
    return hotspot_rows
