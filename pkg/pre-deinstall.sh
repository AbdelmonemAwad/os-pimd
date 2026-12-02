#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Copyright (c) 2026 Abdelmonem Awad <eg2@live.com>. BSD 2-Clause License.
#
# Run by pkg(8) before the files of os-pimd are removed. pimd is stopped here, through its rc script,
# which is the package pimd's and stays; the switch the templates wrote goes in post-deinstall.
#
# pkg runs the old package's pre-deinstall in an upgrade too, where nothing is to go: the new package's
# post-install stops and starts pimd itself. PKG_UPGRADE is set in that case and no other.
if [ -n "${PKG_UPGRADE}" ]; then
	exit 0
fi

if [ -x /usr/local/etc/rc.d/pimd ]; then
	/usr/local/etc/rc.d/pimd onestop > /dev/null 2>&1 || true
fi
