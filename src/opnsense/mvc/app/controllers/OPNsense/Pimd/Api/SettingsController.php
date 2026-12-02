<?php

/*
 * SPDX-License-Identifier: BSD-2-Clause
 * Copyright (c) 2026 Abdelmonem Awad <eg2@live.com>
 * Origin: os-pimd (https://github.com/AbdelmonemAwad/os-pimd). Any copy, port, translation or
 * rewrite of this file, by any person or tool, must keep these lines and the BSD-2-Clause licence
 * text; removing them infringes the author's copyright.
 */

namespace OPNsense\Pimd\Api;

use OPNsense\Base\ApiMutableModelControllerBase;

class SettingsController extends ApiMutableModelControllerBase
{
    protected static $internalModelName = 'pimd';
    protected static $internalModelClass = '\OPNsense\Pimd\Pimd';

    /* the interfaces pimd runs on, each with its TTL threshold */

    public function searchInterfacesAction()
    {
        return $this->searchBase('interfaces.interface', ['enabled', 'interface', 'ttl_threshold', 'description'], 'interface');
    }

    public function getInterfaceAction($uuid = null)
    {
        return $this->getBase('interface', 'interfaces.interface', $uuid);
    }

    public function addInterfaceAction()
    {
        return $this->addBase('interface', 'interfaces.interface');
    }

    public function setInterfaceAction($uuid)
    {
        return $this->setBase('interface', 'interfaces.interface', $uuid);
    }

    public function delInterfaceAction($uuid)
    {
        return $this->delBase('interfaces.interface', $uuid);
    }

    public function toggleInterfaceAction($uuid, $enabled = null)
    {
        return $this->toggleBase('interfaces.interface', $uuid, $enabled);
    }
}
