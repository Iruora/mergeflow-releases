"""Prepare site/changelog.html for publishing.

Usage: python3 changelog.py site/changelog.html releases.json

releases.json is the output of `gh api repos/OWNER/REPO/releases`. A version
section (and its table-of-contents entry) is kept only once that version is a
published, non-prerelease GitHub release, so entries can be written before a
release goes out and appear by themselves when it is published. Empty
<time data-fill></time> tags get the release's publication date.
"""
import json
import re
import sys

MONTHS_EN = ['January', 'February', 'March', 'April', 'May', 'June', 'July',
             'August', 'September', 'October', 'November', 'December']
MONTHS_FR = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet',
             'août', 'septembre', 'octobre', 'novembre', 'décembre']


def date_html(day):
    y, m, d = (int(p) for p in day.split('-'))
    return (f'<time datetime="{day}"><span lang="en">{MONTHS_EN[m - 1]} {d}, {y}</span>'
            f'<span lang="fr">{d} {MONTHS_FR[m - 1]} {y}</span></time>')


def main(page_path, releases_path):
    with open(releases_path, encoding='utf-8') as f:
        releases = json.load(f)
    published = {
        r['tag_name'].lstrip('v'): (r.get('published_at') or '')[:10]
        for r in releases
        if not r.get('draft') and not r.get('prerelease') and r.get('published_at')
    }
    with open(page_path, encoding='utf-8') as f:
        page = f.read()

    kept, dropped = [], []

    def section(match):
        version = match.group(1)
        if version not in published:
            dropped.append(version)
            return ''
        kept.append(version)
        return match.group(0).replace('<time data-fill></time>', date_html(published[version]))

    page = re.sub(r'[ \t]*<section class="release" id="v[^"]*" data-version="([^"]+)">.*?</section>\n*',
                  section, page, flags=re.S)
    page = re.sub(r'[ \t]*<li data-version="([^"]+)">.*?</li>\n',
                  lambda m: m.group(0) if m.group(1) in published else '', page, flags=re.S)

    with open(page_path, 'w', encoding='utf-8') as f:
        f.write(page)
    print(f'Changelog: showing {", ".join(kept) or "nothing"}; not published yet: {", ".join(dropped) or "none"}')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
