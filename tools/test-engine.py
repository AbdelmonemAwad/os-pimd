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
"""scripts/pimd/engine.sh, which names the pimd the package's rc script runs, with stand-ins for uname, pkg,
pgrep, ps and both programs; and the compiled engine beside it.

What is checked: the plugin's own build is named on FreeBSD 15 amd64 while the package is pimd 3.4.0 and the
build starts; the package's pimd with a newer package or a port's revision of this one, on another FreeBSD or
another architecture, with pkg not answering or no package there, and where the build is missing, is not a
program, does not start or says another version; the pimd that runs is named first, either of the two, a pimd
of another path passed over; one line always, and exit 0. The engine is an ELF program for FreeBSD amd64,
position independent, its change touches one file of pimd's source and is the one its recipe applies.

    python3 tools/test-engine.py"""
import os
import re
import struct
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, 'src', 'opnsense', 'scripts', 'pimd')
ENGINE = os.path.join(SCRIPTS, 'engine.sh')
BUILT = os.path.join(SCRIPTS, 'engine', 'pimd')
SAYS = '#!/bin/sh\n[ "$1" = -v ] && printf "pimd version %s\\n\\nBug report address: here\\n"\n'

failures = 0
checks = 0


def check(name, got, want):
    global failures, checks
    checks += 1
    ok = got == want
    failures += 0 if ok else 1
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', name, '' if ok else ' - got %r, want %r' % (got, want)))


with tempfile.TemporaryDirectory() as tmp:
    ours = os.path.join(tmp, 'engine', 'pimd')
    package = os.path.join(tmp, 'sbin', 'pimd')
    fakes = os.path.join(tmp, 'bin')
    for path in (ours, package, os.path.join(fakes, 'x')):
        os.makedirs(os.path.dirname(path), exist_ok=True)

    def write(path, text, mode=0o755):
        with open(path, 'w', encoding='utf-8', newline='\n') as handle:
            handle.write(text)
        os.chmod(path, mode)

    def run(version='3.4.0', system='15.1-RELEASE-p8', machine='amd64', build=SAYS % '3.4.0', mode=0o755, runs=None):
        """What engine.sh prints. version None: pkg answers with an error, as with no such package there. build None:
        no such file. runs: {pid: its command line}, the pimds that run."""
        runs = runs or {}
        write(os.path.join(fakes, 'uname'), '#!/bin/sh\ncase "$1" in -m) echo %s ;; -r) echo %s ;; esac\n' % (machine, system))
        write(os.path.join(fakes, 'pkg'), '#!/bin/sh\n[ "$*" = "query %%v pimd" ] || exit 2\n%s\n' %
              ('echo ' + version if version else 'exit 1'))
        write(os.path.join(fakes, 'pgrep'), '#!/bin/sh\n[ "$*" = "-x pimd" ] || exit 2\n%s\n' %
              ('printf "%s"' % ''.join('%d\\n' % pid for pid in runs) if runs else 'exit 1'))
        write(os.path.join(fakes, 'ps'), '#!/bin/sh\nfor last; do :; done\ncase "$last" in\n%s*) exit 1 ;;\nesac\n' %
              ''.join("%d) echo '%s' ;;\n" % (pid, command) for pid, command in runs.items()))
        if build is None:
            if os.path.exists(ours):
                os.remove(ours)
        else:
            write(ours, build, mode)
        done = subprocess.run(['sh', ENGINE], capture_output=True, text=True,
                              env=dict(os.environ, PATH=fakes + os.pathsep + os.environ['PATH'], OURS=ours, PACKAGE=package,
                                       PKG=os.path.join(fakes, 'pkg')))
        return done.returncode, done.stdout.replace(ours, 'ours').replace(package, 'package'), done.stderr

    write(package, SAYS % '3.4.0')
    mine, theirs = (0, 'ours\n', ''), (0, 'package\n', '')
    check('pimd 3.4.0 the package, on FreeBSD 15.1 amd64: the plugin\'s own build', run(), mine)
    check('...on a later FreeBSD 15', run(system='15.3-RELEASE'), mine)
    check('a newer package: its own pimd', run(version='3.4.1'), theirs)
    check('a revision of the port of 3.4.0: its own pimd', run(version='3.4.0_1'), theirs)
    check('an older package', run(version='2.3.2b_1'), theirs)
    check('no answer from pkg, or no package there', run(version=None), theirs)
    check('another FreeBSD', run(system='16.0-RELEASE'), theirs)
    check('...whose number begins with the same digits', run(system='150.1-RELEASE'), theirs)
    check('another architecture', run(machine='arm64'), theirs)
    check('the build is not there', run(build=None), theirs)
    check('...is not a program', run(mode=0o644) if os.geteuid() or os.access(ours, os.X_OK) else theirs, theirs)
    check('...does not start: a library is missing', run(build='#!/bin/sh\necho "Shared object not found" >&2\nexit 1\n'), theirs)
    check('...says another version', run(build=SAYS % '3.4.1'), theirs)
    check('...a version that begins the same', run(build=SAYS % '3.4.00'), theirs)

    flags = ' -f /usr/local/etc/pimd.conf'
    check('the package\'s runs, as before the update that brought the build: it is named, to be stopped',
          run(runs={71: package + flags, 72: package + flags}), theirs)
    check('the build runs and the package is a newer one now: it is named, to be stopped',
          run(version='3.4.1', runs={71: ours + flags}), mine)
    check('...with the build itself gone', run(build=None, runs={71: ours + flags}), mine)
    check('a pimd of another path is none of the two', run(runs={70: '/root/pimd' + flags}), mine)
    check('...with one of the two beside it', run(version='3.4.1', runs={70: '/root/pimd' + flags, 71: ours + flags}), mine)
    check('one that ended between the two looks', run(runs={70: 'x'}), mine)

with open(BUILT, 'rb') as handle:
    head = handle.read(64)
    whole = head + handle.read()
check('the engine is an ELF program of 64 bits, for FreeBSD', (head[:4], head[4], head[7]), (b'\x7fELF', 2, 9))
check('...on amd64, position independent', struct.unpack('<HH', head[16:20]), (3, 62))
check('...pimd 3.4.0', b'\x003.4.0\x00' in whole, True)
check('...with no path of the machine that built it', re.findall(rb'/(?:root|home|tmp|usr/ports|wrkdirs)/[\w./-]*', whole), [])
with open(os.path.join(SCRIPTS, 'engine', 'switch-on-register.diff'), encoding='utf-8') as handle:
    change = handle.read()
check('its change touches one file of pimd\'s source', re.findall(r'^\+\+\+ b/(\S+)', change, re.M), ['src/pim_proto.c'])
with open(os.path.join(ROOT, 'tools', 'build-engine.sh'), encoding='utf-8') as handle:
    recipe = handle.read()
check('...and is the one the recipe applies', '/src/opnsense/scripts/pimd/engine/switch-on-register.diff\n' in recipe, True)
with open(ENGINE, encoding='utf-8') as handle:
    chooser = handle.read()
check('the recipe and engine.sh speak of the same version', re.findall(r'^VERSION=(.*)$', recipe + chooser, re.M), ['3.4.0'] * 2)

print('%d of %d checks failed' % (failures, checks) if failures else '%d checks passed' % checks)
sys.exit(1 if failures else 0)
