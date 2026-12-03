#!/usr/bin/env python3
"""Regenerate tools/data/ds-data.json from the design-system submodule.

check-markup.py needs to know which attributes and classes the design system
itself knows about, and which of them it has deprecated. That lives in the
design system's TypeScript source, which is not available where a project
vendors page-builder without initialising its nested submodule. So it is read
here, once per submodule bump, and committed as data.

Reads:
  packages/model/source/attributes/names.ts   current + deprecated attribute names
  packages/*/source/**/*.ts                    attribute names read with
                                               get/has/removeAttribute('...')
  packages/model/source/slots/mapping.ts      current + deprecated slot names
  packages/styles/source/**/*.ts               deprecated class aliases

Usage:  python3 tools/update-ds-data.py [--check]
        --check  exit 1 if the committed data differs from the submodule
                 (run it after a bump; CLAUDE.md "Keeping critical.css in sync")
"""
import glob
import json
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DS = os.path.join(REPO, 'design-system', 'packages')
OUT = os.path.join(REPO, 'tools', 'data', 'ds-data.json')


def read(path):
    with open(path, encoding='utf-8') as fh:
        return fh.read()


def source_files(package):
    for f in glob.glob(os.path.join(DS, package, 'source', '**', '*.ts'),
                       recursive=True):
        if '.test.' in f or '__tests__' in f or f.endswith('.d.ts'):
            continue
        yield f


def attribute_names():
    names = read(os.path.join(DS, 'model', 'source', 'attributes', 'names.ts'))
    split = names.index('const deprecated')
    current_src = names[:split]
    deprecated_src = names[split:names.index('export const AttributeNames')]
    pattern = r":\s*'([a-zA-Z][\w-]*)'"
    current = set(re.findall(pattern, current_src))
    deprecated = set(re.findall(pattern, deprecated_src))

    read_literals = set()
    for package in ('model', 'components', 'elements', 'feeds', 'utilities'):
        for f in source_files(package):
            read_literals |= set(re.findall(
                r"(?:getAttribute|hasAttribute|removeAttribute)\(\s*['\"]"
                r"([a-zA-Z][\w-]*)['\"]", read(f)))
    # A name can be listed as deprecated generically and still be the current
    # API on one component (card-overlay type="image"); registry/ decides that
    # per component, so keep both lists as they are.
    return sorted(current), sorted(deprecated), sorted(read_literals - current)


def slot_names():
    src = read(os.path.join(DS, 'model', 'source', 'slots', 'mapping.ts'))
    start = src.index('const deprecated')
    end = src.index('};', start)
    pattern = r":\s*'([a-z][\w-]*)'"
    deprecated = set(re.findall(pattern, src[start:end]))
    everything = set(re.findall(pattern, src[:src.index('const SlotNames')]))
    # Slot names are also hard-coded per component (navigation, footer
    # columns), so collect [slot="..."] and createSlot literals too.
    for package in ('components', 'elements'):
        for f in source_files(package):
            text = read(f)
            everything |= set(re.findall(r'\[slot=\\?"([a-z][\w-]*)\\?"\]', text))
            everything |= set(re.findall(r"[A-Z_]+:\s*'([a-z][\w-]*)',", text)
                              ) if 'SLOTS' in text else set()
    return sorted(everything - deprecated), sorted(deprecated)


def deprecated_classes():
    aliases = {}
    for f in source_files('styles'):
        src = read(f)
        lines = src.splitlines()
        prefix = re.search(r"classNamePrefix\s*=\s*['`]([\w-]+)['`]", src)
        prefix = prefix.group(1) if prefix else None

        def resolve(expr):
            expr = expr.strip().strip('`\'",')
            if prefix:
                expr = expr.replace('${classNamePrefix}', prefix)
            return expr if re.fullmatch(r'umd-[\w-]+', expr) else None

        # Form 1:  /** @deprecated Use 'new' instead */  followed by 'old',
        for m in re.finditer(r"@deprecated Use '([^']+)' instead \*/\s*\n\s*"
                             r"'([\w-]+)'", src):
            aliases[m.group(2)] = {'use': m.group(1),
                                   'source': os.path.relpath(f, DS)}

        # Form 2:  className = `${classNamePrefix}-three`;
        #          deprecatedAliases.push('umd-grid-gap-three');
        for i, line in enumerate(lines):
            m = re.search(r"deprecatedAliases\.push\((.+)\);", line)
            if not m:
                continue
            olds = re.findall(r"'(umd-[\w-]+)'", m.group(1))
            replacement = None
            for j in list(range(i, max(i - 10, -1), -1)) + \
                    list(range(i + 1, min(i + 10, len(lines)))):
                c = re.search(r"className\s*=\s*(.+?);?$", lines[j])
                if c and 'deprecatedAliases' not in c.group(1):
                    replacement = resolve(c.group(1))
                    if replacement:
                        break
            for old in olds:
                if '[' in old:
                    continue
                aliases.setdefault(old, {
                    'use': replacement or '(see source)',
                    'source': os.path.relpath(f, DS)})
    return dict(sorted(aliases.items()))


def version():
    pkg = json.loads(read(os.path.join(DS, 'components', 'package.json')))
    return pkg['version']


def build():
    current, deprecated, other = attribute_names()
    slots_current, slots_deprecated = slot_names()
    return {
        '_meta': {
            'generated_by': 'tools/update-ds-data.py',
            'components_version': version(),
            'note': 'Generated from the design-system submodule. Do not edit '
                    'by hand; re-run the script after a submodule bump.',
        },
        'attributes': {
            'current': current,
            'deprecated': deprecated,
            'other_read': other,
        },
        'slots': {
            'current': slots_current,
            'deprecated': slots_deprecated,
        },
        'deprecated_classes': deprecated_classes(),
    }


def main(argv):
    if not os.path.isdir(DS):
        sys.exit('error: design-system submodule not found at ' + DS)
    data = build()
    text = json.dumps(data, indent=2) + '\n'
    if '--check' in argv:
        existing = read(OUT) if os.path.exists(OUT) else ''
        if existing != text:
            print('tools/data/ds-data.json is stale; run '
                  'python3 tools/update-ds-data.py')
            return 1
        print('tools/data/ds-data.json is current.')
        return 0
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as fh:
        fh.write(text)
    a = data['attributes']
    print(f"Wrote {os.path.relpath(OUT, REPO)} for components "
          f"{data['_meta']['components_version']}: "
          f"{len(a['current'])} current, {len(a['deprecated'])} deprecated, "
          f"{len(a['other_read'])} other attributes; "
          f"{len(data['slots']['current'])} slot names; "
          f"{len(data['deprecated_classes'])} deprecated classes.")
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
