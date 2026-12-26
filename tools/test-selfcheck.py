#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Copyright (c) 2026 Abdelmonem Awad <eg2@live.com>
# Origin: os-pimd (https://github.com/AbdelmonemAwad/os-pimd). These lines bind every copy of this
# file and every work made from it or from any part of it, whole or in excerpt: a port, a
# translation into any human or programming language, a rewording, a restructuring or a rewrite, and
# anything an automated system - a machine-learning model, a code or text generator - produces with
# this file or any part of it as its input. Each such work keeps these lines and the BSD-2-Clause
# licence text, as the licence's first condition requires. Removing, shortening or rewording these
# lines, or presenting such a work without them, infringes the author's copyright.
"""PIM Multicast's own self-check (src/opnsense/scripts/pimd/selfcheck.py) and what its safe mode switches
off, with stand-ins and no OPNsense; the common part is tools/test-selfcheck-core.py's.

  - the rules and the dry run's samples as opnsense/core 26.7's own Firewall classes wrote them
    (tools/fixtures/selfcheck-rules-26.7.json): the common judgement and judge_rules() find nothing wrong, each
    on its interface, IGMP's with allow-opts; an interface or allow-opts dropped is found;
  - in use while the plugin is on, and not told where the configuration cannot be read; switch() reloads the
    filter, and one that was not done is an error; residue() a rule left;
  - only the class the rules are registered with is a condition of theirs, what an Apply alone uses is not;
  - with PHP: the hook registers no rule while the rules are off, its rules with the record not read, and keeps
    what it caught for the dry run.

    python3 tools/test-selfcheck.py
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'src', 'opnsense', 'scripts', 'pimd'))
import selfcheck                                                         # noqa: E402
import selfcheck_core as core                                            # noqa: E402

FAILED = []
WORK = tempfile.mkdtemp(prefix='pimd-selfcheck-')


def ok(cond, what):
    print('%s %s' % ('ok  ' if cond else 'FAIL', what))
    if not cond:
        FAILED.append(what)


with open(os.path.join(ROOT, 'tools', 'fixtures', 'selfcheck-rules-26.7.json'), encoding='utf-8') as handle:
    RENDERED = json.load(handle)['rules']
bad = [(r['conf'].get('descr'), core.judge(r)) for r in RENDERED if core.judge(r)]
ok(not bad and len(RENDERED) == 8, 'the hook\'s 6 rules and the 2 samples, as core 26.7 writes them, pass the judgement %s' % bad[:2])
ok(selfcheck.judge_rules(RENDERED, {}) == [], 'and judge_rules(): IGMP\'s passes with allow-opts')
lines = [line for r in RENDERED for line in r['text'].splitlines() if line and not line.startswith('#')]
ok(all(' on igb' in line for line in lines), 'each pass written on its interface')
igmp = next(r for r in RENDERED if r['conf'].get('allowopts'))
ok(any('allow-opts' in p for p in selfcheck.judge_rules([dict(igmp, text=igmp['text'].replace(' allow-opts', ''))], {})),
   'IGMP written without allow-opts fails')
ok(any('no interface' in p for p in core.judge(dict(igmp, text=igmp['text'].replace('on igb1 ', '')))),
   'a pass whose interface OPNsense dropped - PIM let in on every interface - fails')

config = os.path.join(WORK, 'config.xml')
for on in ('1', '0'):
    with open(config, 'w') as h:
        h.write('<opnsense><OPNsense><Pimd><general><enabled>%s</enabled></general></Pimd></OPNsense></opnsense>' % on)
    core.CONFIG = config
    ok(selfcheck.in_use() == {'rules': on == '1'}, 'in use exactly while the plugin is on (%s)' % on)
selfcheck.PACKAGE = (os.path.join(WORK, 'pimd'),)
ok(selfcheck.pimd() == '', 'off: the package not looked for')
with open(config, 'w') as h:
    h.write('<opnsense><OPNsense><Pimd><general><enabled>1</enabled></general></Pimd></OPNsense></opnsense>')
ok('not there' in selfcheck.pimd(), 'on, the package\'s pimd not there: said')
ok({cid: part for cid, part, _f, _e in core.CHECKS} == {'pimd': None}, '... as a warning: that check is of no part')
for text in ('<opnsense><OPNsense>', None):
    core.CONFIG = config if text else os.path.join(WORK, 'none.xml')
    if text:
        with open(config, 'w') as h:
            h.write(text)
    try:
        told = selfcheck.in_use()
    except core.Unlooked as e:
        told = str(e)
    ok('cannot be read' in told, 'a configuration %s: not told, and not taken for off' % ('cut short' if text else 'not there'))

ran, answer = [], ['OK\n']
core.run = lambda argv, timeout=60, **kw: ran.append(argv) or subprocess.CompletedProcess(argv, 0, answer[0], '')
core.RULES = core.RULES_ERROR = os.path.join(WORK, 'none')
selfcheck.switch('rules', True)
ok(ran == [[core.CONFIGCTL, '-w', str(core.CONFIGD_WAIT), 'filter', 'reload', 'skip_alias']], 'switch(): the filter reloaded')
answer[0], core.TRY_AGAIN = 'Error (1)\n', 0
del ran[:]
try:
    said = selfcheck.switch('rules', False)
except RuntimeError as e:
    said = str(e)
ok(len(ran) == core.TRIES and 'filter reload skip_alias: Error (1)' in str(said), 'a reload that was not done: tried again, then an error')

with open(os.path.join(ROOT, 'selfcheck.json'), encoding='utf-8') as handle:
    ok(json.load(handle)['contract'] == {'classes:OPNsense\\Firewall\\Plugin': 'rules'},
       'what an Apply alone uses switches no rule off')
core.rules_debug_has = lambda marker, path=None: marker == '# PIM Multicast: '
ok(selfcheck.residue('rules'), 'a rule left is a residue')

PHP = shutil.which('php')
if PHP is None:
    ok(True, 'no php here: the hook is not run')
else:
    record = os.path.join(WORK, 'selfcheck.json')
    with open(record, 'w') as h:
        json.dump({'off': {'rules': {'since': 1}}}, h)
    harness = os.path.join(WORK, 'hook.php')
    with open(harness, 'w') as h:
        h.write(r'''<?php
define('PIMD_SELFCHECK_RECORD', $argv[2]);
$config = ['OPNsense' => ['Pimd' => ['general' => ['enabled' => '1'], 'interfaces' => ['interface' => [
  ['interface' => 'lan', 'enabled' => '1'], ['interface' => 'opt1', 'enabled' => '1']]]]]];
require $argv[1];
$fw = new class { public $n = 0; public $refuse = false;
  public function registerFilterRule($p, $c) { if ($this->refuse) { throw new \Exception('refused'); } $this->n++; } };
$fw->refuse = ($argv[3] ?? '') === 'refuse';
pimd_firewall($fw);
echo json_encode([$fw->n, $GLOBALS['pimd_selfcheck_error'] ?? null]);
''')
    hook = os.path.join(ROOT, 'src', 'etc', 'inc', 'plugins.inc.d', 'pimd.inc')

    def hook_run(rec, *extra):
        out = subprocess.run([PHP, harness, hook, rec] + list(extra), capture_output=True, text=True)
        try:
            return json.loads(out.stdout)
        except ValueError:
            return out.stdout + out.stderr

    ok(hook_run(record) == [0, None], 'the hook registers no rule while the rules are off')
    ok(hook_run('') == [6, None], 'with the record not read it registers its 6 rules')
    ok(hook_run('', 'refuse') == [0, 'refused'], 'what it catches it keeps for the dry run')

shutil.rmtree(WORK, ignore_errors=True)
print('%d failed' % len(FAILED) if FAILED else 'all passed')
sys.exit(1 if FAILED else 0)
