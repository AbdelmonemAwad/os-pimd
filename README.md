<picture>
  <source media="(min-width: 641px) and (prefers-color-scheme: dark)" srcset="https://npuforge.org/readme/top/os-pimd-dark.svg">
  <source media="(min-width: 641px) and (prefers-color-scheme: light)" srcset="https://npuforge.org/readme/top/os-pimd-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="https://npuforge.org/readme/top/os-pimd-narrow-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="https://npuforge.org/readme/top/os-pimd-narrow-light.svg">
  <img src="https://npuforge.org/readme/top/os-pimd-light.svg" alt="os-pimd - PIM-SM multicast routing, beyond an IGMP proxy. os-xgs-npu turns two, December 2024 to December 2026. Thank you to everyone who tested, reported and contributed. Happy New Year 2027." width="100%">
</picture>

<p align="center">⚠️ <a href="https://npuforge.org/before-you-install/"><b>Before you install</b></a>: no warranty &middot; official source and licence</p>

<p align="center">
  <a href="https://github.com/AbdelmonemAwad/os-pimd/releases/latest"><img alt="the newest release" src="https://img.shields.io/github/v/release/AbdelmonemAwad/os-pimd?sort=semver&amp;style=flat-square&amp;label=release&amp;color=8250df"></a>
  <a href="https://github.com/AbdelmonemAwad/os-pimd/actions/workflows/checks.yml"><img alt="checks on main" src="https://img.shields.io/github/actions/workflow/status/AbdelmonemAwad/os-pimd/checks.yml?branch=main&amp;style=flat-square&amp;label=checks"></a>
  <a href="https://www.bestpractices.dev/projects/17979"><img alt="OpenSSF Best Practices" src="https://www.bestpractices.dev/projects/17979/badge"></a>
  <a href="LICENSE"><img alt="licence: BSD-2-Clause" src="https://img.shields.io/badge/licence-BSD--2--Clause-blue.svg?style=flat-square"></a>
  <a href="#what-is-tested"><img alt="OPNsense 26.7" src="https://img.shields.io/badge/OPNsense-26.7-d94f00.svg?style=flat-square"></a>
  <a href="https://github.com/AbdelmonemAwad/opnsense-arabic"><img alt="the page in English and in Arabic" src="https://img.shields.io/badge/GUI-English%20%C2%B7%20Arabic-2da44e.svg?style=flat-square"></a>
  <a href="https://github.com/AbdelmonemAwad/os-xgs-npu"><img alt="part of os-xgs-npu" src="https://img.shields.io/badge/part%20of-os--xgs--npu-9a6700.svg?style=flat-square"></a>
</p>

# PIM-SM Multicast Routing for OPNsense

A page for pimd, the PIM-SM multicast router in FreeBSD's ports, for networks that need multicast routing beyond an IGMP proxy.

**How to use its page**, tab by tab, with pictures and what each value means:
[the user guide](https://npuforge.org/docs/manual/pim-multicast/), and
[the same in Arabic](https://npuforge.org/ar/manual/pim-multicast/).

> **1.0.8, the latest release (2027-01-01); 1.0.0 was the first (2026-12-02).** 1.0.8 puts the values of the
> Status tab under their headings on an Arabic page; 1.0.7 brings a stream to the receivers that joined
> before its source began, with the rendezvous point on any of the firewalls;
> 1.0.6 runs pimd on the interfaces that have an IPv4 address and takes the others when they get one. The
> first part is here:
> a page that chooses the interfaces pimd runs on, each with its TTL threshold, and the rendezvous point;
> pimd.conf written from a template; pimd run by configd as one of the firewall's services; its
> neighbours, routes, rendezvous points and groups in the Status tab. Off by default. It has run on two lab
> appliances, the second XGS 3300 and the XGS 136, from 2026-11-22 to 2026-12-31, and on two plain
> OPNsense machines on 2026-12-30 and 31: what ran there, and what did not, is under
> [What is tested](#what-is-tested).

<p align="center"><b>Contents:</b> <a href="#what-it-does">What it does</a> &middot; <a href="#the-engine">The engine</a> &middot; <a href="#what-it-does-not-do">What it does not do</a> &middot; <a href="#not-yet-and-why">Not yet, and why</a> &middot; <a href="#what-is-tested">What is tested</a> &middot; <a href="#installation">Installation</a> &middot; <a href="#updates">Updates</a> &middot; <a href="#where-it-fits">Where it fits</a> &middot; <a href="#self-check">Self-check</a> &middot; <a href="#licence">Licence</a></p>

## What it does

**Services: PIM Multicast** (XGS: PIM Multicast, order 69, when os-xgs-npu is installed), one page, off by
default. Its way was settled on 2026-11-20 from the sources
of pimd 3.4.0, FreeBSD's port and OPNsense 26.7:

- **the engine** - pimd 3.4.0. Its rc script and `pimctl` are those of OPNsense's own package `pimd`; the
  pimd they start is the plugin's own build of the same source with one change, so that a stream reaches
  its receivers with the rendezvous point on any of the firewalls ([The engine](#the-engine)). IPv4 only:
  pimd routes no IPv6 multicast. OPNsense's kernel carries `MROUTING`, the multicast forwarding pimd needs;
- **the interfaces** - the Interfaces tab: each interface pimd runs on, switched on or off, with its
  **TTL threshold** - a multicast packet leaves by it only with a TTL above the value, 1 by default as in
  pimd. pimd.conf starts with `no phyint`, so pimd runs on these and on no other: os-xgs-npu's internal
  interfaces carry multicast too, and pimd would take every such interface by default. Two at least are
  switched on, or Apply says that pimd does not start with fewer;
- **an interface without an IPv4 address** - one whose DHCP or PPPoE has no answer yet does not hold up the
  others. pimd 3.4.0 ends at its start where one of the interfaces of its file has no address, so
  `scripts/pimd/setup.sh`, which the rc script runs before each start, makes the line of such an interface
  a comment. When it gets its address - by DHCP, PPPoE or a tunnel, or a fixed one on its page - OPNsense
  tells the plugin, the line is one again, and pimd takes the interface at its next look, a minute later at
  the most, with no restart. Until then the page names it: pimd's card is amber, and the Status tab lists
  it. pimd writes "phyint ... is not a valid interface" for the others in the system log then: it had them
  already;
- **the rendezvous point** - Settings: a fixed address (`rp-address`), the same on every PIM router of the
  networks, or this firewall as a candidate (`bsr-candidate` and `rp-candidate` on one of the chosen
  interfaces), elected by the bootstrap router mechanism; with the groups it serves, every group
  (224.0.0.0/4) when left empty. It may be the firewall of the sources, of the receivers or a third one.
  The source-specific range 232.0.0.0/8 needs none;
- **the service** - pimd started, stopped and restarted by configd through the package's rc script, in
  OPNsense's Services list and its widget, and at the head of the page. Apply is OPNsense's reconfigure:
  pimd stopped, the filter reloaded, `/usr/local/etc/pimd.conf` and `/etc/rc.conf.d/pimd` written from
  the templates, pimd started again while it is on. pimd goes to the background before it takes its
  interfaces, and ends there when it cannot - none of them has an IPv4 address, or another program
  routes multicast already - so Apply looks at it a moment after its start: with pimd gone it says that
  it did not finish, and pimd's own line in the system log says why. Where none of them had an address,
  pimd is started when the first of them gets one. A stop has done its work when pimd
  is not running after it, so an Apply that switches the plugin off is not answered failed because pimd
  had stopped already. The switch in `/etc/rc.conf.d/pimd` is what OPNsense
  starts it by at boot; it says YES only with the settings Apply starts pimd with - on, two interfaces
  switched on and, as a candidate, the candidate's interface one of them - and pimd is in the Services
  list only then, so no Start is offered there that could not work;
- **PIM and IGMP through the firewall** - rules the plugin registers on each chosen interface - never
  among the owner's in Firewall: Rules: PIM to 224.0.0.13 (the neighbours' hellos, joins and prunes), PIM
  to the firewall itself (a register to it as rendezvous point, a candidate's message to it as bootstrap
  router), and IGMP to 224.0.0.0/4 with IP options allowed, as every IGMP report carries the router-alert
  option. The stream itself takes the owner's own pass rule on its source's interface, as any traffic
  through the firewall does, and leaves on the receivers' interfaces by OPNsense's default outbound rule;
- **the Status tab** - from `pimctl -j`: the PIM neighbours, the multicast routes, the rendezvous points
  pimd knows, the groups joined on each interface and pimd's own interfaces, each by OPNsense's
  description beside its device name; and four cards above the tabs: pimd running or not - and when it
  cannot be read, why, in the page's own words - its neighbours, its routes, the rendezvous point. A
  table `pimctl` gave no answer for says why in its place, and its card has no number: it is not shown
  as an empty one.

## The engine

The firewall of a source sends each datagram of a new stream to the rendezvous point inside a PIM Register. On
the rendezvous point the kernel takes it out on an interface that pf has no record of, and pf drops what arrives
on such an interface before it reads a rule. pimd 3.4.0 fetches the stream from its source once it has seen the
first of these datagrams, which never comes: where the rendezvous point is another firewall than the source's, a
receiver that had joined before the source began gets nothing.

The plugin's build fetches the stream at the first Register itself, as RFC 7761 (4.4.2) has it, where a receiver
waits for it. The stream then comes from its source by the shortest path, an interface pf knows and the owner's rules
decide. The change is one condition: [`switch-on-register.diff`](src/opnsense/scripts/pimd/engine/switch-on-register.diff).

- **which pimd runs** - `scripts/pimd/engine.sh` names it at each start: this build while the installed package is
  pimd 3.4.0, on FreeBSD 15 and amd64; the package's own otherwise. A newer pimd of OPNsense's runs from the first
  start after its update.
- **where it comes from** - `tools/build-engine.sh` makes it on FreeBSD 15.1 from the archive FreeBSD's port names,
  and says its digest. The checks make it anew for each change here and compare it with the file in this
  repository, byte for byte.

## What it does not do

- **no IPv6 multicast** - pimd is IPv4 only, and pim6sd is not planned here;
- **no dense mode and no AutoRP** - pimd-dense and mrouted are not built by OPNsense; AutoRP, one router
  maker's old protocol, is left out; anycast rendezvous points, for several firewalls, are not in this
  part;
- **no pass for the stream** - the owner's rule decides it, on the source's interface;
- **pimd's other settings stay pimd's own** - the switch to the source tree, the SSM range, IGMPv3, the
  hello and query intervals, the DR priority.

## Not yet, and why

- **an update from a release** - os-xgs-npu lists this plugin on its *Plugins* tab since 0.2.0-alpha.2.
  The update to 1.0.2 ran on the second XGS 3300 on 2026-12-21 through that tab's own runner,
  `plugins.py update os-pimd`, called from a shell - one of the seven plugins updated there that evening, of which
  [os-xgs-npu#1409](https://github.com/AbdelmonemAwad/os-xgs-npu/issues/1409) names the other six.
  That runner runs the plugin's own `self-update.py`; from the page's Update button, and with
  `self-update.py` run by hand, it was not tried. In the lab, at the earlier code, `check` refused (no
  signed release); where no release is published, a check says so (status `none`), not a failure.
- **a report through os-xgs-npu's problem reporter** - none has come to this repository from an appliance yet.

## What is tested

Away from an appliance - the checks, last run on 2026-12-31 under Python 3.14, PHP 8.5 and node 24:

- **the templates** - `tools/test-template.py`, 22 checks, Jinja2 as configd renders it with a stand-in of
  OPNsense's template helpers: `+TARGETS`, off writing nothing but the header and NO, `no phyint` first,
  one phyint line for each interface switched on by its device - a VLAN among them - with its TTL
  threshold, the fixed address with and without its groups, the candidate with and without its group
  prefix - the prefix on a line of its own, as pimd 3.4.0 reads it - the switch YES with two interfaces
  and NO with one, with one twice, or with one switched off, YES for a candidate on one of them and NO for
  one whose interface is not switched on or not given, and the pimd to start named with YES and with NO;
- **the pimd that runs** - `tools/test-engine.py`, 27 checks, with stand-ins for the system's programs: the plugin's
  build with the package 3.4.0 on FreeBSD 15 amd64; the package's own with another version, another FreeBSD or
  another machine, and where the build is missing, does not start or says another version; the one that runs
  already before either, so that a stop finds it; and the build itself, a FreeBSD program without a path of the
  machine it was made on;
- **the interfaces pimd starts with** - `tools/test-setup.py`, 13 checks: the line of an interface without an
  IPv4 address, or that is not there, a comment, and a line again when it has one; the others and the rest
  of the file as they are; the file written only when a line changes, and nothing left beside it;
- **the Status tab's script** - `tools/test-status.py`, 33 checks, with a stand-in `pimctl` answering as
  pimd 3.4.0's `-j` does: the five tables, their columns alone, nulls, the interfaces named from a
  `config.xml`, a table refused and named as not read, an answer that is not JSON or not an object,
  `pimctl` missing or stuck - whether pimd runs then not known - pimd's socket missing, or left there by
  a pimd that was killed, each failure by its code with pimctl's own words beside it, every code one the
  page has its own sentence for, the interfaces pimd waits for and why, the rules switched off by the
  self-check, a `config.xml` being saved waited for, the script run as configd runs it;
- **the firewall hook** - `tools/test-firewall-hook.py`, 28 checks, os-quota's harness: the rules through
  each OPNsense's own method names (26.7, 26.7.3 to 26.7.8, 27.1), passes for PIM and IGMP on each chosen
  interface alone, IP options on IGMP only, nothing while off or with fewer than two interfaces, a name
  that is not an interface's left out, a refusing object not stopping the reload, the service in
  OPNsense's list while pimd can run and not with one interface or a candidate's interface not switched
  on; an interface that gets an address, by its name or in a list: pimd's file written again where pimd
  runs, pimd started where it does not, and nothing for another interface, for IPv6 or while off;
- **the model** - `tools/test-model.php`, 40 checks: the rendezvous point's address and groups taken and
  refused, each refused once when the field's own type has refused it already, what a Save asks for on and
  off, what Apply refuses, and the model's XML in step with the templates;
- **the page's API** - `tools/test-mvc.php`, 14 checks: Apply as OPNsense's reconfigure with the filter in
  it, failed when pimd is gone right after its start and not when it only takes longer, refused with its
  reasons and pimd left stopped, the Status tab's answer;
- **the page's script** - `tools/test-page.py`, 31 checks: parsed by node, its markup, its tables and its
  API calls in step, what the cards and the tables say - running, not running, off, an interface waited for,
  a table with no answer, pimd not to be asked - and the self-check's line above the tabs;
- **the installation** - `tools/test-install.py`, 49 checks, the installer, the removal, the package's
  scripts and `place-menu.sh` in a temporary root: every file laid down with its mode and taken away, the
  menu at XGS 69 or under Services, nothing copied with a syntax error, the package `pimd` installed when
  missing and removed only when the installer installed it and nothing else needs it, OPNsense's
  migrations for this model alone, by `install.sh` as by the package's post-install, once the files are
  laid down and before the Apply, the Apply in its order, pimd not started with one interface or a
  candidate's interface not switched on, pimd started where a save of config.xml is under way as the
  settings are read, pimd stopped before anything goes, nothing done by the old package in an upgrade,
  every configd action asked for in the plugin's actions file, its stop
  action against a stand-in that answers as rc.subr does: OK with nothing to stop, an error with a pimd
  that does not stop, and its restart a stop and a start of their own;
- **how a release is laid down** (2026-12-27) - `tools/test-copy-files.py`, 41 checks: each file whole, by a
  rename, and none of them where the disk has no room for all; the release keys it holds and no other; and what
  the package's removal takes of a release installed over it;
- **the self-update** - `tools/test-self-update.py`, 71 checks, as os-blocklists has it, and a repository
  with no release said as none, not as a failure;
- **self-check** - `tools/test-selfcheck-core.py`, the common part os-xgs-npu's kit
  writes, and `tools/test-selfcheck.py`, 19 checks, this plugin's own: the six rules and the dry run's
  samples as OPNsense 26.7's own classes write them judged sound, each pass on its interface and IGMP's
  with allow-opts, an interface or allow-opts dropped found, the part in use exactly while the plugin is
  on, a filter reload that was not done tried again and then an error, and the hook registering no rule while
  the part is off;
- **the strings** - `tools/check-strings.py`: each of the 108 strings the GUI shows is in `source.json`;
  all 108 have their Arabic in opnsense-arabic;
- **the rest** - every installed file removed by the uninstaller (`tools/check-uninstall.sh`), `php -l`,
  `py_compile` and pyflakes, `sh -n`, XML and JSON, nothing private, no Arabic in the code, every source
  file's SPDX, copyright and origin lines, `contract.json` against OPNsense's core, the self-check kit's
  files as os-xgs-npu's generator writes them; and, by hand, the page kit (kit).

**On two lab appliances** - the second XGS 3300 and the XGS 136, OPNsense 26.7.9_1 with os-xgs-npu (its
main of 2026-11-21 on 2026-11-22, its release 0.2.0-alpha.1.3 after it). Each time installed as an owner
would, from a `git archive` of the first part's branch
([#1](https://github.com/AbdelmonemAwad/os-pimd/pull/1), which became 1.0.0) and `install/install.sh` on a box without the plugin; the
settings set through the page's own controllers; the stream sent at TTL 8 to 239.1.1.1, UDP; each box
put back as it was found at the end. Times are UTC.

On the second XGS 3300, 2026-11-22, at 337b577 and then 0849899 (two faults found and fixed there):

- **the module and the package** (L0) - `ip_mroute` in the kernel, pimd 3.4.0 in OPNsense's repository;
  `install.sh` installed it, started nothing and left config.xml as it was; without pimd, 3000 datagrams
  sent and 0 routed;
- **a stream set from the page alone** (L2) - a routed port and the LAN bridge, a fixed rendezvous point:
  3000 of 3000 and 4000 of 4000 received (100%), the (S,G) route on the source tree, and the Status
  tab's routes, rendezvous point, group and interfaces, each with OPNsense's description. 44 s after the
  receiver left, the group and the route were gone: 2000 in, 0 out;
- **the fast path** (L3) - about 96 Mbit/s for 60 s, with the fast path on, with 224.0.0.0/4 in
  `flow_exclude`, and with it off: 600000 of 600000 received each time, no flow row for the group,
  nothing sent out of the WAN port. The fast path leaves the routed stream to the host;
- **IGMP's IP options** (L4) - the plugin's IGMP rule passed the reports (229 packets); with allow-opts
  taken out of it for the test, the reports still passed, pimd saw the group and 3000 of 3000 arrived, so
  OPNsense 26.7.9 does not need it. The rule keeps it;
- **a reload** (L6) - a TTL threshold of 16 taken by a SIGHUP, with the same pids; and the threshold
  itself: a stream at TTL 8 gave 2000 in and 0 out;
- **this firewall as candidate** - with a group prefix, pimd 3.4.0 did not offer itself: the template
  wrote the prefix on the candidate's line (fixed in 0849899: a line of its own). After the fix, elected
  for 239.0.0.0/8 and 2000 of 2000 routed. On an interface not switched on: Apply refused it, and neither
  `install.sh` again nor a reboot started pimd;
- **the settings and Apply refused** - each refused setting on its own field, config.xml unchanged; a
  group range without a length got two messages (fixed in 0849899: one). Apply with fewer than two
  interfaces, one twice, TTL 0 or 256: refused, pimd stopped, not in Services;
- **a fixed rendezvous point with a group range**, and Services' stop, start and restart;
- **a reboot** - pimd started at the boot with its two interfaces and the rendezvous point, the six
  rules loaded, 3000 of 3000 after it;
- **off, and the removal** - off and Apply: pimd stopped, its files empty, no rules. `uninstall.sh`
  removed every file and the package `pimd` it had installed. `self-update.py check` refused: no release.

On the XGS 136, 2026-11-22, at 0849899 (no fault):

- the module and the package; the installation; without pimd 1000 in and 0 out; pimd by hand between two
  networks with the owner's rules alone, 1500 of 1500;
- the settings and Apply refused, as on the 3300;
- a stream set from the page alone, the LAN bridge and the management port with a fixed rendezvous point:
  1500 of 1500; with the fast path on, 30000 of 30000 at 1000 datagrams/s of 1200 bytes for 30 s, no flow
  row for the group; the Status tab during it; 1000 in and 0 out after the receiver left;
- the reload; the TTL threshold (0 of 1000, then 1000 of 1000); this firewall as candidate, elected after
  70 s, 1000 of 1000; a fixed rendezvous point with a group range; Services' stop, start and restart;
- `install.sh` again with pimd running (restarted, settings kept) and with refused settings (not started);
- OPNsense's own boot step, the rc start limited to pimd, in place of a reboot: pimd started with good
  settings, and nothing with refused ones;
- the menu at XGS 69, pimd's lines in the system log; off; the removal. IGMP's IP options could not be
  answered here: the receiver, a jail on the LAN bridge, passed with the owner's rules alone.

On the XGS 136, 2026-11-29, at 0849899: installed on a box without the plugin, 34 of 34 files as in the
archive; Apply with the LAN bridge and the management port and a fixed rendezvous point: two PIM
interfaces, the rendezvous point, the six rules, and 1500 of 1500 received in 30 s, the (S,G) route on the
source tree. A first stream gave 0, a lab fault and not the plugin's:
os-xgs-npu's bridge rule took the receiver jail's link out of the LAN bridge; held in it, it got all.

On the second XGS 3300, 2026-11-29, at 0849899: the refused settings again (a fixed mode with no address;
a group, 0.0.0.0 or 255.255.255.255 as the address; an address with a length; not an address; a group
range outside 224.0.0.0/4 or without a length; a candidate with no interface), each refused once with its
own message, config.xml unchanged; Apply refused with no interface, one, a second switched off, one
twice, TTL 0 or 256: pimd stopped, NO in its rc switch, no rules, not in Services. One fault: with pimd
not running, an Apply switching the plugin off was answered failed - fixed in the stop action.

On the second XGS 3300, 2026-11-30, at that fix: an Apply switching the plugin off answered done right
after the installation, after a refused Apply, after a Stop from Services (pimd gone in 4 s) and with
pimd running; `configctl pimd stop` with nothing running: OK.

On the XGS 136, 2026-11-30, at 51f3cbc (the fix; that branch's last tip differs from it in this README, the
page's note on the fast path with its string, three comments, the run of OPNsense's migrations in
`install.sh` and the answer before the first release in `self-update.py`, each with its test), installed
over 0849899 as an owner updates, 34 of 34 files as in the archive:

- **an Apply switching the plugin off** - with pimd running: done, pimd stopped, pimd.conf empty, NO in
  its rc switch, no rules, not in Services; again with pimd stopped already: done, config.xml unchanged,
  and `configctl pimd stop` OK; on, then a Stop from Services, then off: done each time;
- **a reboot with settings Apply starts pimd with** - the LAN bridge and the management port at TTL 1, a
  fixed rendezvous point: the management port answered about 125 s after the reboot; rc started pimd
  75 s into the boot, YES in its rc switch, pimd in Services, the two PIM interfaces up, the rendezvous
  point, the six rules; a stream after it, 1500 of 1500 in 30 s, the (S,G) route on the source tree;
- **a reboot with settings Apply refuses** - a candidate on an interface not switched on: Apply answered
  failed with "Candidate interface is not one of those switched on in the Interfaces tab.", pimd stopped.
  The management port answered about 115 s after the reboot; pimd not started, nothing from pimd in the
  system log, NO in its rc switch, not in Services, the settings kept. The six PIM and IGMP rules stay loaded
  while Apply refuses, also after a boot;
- each shutdown clean, no panic and no crash dump; each time the box put back as found, and os-xgs-npu's
  `verify.sh` after it: 15 passed, 0 failed, 1 worth a look.

On the XGS 136 and the second XGS 3300 together, 2026-11-30 18:51-19:05, as two PIM routers over their
direct link (L5): the XGS 136 at 6c5d1b9, installed on it after 51f3cbc and its section were taken away,
the rendezvous point (fixed, its own address) and the first hop, with its management port and Port8
switched on; the second XGS 3300, with 51f3cbc installed already, the router downstream, with Port8 and
the LAN bridge switched on; each interface at TTL 1. The source a PC on the XGS 136's management port,
the receiver a FreeBSD host on the second XGS 3300's LAN; no route, rule or tunnel changed for it:

- **the migrations at installation** - `install.sh` rc 0 in 6 s, 34 of 34 files as in the archive; it ran
  OPNsense's migrations for this model ("Migrated OPNsense\Pimd\Pimd from 0.0.0 to 1.0.0"), saved
  config.xml once and wrote the section at the model's version, 1.0.0; the page's saves after it, on and
  off, kept 1.0.0. No reboot followed it;
- **a PIM neighbour** - hellos both ways over the link; each router's neighbours list the other on it,
  priority 1, the second XGS 3300 the designated router, the XGS 136's Status tab data with the
  interface's description;
- **a Join from the router downstream, and the stream** - the second XGS 3300's Join went up the link; the
  XGS 136 held the (*,G) route with no member of its own and the (S,G) route on the source tree,
  forwarding from its management port onto the link, and the second XGS 3300 from the link to the LAN
  bridge: 1500 of 1500 received (100%) in 30 s, 1500 on each capture of the path, no flow row for the
  group on either box;
- **the prune** - the receiver left at 30 s while the source sent for 61 s: 5.2 s after the leave the
  second XGS 3300's Prune went up the link, and the XGS 136's last datagram onto it left 0.3 ms before
  that Prune was captured, 1707 sent onto the link of 3000 in; after it the XGS 136's route had no outgoing
  interface and the second XGS 3300's group was gone. The receiver had 1446 of 1446 in its span;
- an observation, not a fault: each kernel counted every datagram it forwarded once more as arrived on the
  wrong interface, as FreeBSD loops multicast back on output, so pimd sent an Assert every 3 s on the
  outgoing interface; nothing was lost, and the single-box runs showed the same flag;
- each box put back as found: off and Apply done on both, the XGS 136 back at 51f3cbc as found, and
  os-xgs-npu's `verify.sh` after it: 15 passed, 0 failed, 1 worth a look on the XGS 136; 10 passed, 0
  failed, 1 worth a look on the second XGS 3300.

Each release after the first was tried before it was published, as its notes say: 1.0.1, installed from
its pull request on the XGS 136 and the second XGS 3300 on 2026-12-06, the self-check counting 7/7 before
and after on both; 1.0.2's `selfcheck_core.py` in place of the installed one on the second XGS 3300 on
2026-12-21, a configd stopped for 10 seconds waited out and the self-check 7/7; 1.0.3, installed from its
pull request on the second XGS 3300 on 2026-12-22, with cron stopped while three of its jobs' children
ran, cron said not running after 61 seconds of looking again, and 7/7 with cron started again.

On the XGS 136, OPNsense 26.7.11, on 2026-12-28, with the page's own buttons, 1.0.4 first and then 1.0.5:

- **Apply with two interfaces that have no IPv4 address** - pimd ends with "Cannot find all required phyint
  interfaces, exiting." in the system log. 1.0.4 said "Applied."; 1.0.5 says "Apply did not finish: the
  system log says why.", in red;
- **Apply with two that have one**, the plugin switched off, and on again - "Applied." each time, with both;
- **`pimctl` refusing one question** - 1.0.4's card said 0 routes and its table "No multicast route yet";
  1.0.5 has no number on the card and pimctl's answer in the table, and the other tables as before;
- **`pimctl` not there while pimd ran** - 1.0.4 said that pimd is not running, on its card and in every table;
  1.0.5 says "Status could not be read." and that pimctl is not installed;
- the plugin's settings were as before after it, pimd ran, and the self-check was clean.

On the same XGS 136 on 2026-12-28, 1.0.5 first and then this code: LAN and Port8 with an IPv4 address and
Port6 without one, all three switched on in the Interfaces tab:

- **Apply** - with 1.0.5 "Apply did not finish: the system log says why.", and pimd did not run on any of the
  three. This code says "Applied."; pimd runs on LAN and Port8, its card is amber and names Port6, and the
  Status tab has a row "no IPv4 address yet" for it;
- **Port6 gets its address** - by the event OPNsense raises for a DHCP lease or a PPPoE login: in pimd's file 2
  seconds later, and pimd on it after 48. By a fixed address on Port6 itself: in the file at once, and pimd
  on it after 34. The same process each time, so nothing was restarted;
- **an interface that has lost it** - its line a comment again at OPNsense's next event;
- **Port5 and Port6 alone, neither with an address** - pimd does not run, and Apply says so; when Port6 got
  one, pimd ran 2 seconds later;
- **a boot with Port6 on DHCP and no server there** - pimd ran on LAN and Port8 69 seconds after the boot
  began, and on Port6 26 seconds after it had an address, the same process;
- **pimd started twice at the same moment**, as a boot may do, three times - one goes on and answers, the
  other ends;
- the plugin's settings were as before after it, and the self-check was clean.

On two plain OPNsense 26.7 machines, 2026-12-30, 05:25 to 05:45 - virtual machines on the lab's PC, each the
live system of OPNsense's own serial image, with a source behind the first, a receiver behind the second and a
link between the two; os-pimd 1.0.6 as released, and pimd 3.4.0 from OPNsense's package, put there by hand,
as the machines had no way to a repository:

- **before the plugin** - `ip_mroute` in the kernel; without pimd, 500 datagrams sent and 0 received;
- **pimd by hand on both, with the owner's rules alone** - each lists the other as its neighbour, and 2000 of
  2000 arrived through both. pf dropped no packet for its IP options on either, so IGMP's reports pass on a
  plain OPNsense as well. 18 s after the receiver left, the group was gone. A TTL threshold of 16 on the
  second, taken by a SIGHUP with the same pids: 800 sent at TTL 8, 0 received;
- **the plugin on the first, from its package** - it started nothing and was off. A fixed rendezvous point with
  no address, an interface twice and a TTL of 0 were refused, each on its field, and Apply with one interface
  was refused too. With two: pimd, its six rules and its line in Services, and 1500 of 1500 through it and
  through the second, which still ran pimd by hand. A threshold of 16 on the link: 0 of 500, and the stream
  again with the threshold back at 1;
- **the plugin on the second as well, from its source archive with `install/install.sh`**, both as candidates,
  each with a route to the other's network - the first was elected for 224.0.0.0/4 and the second for
  239.0.0.0/8. To 224.5.5.5, whose rendezvous point is the source's own firewall, 700 of 700. To 239.1.1.1,
  whose point is the other one, 0 of 1500: what [the engine](#the-engine) of 1.0.7 mends. With pf
  switched off there for one run, 552 of 700;
- **which of the two came first**, with a fixed point and pimd by hand - on the source's firewall: 600 of 600
  with the receiver there first, and every datagram from its join on with the receiver 5 s after the source.
  On the other firewall: 0 of 600 with the receiver first, and 351 of 381 from the first one it got with the
  receiver second;
- **the end** - the self-check switched nothing off on either; Services' stop, start and restart; off and Apply:
  pimd stopped, no rules. `pkg delete` on the first and `install/uninstall.sh` on the second left none of the
  plugin's files.

A restart was not tried there, as a live system keeps nothing over it.

On the same two machines, 2026-12-31, 11:21 to 12:11 - the rendezvous point fixed, on the receivers' firewall or on
the source's, 600 datagrams of 600 bytes at 50 a second to a group of its own each time, once with the receiver there
3 s before the source and once with the receiver 5 s after it:

| pimd | point on | receiver first | receiver second |
|---|---|---|---|
| the package's | the receivers' firewall | 0 of 600 | 348 |
| the plugin's build | the receivers' firewall | 598 of 600, seven times of seven | 348 to 352 |
| the package's | the source's firewall | 600 of 600 | 302 |
| the plugin's build | the source's firewall | 600 of 600, twice of twice | 304 and 309 |

- **the first two of the 600** go out inside Registers and end in pf on the rendezvous point; the stream is there from
  the third on, 40 ms after the source began. In two more runs the receiver stopped a moment before the source did:
  they had every datagram from the third to that moment;
- **the receiver second** has what is sent after it asked. With the point on its own firewall 19 to 31 of those are
  lost at the change from the rendezvous point's tree to the source's, whichever pimd runs; with the point on the
  source's none is, and the stream begins about a second later;
- **the first seconds after a start** are pimd's own: with the point on the source's firewall and both started 5 s
  before, neither pimd gave the receiver anything. 45 s after the two had become neighbours both gave all;
- **1.0.6 to this version while pimd ran**, on the first from the package and on the second with `install/install.sh`, as a
  self-update runs it: the package's pimd stopped, the plugin's build in its place, the settings kept;
- **the service** on both: Services' stop, start and restart; off and Apply: pimd stopped; on and Apply: it runs; a
  pimd of the package's started by hand, and the plugin's build after a restart; with a package that says 3.4.1, the
  package's own named for the next start; the self-check clean.

pimd's own regression lab (its `test/lab.sh`, on FreeBSD 15.1, the netlink back end), run the same day with the changed
source: the nine scenarios about rendezvous points, Registers, the keepalive timer and shared networks all passed.

On two appliances the same day, 11:47 to 12:12, OPNsense 26.7.11 - the source behind the XGS 136, the rendezvous point on
the second XGS 3300 and the receiver on its LAN; 1.0.6 first, then this version installed over it while pimd ran:

| | receiver first | receiver second |
|---|---|---|
| 1.0.6 | 0 of 600 | 331 |
| this version | 598 of 600, twice of twice | 334 and 340 |

- **faster streams**, the receiver first: 7,998 of 8,000 at 1,000 datagrams a second and 15,996 of 16,000 at 2,000, each
  without a gap from the first one that arrived;
- **from the page** on the XGS 3300: stop, start and restart at its head; off and Apply: pimd and its rules gone; on and
  Apply: both back;
- **the removal** on both: nothing of the plugin's left, the package `pimd` removed with it.

On the second XGS 3300, OPNsense 26.7.11, on 2026-12-30 at 05:53, with the plugin off and pimd by hand between
F1 and the LAN bridge, the owner's rules alone: 250 datagrams sent and 0 received without pimd, and 1000 of
1000 with it. The receiver's network card was in promiscuous mode, as its driver passes no group it has joined.

Not tested: a lease of a real DHCP server or a real PPPoE login after pimd's start, and an update from the
page's Update button or by `self-update.py` run by hand - see [Not yet, and why](#not-yet-and-why).

## Installation

It is not in the OPNsense plugin repository, so there is no `pkg install os-pimd`. Its releases, each
with its package, are under [Releases](https://github.com/AbdelmonemAwad/os-pimd/releases).

**From a checkout** of this repository, on the firewall, as root:

```sh
sh install/install.sh
```

It checks the PHP with `php -l` and the Python with `py_compile` before anything is copied, installs
OPNsense's package `pimd` when it is not there - its rc script and `pimctl` are used - copies `src/` onto `/usr/local`, puts the page in the menu
(`place-menu.sh`: XGS with os-xgs-npu, Services without), runs OPNsense's migrations for this plugin's
model alone, as the package's post-install does, and does what the page's Apply does. pimd does not run
until it is turned on in Settings with two interfaces and applied. Safe to run again: the settings in
config.xml are kept, and where the disk has no room for the new files, the ones before stay as they were.

`sh install/uninstall.sh` stops pimd, removes the files the templates wrote and the plugin's own, with its
self-check's record, reloads the filter without its rules, and removes the package `pimd` when the
installer installed it and nothing else needs it. The settings stay in config.xml.

**From a package**, attached to each release: `tools/make-package.sh` builds it on a firewall, and
`release.yml` in a FreeBSD virtual machine for each release, as os-blocklists does; the package depends on
`pimd`.

## Updates

As os-blocklists: taken by hand, to this repository's **releases** - from **XGS: Updates**, its
*Plugins* tab, where an os-xgs-npu that lists this plugin is installed (0.2.0-alpha.2 or later), or by
running `/usr/local/opnsense/scripts/pimd/self-update.py` (`check` to ask). A release is installed only as
signed with the project's release key (`release.json` and its Ed25519 signature, the public key in
`release-keys/`), only forward, by the `install/install.sh` it carries. No cron entry runs it. Where
no release is published, a check says "no release is published yet" (status `none`), not a failure.

## Where it fits

It is one part of the [os-xgs-npu](https://github.com/AbdelmonemAwad/os-xgs-npu) project, which puts OPNsense on XGS hardware, and works the way its other plugins do: changes by pull request, a release installed from **XGS: Updates**, its Arabic in [opnsense-arabic](https://github.com/AbdelmonemAwad/opnsense-arabic)'s catalogue. It installs the same on a plain OPNsense, where pf alone carries the traffic. For one network's hosts to receive a stream from another without PIM routers, OPNsense's own IGMP Proxy is the simpler way.

<!-- selfcheck: begin - written by os-xgs-npu's tools/selfcheck/generate.py from selfcheck.json -->

## Self-check

At boot, after every update of OPNsense and after every install or update of the plugin, PIM Multicast looks at
what it relies on in OPNsense as it is on this firewall now: the files, classes, methods, configd actions and
templates its `contract.json` names, and what its own checks read (`configctl pimd selfcheck` runs it by
hand). Where something of a part no longer holds, that part alone is switched off - the rest of the plugin
and the traffic go on - and OPNsense's status, the bell in its header, names it, where it is in use, until a
later check passes again: within the hour, at the next boot or after the next update. Each part in use that is
switched off is an error line in the system log under `pimd`, which os-xgs-npu's problem reporter sends,
keeps or leaves as its owner chose.

| Part | Switched off | What it looks at |
|---|---|---|
| PIM and IGMP rules | No pass rule for PIM and IGMP is registered: pimd still runs, and what reaches it is what the owner's rules let in. The page says so above its tabs. | The rules as OPNsense's own classes write them (each a quick pass for PIM or IGMP on its own interface, IGMP's with allow-opts), and the firewall class they are registered with. |

Also looked at, each a warning in the system log that switches nothing off: what an Apply uses of OPNsense's,
the filter's reload among it, and while PIM is on the package's rc script, `pimctl` and `pimd` (`pimd`), which
the service and the Status tab rest on.

What cannot be looked at for a while - a library of PHP's or Python's left out in the middle of an
update, the firewall short of memory or room - is no failure: every part stays as it is, on or off,
a line in the system log says so, and the next hour looks again. What still fails after three hours of that,
with the library still left out, has failed.

The self-checks of all the plugins installed look one after another, so that they do not load the firewall
together; one that has waited half an hour for its turn looks all the same. The record of the
last one is `/var/db/os-pimd/selfcheck.json`. It cannot see what no file and no command shows - how OPNsense
behaves with real traffic - which os-xgs-npu's behaviour tests look at on a lab appliance before a release
reaches anyone.

<!-- selfcheck: end -->

## Licence

BSD 2-Clause - see [LICENSE](LICENSE). The build of pimd it carries is under pimd's own licences:
[`engine/LICENSE`](src/opnsense/scripts/pimd/engine/LICENSE).
