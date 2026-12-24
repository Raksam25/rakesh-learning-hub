#!/usr/bin/env python3
"""Refresh the numbers in README.md so they stop going stale.

Usage: python3 scripts/readme_stats.py [--check]

Updates, from the files on disk:
  * "Roughly N lines across M documents" and "all M docs" in the intro/sidebar row
  * the "N lines" part of every Size cell in the contents tables
  * the "N sections" part of the SDET_Domain_* rows (numbered "## N." headings)
Other cells ("24 topics", "3 tiers, 66 groups", ...) are hand-written and left alone.
With --check, changes nothing and exits 1 if README.md is out of date.
"""
import glob, os, re, sys

root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
readme_path = os.path.join(root, 'README.md')
readme = open(readme_path, encoding='utf-8').read()
docs = [f for f in sorted(glob.glob(os.path.join(root, '*.md')))
        if os.path.basename(f) not in ('README.md', '_sidebar.md')]


def lines(f):
    return open(f, encoding='utf-8').read().count('\n') + 1


def fmt(n):
    return f'{n:,}' if n < 1000 else f'{n / 1000:.1f}k'


def numbered_sections(f):
    return len(re.findall(r'^## \d+\.', open(f, encoding='utf-8').read(), re.M))


total = sum(lines(f) for f in docs)
new = re.sub(r'Roughly [\d,]+ lines across \d+ documents',
             f'Roughly {round(total, -2):,} lines across {len(docs)} documents', readme)
new = re.sub(r'all \d+ docs', f'all {len(docs)} docs', new)


def row(m):
    name, cells = m.group(1), m.group(0)
    f = os.path.join(root, name)
    if not os.path.exists(f):
        return cells
    cells = re.sub(r'\| [\d.,k]+ lines', f'| {fmt(lines(f))} lines', cells)
    if name.startswith('SDET_Domain_'):
        cells = re.sub(r', \d+ sections? \|$', f', {numbered_sections(f)} sections |', cells)
    return cells


new = re.sub(r'^\| \[`([^`]+\.md)`\].*\|$', row, new, flags=re.M)
if '--check' in sys.argv:
    print('README.md is up to date' if new == readme else 'README.md is out of date: run scripts/readme_stats.py')
    sys.exit(0 if new == readme else 1)
open(readme_path, 'w', encoding='utf-8').write(new)
print('README.md updated' if new != readme else 'README.md already up to date')
