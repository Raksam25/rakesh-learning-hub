#!/usr/bin/env python3
"""Check that every internal link and in-page anchor in the notes resolves.

Usage: python3 scripts/check_links.py [repo-root]    (exit 1 if anything is broken)

Headings are slugged the way index.html's githubSlug() does, so a link that
passes here also works on the published Docsify site and on GitHub.
Also checks that every document is listed in _sidebar.md.
"""
import collections, glob, os, re, sys

root = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..')
root = os.path.abspath(root)
FENCE = re.compile(r'^\s*(```|~~~)')


def slug(text, seen):
    text = re.sub(r'<[^>]+>', '', text)
    text = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', text)
    text = text.replace('`', '').strip().lower()
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'\s', '-', text)
    n = seen.get(text)
    seen[text] = 0 if n is None else n + 1
    return text if n is None else f'{text}-{n + 1}'


def prose_lines(text):
    """Yield (line_no, line) outside fenced code blocks."""
    fence = False
    for no, line in enumerate(text.split('\n'), 1):
        if FENCE.match(line):
            fence = not fence
            continue
        if not fence:
            yield no, line


files = sorted(glob.glob(os.path.join(root, '*.md')))
anchors, problems = {}, []
for f in files:
    base, seen, found = os.path.basename(f), {}, set()
    text = open(f, encoding='utf-8').read()
    for _, line in prose_lines(text):
        m = re.match(r'^#{1,6}\s+(.*?)\s*#*\s*$', line)
        if m:
            found.add(slug(m.group(1), seen))
    anchors[base] = found
    if sum(1 for l in text.split('\n') if FENCE.match(l)) % 2:
        problems.append(f'{base}: unclosed code fence')

for f in files:
    base = os.path.basename(f)
    for no, line in prose_lines(open(f, encoding='utf-8').read()):
        line = re.sub(r'`[^`]*`', '', line)
        for m in re.finditer(r'\]\(([^)\s]+)\)', line):
            href = m.group(1)
            if href.startswith(('http://', 'https://', 'mailto:', '/')):
                continue
            path, _, frag = href.partition('#')
            target = os.path.basename(path) if path else base
            if path and not os.path.exists(os.path.join(root, path)):
                problems.append(f'{base}:{no}: missing file {href}')
            elif frag and target in anchors and frag not in anchors[target]:
                problems.append(f'{base}:{no}: missing anchor {href}')

sidebar = open(os.path.join(root, '_sidebar.md'), encoding='utf-8').read()
listed = set(re.findall(r'\]\(([^)#\s]+\.md)\)', sidebar))
for f in files:
    b = os.path.basename(f)
    if b not in ('README.md', '_sidebar.md') and b not in listed:
        problems.append(f'{b}: not listed in _sidebar.md')

print('\n'.join(problems) if problems else 'OK: all links and anchors resolve')
print(f'{len(files)} files, {len(problems)} problem(s)')
sys.exit(1 if problems else 0)
