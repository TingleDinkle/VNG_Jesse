import re


def parse_archive(text: str) -> list[dict]:
    if not text or not text.strip():
        return []

    lines = text.split('\n')
    result = []
    heading_stack = []          # [(level, full_title), ...]
    roman_letter_l1_active = False
    current_content = []

    # Prefix: one or more alphanumeric segments each ending with '.'
    HEADING_RE = re.compile(r'^((?:[A-Za-z0-9]+\.)+)\s+(.*\S)')

    def breadcrumb():
        return " > ".join(t for _, t in heading_stack)

    def flush():
        nonlocal current_content
        text_block = '\n'.join(current_content).strip()
        if text_block:
            result.append({"breadcrumb": breadcrumb(), "content": text_block})
        current_content = []

    def compute_level(prefix):
        segs = prefix.rstrip('.').split('.')
        level = len(segs)
        if segs[0].isdigit() and roman_letter_l1_active:
            level += 1
        return level

    for raw_line in lines:
        stripped = raw_line.lstrip('#').strip()

        if stripped.startswith('|'):
            current_content.append(stripped)
            continue

        if not stripped:
            if current_content:
                current_content.append('')
            continue

        m = HEADING_RE.match(stripped)
        if m:
            prefix = m.group(1)
            level = compute_level(prefix)
            full_title = stripped

            flush()

            while heading_stack and heading_stack[-1][0] >= level:
                heading_stack.pop()
            heading_stack.append((level, full_title))

            segs = prefix.rstrip('.').split('.')
            if level == 1 and not segs[0].isdigit():
                roman_letter_l1_active = True
            elif level == 1:
                roman_letter_l1_active = False
        else:
            current_content.append(stripped)

    flush()
    return result


# ────────── Verification ──────────
if __name__ == "__main__":
    trial1 = """I. Chapter 1
# 1. The Forest Gate
Some forest content here.
### 1.1. The Silver Key
The key glimmers.
##### 1.1.1. The Inscription
Ancient runes carved.
## 2. The Frozen Lake
Ice everywhere."""

    trial2 = """# I. THE TOWER
##### I.1. The Observatory
Stars visible.
## II. THE COLLAPSE
Everything falls."""

    edge_empty = ""
    edge_content_before = """Some orphan text.
I. First Heading
Body here."""

    print("=== TRIAL 1 ===")
    for d in parse_archive(trial1):
        print(f"  breadcrumb: {d['breadcrumb']!r}")
        print(f"  content:    {d['content']!r}\n")

    print("=== TRIAL 2 ===")
    for d in parse_archive(trial2):
        print(f"  breadcrumb: {d['breadcrumb']!r}")
        print(f"  content:    {d['content']!r}\n")

    print("=== EDGE: EMPTY ===")
    print(f"  result: {parse_archive(edge_empty)}\n")

    print("=== EDGE: CONTENT BEFORE HEADING ===")
    for d in parse_archive(edge_content_before):
        print(f"  breadcrumb: {d['breadcrumb']!r}")
        print(f"  content:    {d['content']!r}\n")
