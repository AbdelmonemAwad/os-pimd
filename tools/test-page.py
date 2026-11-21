#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Copyright (c) 2026 Abdelmonem Awad <eg2@live.com>
"""The page (views/OPNsense/Pimd/index.volt): its script and its markup in step, and the script parsed by
node with Volt's lang._() calls put in as the strings they give.

What is checked: the script parses; every element the script names by its id is in the markup, and every
tab link has its pane; the API paths the script calls are actions the controllers have - the grid's six
on the settings controller, show and reconfigure on the service one; every status.py table the page fills
has its table in the markup with as many headings as the script has columns; and no row value of pimd's
reaches the page through .html().

    python3 tools/test-page.py"""
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, 'src', 'opnsense', 'mvc', 'app', 'views', 'OPNsense', 'Pimd', 'index.volt')
API = os.path.join(ROOT, 'src', 'opnsense', 'mvc', 'app', 'controllers', 'OPNsense', 'Pimd', 'Api')

failures = 0
checks = 0


def check(name, got, want):
    global failures, checks
    checks += 1
    ok = got == want
    failures += 0 if ok else 1
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', name, '' if ok else ' - got %r, want %r' % (got, want)))


text = open(PAGE, encoding='utf-8').read()
script = text.split('<script>', 1)[1].split('</script>', 1)[0]
markup = text.split('</script>', 1)[1]

# Volt's lang._('...') put in as the plain string, escaped for the JavaScript string it sits in
volt = re.compile(r"\{\{\s*lang\._\('((?:[^'\\]|\\.)*)'\)\s*\}\}")
js = volt.sub(lambda m: m.group(1).replace("\\'", "'").replace('"', '\\"'), script)

node = shutil.which('node')
if node is None:
    print('FAIL node is not installed, so the page\'s script cannot be parsed')
    sys.exit(1)
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'page.js')
    with open(path, 'w', encoding='utf-8') as handle:
        handle.write(js)
    done = subprocess.run([node, '--check', path], capture_output=True, text=True)
    check('the script parses', (done.returncode, done.stderr.strip()[:300]), (0, ''))

ids = set(re.findall(r'\bid="([^"]+)"', markup))
# ids the partials make: the form's progress mark beside its Apply, the dialog and the form
ids |= {'frm_general', 'frm_general_progress', 'applyAct', 'DialogInterface'}
named = set(re.findall(r"\$\('#([\w-]+)'\)", script)) | set(re.findall(r"'#([\w-]+)'", script))
check('every element the script names is in the markup', sorted(named - ids), [])
tabs = re.findall(r'data-toggle="tab" href="#([\w-]+)"', markup)
check('every tab has its pane', sorted(t for t in tabs if t not in ids), [])

# the API the script calls, against the controllers' actions
called = set(re.findall(r"/api/pimd/(\w+)/(\w+)", script))
actions = set()
for name in os.listdir(API):
    controller = name[:-len('Controller.php')].lower()
    body = open(os.path.join(API, name), encoding='utf-8').read()
    for action in re.findall(r'public function (\w+)Action\(', body):
        actions.add((controller, re.sub(r'(?<!^)([A-Z])', lambda m: '_' + m.group(1).lower(), action)))
# what OPNsense's base controllers give: get and set of the settings, OPNsense's service actions
actions |= {('settings', 'get'), ('settings', 'set'), ('service', 'status'), ('service', 'start'), ('service', 'stop'),
            ('service', 'restart')}
check('every API path the script calls is an action of the controllers', sorted(called - actions), [])
check('...the grid\'s six and the service\'s show and reconfigure among them',
      sorted(a for a in called if a[0] == 'service'), [('service', 'reconfigure'), ('service', 'show')])

# each status.py table the page fills: its table in the markup, one heading for each column
spec = importlib.util.spec_from_file_location('status', os.path.join(ROOT, 'src', 'opnsense', 'scripts', 'pimd', 'status.py'))
status = importlib.util.module_from_spec(spec)
spec.loader.exec_module(status)
found = re.findall(r"'(\w+)': \['#([\w-]+)', \[([^\]]*)\]\]", script)
filled = {name: target for name, target, _ in found}
filled_cols = {name: len([c for c in cols.split(',') if c.strip()]) for name, _, cols in found}
check('the page fills every table status.py gives', sorted(filled), sorted(t[0] for t in status.TABLES))
for name, target in sorted(filled.items()):
    table = re.search(r'<table id="%s".*?</table>' % re.escape(target), markup, re.S)
    headings = len(re.findall(r'<th>', table.group(0))) if table else None
    check('%s: its table, a heading for each of its %d columns' % (name, filled_cols[name]), headings, filled_cols[name])

check('no value of pimd\'s set with .html()', re.findall(r'\.html\((?!value)', script), [])

print('%d of %d checks failed' % (failures, checks) if failures else '%d checks passed' % checks)
sys.exit(1 if failures else 0)
