<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/readme/banner-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="docs/images/readme/banner-light.svg">
  <img src="docs/images/readme/banner-light.svg" alt="os-pimd - PIM-SM multicast routing, beyond an IGMP proxy" width="100%">
</picture>

<p align="center">
  <img alt="status: written, not released" src="https://img.shields.io/badge/status-written%2C%20not%20released-lightgrey.svg?style=flat-square">
  <a href="https://github.com/AbdelmonemAwad/os-pimd/actions/workflows/checks.yml"><img alt="checks on main" src="https://img.shields.io/github/actions/workflow/status/AbdelmonemAwad/os-pimd/checks.yml?branch=main&amp;style=flat-square&amp;label=checks"></a>
  <a href="LICENSE"><img alt="licence: BSD-2-Clause" src="https://img.shields.io/badge/licence-BSD--2--Clause-blue.svg?style=flat-square"></a>
  <a href="#what-is-tested"><img alt="OPNsense 26.7" src="https://img.shields.io/badge/OPNsense-26.7-d94f00.svg?style=flat-square"></a>
  <a href="https://github.com/AbdelmonemAwad/opnsense-arabic"><img alt="the page in English and in Arabic" src="https://img.shields.io/badge/GUI-English%20%C2%B7%20Arabic-2da44e.svg?style=flat-square"></a>
  <a href="https://github.com/AbdelmonemAwad/os-xgs-npu"><img alt="part of os-xgs-npu" src="https://img.shields.io/badge/part%20of-os--xgs--npu-9a6700.svg?style=flat-square"></a>
</p>

# PIM-SM Multicast Routing for OPNsense

A page for pimd, the PIM-SM multicast router in FreeBSD's ports, for networks that need multicast routing beyond an IGMP proxy.

> ~~**Planned - nothing here runs yet.** This repository was opened on 2026-11-16 to hold
> PIM-SM Multicast Routing as a plugin of its own. No code has been written or moved into it, and there is no
> release.~~
>
> **Written, not released (2026-11-22).** The first part is here: a page that chooses the interfaces pimd
> runs on, each with its TTL threshold, and the rendezvous point; pimd.conf written from a template; pimd
> run by configd as one of the firewall's services; its neighbours, routes, rendezvous points and groups
> in the Status tab. Off by default. It has not run on an appliance yet: what was run is under
> [What is tested](#what-is-tested).

<p align="center"><b>Contents:</b> <a href="#what-it-does">What it does</a> &middot; <a href="#what-it-does-not-do">What it does not do</a> &middot; <a href="#not-yet-and-why">Not yet, and why</a> &middot; <a href="#what-is-tested">What is tested</a> &middot; <a href="#installation">Installation</a> &middot; <a href="#updates">Updates</a> &middot; <a href="#where-it-fits">Where it fits</a> &middot; <a href="#licence">Licence</a></p>

## What it does

**Services: PIM Multicast** (XGS: PIM Multicast, order 69, when os-xgs-npu is installed), one page, off by
default. Its way is phase 0's, settled on 2026-11-20 by the plan, the new-plugin standard and the sources
of pimd 3.4.0, FreeBSD's port and OPNsense 26.7:

- **the engine** - pimd 3.4.0, from OPNsense's own package `pimd`, with its rc script and `pimctl`, used
  as they are. IPv4 only: pimd routes no IPv6 multicast. OPNsense's kernel carries `MROUTING`, the
  multicast forwarding pimd needs;
- **the interfaces** - the Interfaces tab: each interface pimd runs on, switched on or off, with its
  **TTL threshold** - a multicast packet leaves by it only with a TTL above the value, 1 by default as in
  pimd. pimd.conf starts with `no phyint`, so pimd runs on these and on no other: os-xgs-npu's internal
  interfaces carry multicast too, and pimd would take every such interface by default. pimd does not
  start with fewer than two, and Apply says so;
- **the rendezvous point** - Settings: a fixed address (`rp-address`), the same on every PIM router of the
  networks, or this firewall as a candidate (`bsr-candidate` and `rp-candidate` on one of the chosen
  interfaces), elected by the bootstrap router mechanism; with the groups it serves, every group
  (224.0.0.0/4) when left empty. The source-specific range 232.0.0.0/8 needs none;
- **the service** - pimd started, stopped and restarted by configd through the package's rc script, in
  OPNsense's Services list and its widget, and at the head of the page. Apply is OPNsense's reconfigure:
  pimd stopped, the filter reloaded, `/usr/local/etc/pimd.conf` and `/etc/rc.conf.d/pimd` written from
  the templates, pimd started again while it is on. A stop has done its work when pimd is not running
  after it, so an Apply that switches the plugin off is not answered failed because pimd had stopped
  already. The switch in `/etc/rc.conf.d/pimd` is what OPNsense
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
  cannot be read, why, in the page's own words - its neighbours, its routes, the rendezvous point.

## What it does not do

- **no IPv6 multicast** - pimd is IPv4 only, and pim6sd is not in the plan;
- **no dense mode and no AutoRP** - pimd-dense and mrouted are not built by OPNsense; AutoRP, one router
  maker's old protocol, is left out; anycast rendezvous points, for several firewalls, are not in this
  part;
- **no pass for the stream** - the owner's rule decides it, on the source's interface;
- **pimd's other settings stay pimd's own** - the switch to the source tree, the SSM range, IGMPv3, the
  hello and query intervals, the DR priority.

## Not yet, and why

- **the lab** - none of this has run on an appliance yet. The plan's test: a stream source on one network
  and a receiver on another through the firewall, set from the page alone; the stream arrives, and the
  neighbour and the route show in the Status tab; pimd stopped, started and through a reboot keeping its
  state. Phase 0's lab steps go with it, on the second XGS 3300, the XGS 136 and a plain OPNsense VM:
  the module `ip_mroute` and the package on 26.7.9 (L0), the stream between two networks with pimd
  (L2), the fast path and a group address on both appliances (L3), the firewall with the plugin's rules
  alone - and whether IGMP needs IP options allowed on 15.1 (L4) - a PIM neighbour (L5), and whether a
  SIGHUP takes a changed pimd.conf (L6): until it does, Apply restarts pimd. And what Apply refuses stays
  refused: with a candidate on an interface that is not switched on, pimd not started by a reboot or an
  update and not offered in Services; with pimd stopped, the first card's reason in both languages.
- **the fast path** - whether os-xgs-npu's fast path leaves a routed multicast stream to the host is not
  measured yet (L3): the page says so where os-xgs-npu is installed. If it does not, the fix is
  os-xgs-npu's, and until then its `flow_exclude` with 224.0.0.0/4 keeps group traffic with the host.
- **the page in a browser** - not opened yet, in either theme or language.

## What is tested

On 2026-11-22, from this branch, away from an appliance - the checks, run under Python 3.14, PHP 8.5 and
node:

- **the templates** - `tools/test-template.py`, 20 checks, Jinja2 as configd renders it with a stand-in of
  OPNsense's template helpers: `+TARGETS`, off writing nothing but the header and NO, `no phyint` first,
  one phyint line for each interface switched on by its device - a VLAN among them - with its TTL
  threshold, the fixed address with and without its groups, the candidate with and without its group
  prefix - the prefix on a line of its own, as pimd 3.4.0 reads it - the switch YES with two interfaces
  and NO with one, with one twice, or with one switched off, YES for a candidate on one of them and NO for
  one whose interface is not switched on or not given;
- **the Status tab's script** - `tools/test-status.py`, 20 checks, with a stand-in `pimctl` answering as
  pimd 3.4.0's `-j` does: the five tables, their columns alone, nulls, the interfaces named from a
  `config.xml`, a table refused, an answer that is not JSON or not an object, `pimctl` missing or stuck,
  pimd's socket missing, each failure by its code with pimctl's own words beside it, every code one the
  page has its own sentence for, the script run as configd runs it;
- **the firewall hook** - `tools/test-firewall-hook.py`, 23 checks, os-quota's harness: the rules through
  each OPNsense's own method names (26.7, 26.7.3 to 26.7.8, 27.1), passes for PIM and IGMP on each chosen
  interface alone, IP options on IGMP only, nothing while off or with fewer than two interfaces, a name
  that is not an interface's left out, a refusing object not stopping the reload, the service in
  OPNsense's list while pimd can run and not with one interface or a candidate's interface not switched
  on;
- **the model** - `tools/test-model.php`, 40 checks: the rendezvous point's address and groups taken and
  refused, each refused once when the field's own type has refused it already, what a Save asks for on and
  off, what Apply refuses, and the model's XML in step with the templates;
- **the page's API** - `tools/test-mvc.php`, 9 checks: Apply as OPNsense's reconfigure with the filter in
  it, refused with its reasons and pimd left stopped, the Status tab's answer;
- **the page's script** - `tools/test-page.py`, 18 checks: parsed by node, its markup, its tables and its
  API calls in step;
- **the installation** - `tools/test-install.py`, 39 checks, the installer, the removal, the package's
  scripts and `place-menu.sh` in a temporary root: every file laid down with its mode and taken away, the
  menu at XGS 69 or under Services, nothing copied with a syntax error, the package `pimd` installed when
  missing and removed only when the installer installed it and nothing else needs it, the Apply in its
  order, pimd not started with one interface or a candidate's interface not switched on, pimd stopped before anything goes, nothing done by the old package in an upgrade, every
  configd action asked for in the plugin's actions file, and its stop action against a stand-in that
  answers as rc.subr does: OK with nothing to stop, an error with a pimd that does not stop;
- **the self-update** - `tools/test-self-update.py`, 45 checks, as os-blocklists has it;
- **the strings** - `tools/check-strings.py`: each of the 90 strings the GUI shows is in `source.json`;
  32 have their Arabic in opnsense-arabic already, the other 58 wait for it there;
- **the rest** - every installed file removed by the uninstaller (`tools/check-uninstall.sh`), `php -l`,
  `py_compile` and pyflakes, `sh -n`, XML and JSON, nothing private, no Arabic in the code, the copyright
  line; and, by hand, the page kit (kit).

Not tested: anything on an appliance (above) - not yet run on an appliance.

## Installation

It is not in the OPNsense plugin repository, so there is no `pkg install os-pimd`, and there is no
release yet.

**From a checkout** of this repository, on the firewall, as root:

```sh
sh install/install.sh
```

It checks the PHP with `php -l` and the Python with `py_compile` before anything is copied, installs
OPNsense's package `pimd` when it is not there, copies `src/` onto `/usr/local`, puts the page in the menu
(`place-menu.sh`: XGS with os-xgs-npu, Services without), and does what the page's Apply does. pimd does
not run until it is turned on in Settings with two interfaces and applied. Safe to run again: the settings
in config.xml are kept.

`sh install/uninstall.sh` stops pimd, removes the files the templates wrote and the plugin's own, reloads
the filter without its rules, and removes the package `pimd` when the installer installed it and nothing
else needs it. The settings stay in config.xml.

**From a package**, once there is a release: `tools/make-package.sh` builds it on a firewall, and
`release.yml` in a FreeBSD virtual machine for each release, as os-blocklists does; the package depends on
`pimd`.

## Updates

As os-blocklists: taken by hand, to this repository's **releases** - from **XGS: Updates**, its
*Plugins* tab, where an os-xgs-npu that lists this plugin is installed, or by running
`/usr/local/opnsense/scripts/pimd/self-update.py` (`check` to ask). A release is installed only as its
owner signed it (`release.json` and its Ed25519 signature, the public key in `release-keys/`), only
forward, by the `install/install.sh` it carries. No cron entry runs it.

## Where it fits

It is one part of the [os-xgs-npu](https://github.com/AbdelmonemAwad/os-xgs-npu) project, which puts OPNsense on XGS hardware, and works the way its other plugins do: changes by pull request, a release installed from **XGS: Updates**, its Arabic in [opnsense-arabic](https://github.com/AbdelmonemAwad/opnsense-arabic)'s catalogue. It installs the same on a plain OPNsense, where pf alone carries the traffic. For one network's hosts to receive a stream from another without PIM routers, OPNsense's own IGMP Proxy is the simpler way.

## Licence

BSD 2-Clause - see [LICENSE](LICENSE).
