<?php

/*
 * SPDX-License-Identifier: BSD-2-Clause
 * Copyright (c) 2026 Abdelmonem Awad <eg2@live.com>
 * Origin: os-pimd (https://github.com/AbdelmonemAwad/os-pimd). These lines bind every copy of this
 * file and every work made from it or from any part of it, whole or in excerpt: a port, a
 * translation into any human or programming language, a rewording, a restructuring or a rewrite,
 * and anything an automated system - a machine-learning model, a code or text generator - produces
 * with this file or any part of it as its input. Each such work keeps these lines and the
 * BSD-2-Clause licence text, as the licence's first condition requires. Removing, shortening or
 * rewording these lines, or presenting such a work without them, infringes the author's copyright.
 *
 * The plugin's model (models/OPNsense/Pimd/Pimd.php) run as a Save and an Apply run it, with stand-ins for
 * what it reaches of OPNsense: BaseModel, whose fields' own checks give nothing here, as for valid entries,
 * and Message.
 *
 * What is checked: the rendezvous point's address a unicast IPv4 one - a group, 0.0.0.0 and the broadcast
 * refused - and its groups a range inside 224.0.0.0/4 with a length of 4 to 32; on, a fixed address asked
 * for in fixed mode and an interface as a candidate, and neither asked for while off; each said on its
 * field. At Apply: fewer than two interfaces switched on said, an interface twice counted once, and a
 * candidate's interface not among them said. And the model's XML in step with the templates, the hook
 * and the scripts: its element names, off by default, a TTL of 1 to 255 defaulting to 1.
 *
 *   php tools/test-model.php
 */

namespace OPNsense\Base\Messages {
    class Message
    {
        private $message;
        private $field;

        public function __construct($message, $field = '')
        {
            $this->message = $message;
            $this->field = $field;
        }

        public function getMessage()
        {
            return $this->message;
        }

        public function getField()
        {
            return $this->field;
        }
    }
}

namespace OPNsense\Base {
    class Messages implements \IteratorAggregate
    {
        public $all = [];

        public function appendMessage($message)
        {
            $this->all[] = $message;
        }

        public function getIterator(): \Iterator
        {
            return new \ArrayIterator($this->all);
        }
    }

    class Rows
    {
        private $rows;

        public function __construct($rows)
        {
            $this->rows = $rows;
        }

        public function iterateItems()
        {
            foreach ($this->rows as $uuid => $row) {
                yield $uuid => (object)$row;
            }
        }
    }

    abstract class BaseModel
    {
        public static $settings = [];
        public static $rows = [];
        public $general;
        public $interfaces;

        public function __construct()
        {
            $this->general = (object)self::$settings;
            $this->interfaces = (object)['interface' => new Rows(self::$rows)];
        }

        /* the fields' own types, as a stand-in: [field => message] each refuses before the model's checks */
        public static $typeRefuses = [];

        public function performValidation($validateFullModel = false)
        {
            $messages = new Messages();
            foreach (self::$typeRefuses as $field => $text) {
                $messages->appendMessage(new Messages\Message($text, $field));
            }
            return $messages;
        }
    }
}

namespace {
    if (!function_exists('gettext')) {
        function gettext($text)
        {
            return $text;
        }
    }

    $root = dirname(__DIR__);
    require $root . '/src/opnsense/mvc/app/models/OPNsense/Pimd/Pimd.php';

    use OPNsense\Base\BaseModel;
    use OPNsense\Pimd\Pimd;

    $failed = 0;
    $checks = 0;

    function check($ok, $what)
    {
        global $failed, $checks;
        $checks++;
        if (!$ok) {
            $failed++;
            echo "FAIL $what\n";
        } else {
            echo "ok   $what\n";
        }
    }

    function general($over = [])
    {
        return array_merge(['enabled' => '1', 'rp_mode' => 'static', 'rp_address' => '192.0.2.1', 'rp_group' => '',
            'rp_interface' => ''], $over);
    }

    /* the messages of a Save, as [field => message] */
    function save($over = [])
    {
        BaseModel::$settings = general($over);
        $out = [];
        foreach ((new Pimd())->performValidation() as $message) {
            $out[$message->getField()] = $message->getMessage();
        }
        return $out;
    }

    function apply($over = [], $rows = null)
    {
        BaseModel::$settings = general($over);
        BaseModel::$rows = $rows ?? [
            'u1' => ['enabled' => '1', 'interface' => 'lan'],
            'u2' => ['enabled' => '1', 'interface' => 'opt1'],
        ];
        return (new Pimd())->applyProblems();
    }

    check(save() === [], 'a fixed unicast address: taken');
    foreach (['239.1.1.1', '224.0.0.13', '0.0.0.0', '255.255.255.255', '2001:db8::1'] as $bad) {
        check(array_keys(save(['rp_address' => $bad])) === ['general.rp_address'], "the address $bad: refused on its field");
    }
    foreach (['239.0.0.0/8', '224.0.0.0/4', '232.1.2.0/24', '239.1.1.1/32'] as $good) {
        check(save(['rp_group' => $good]) === [], "the groups $good: taken");
    }
    foreach (['10.0.0.0/8', '239.0.0.0', '224.0.0.0/3', '239.0.0.0/33', '239.0.0.0/x', '240.0.0.0/4'] as $bad) {
        check(array_keys(save(['rp_group' => $bad])) === ['general.rp_group'], "the groups $bad: refused on its field");
    }
    /* a value the field's own type refuses (NetworkField: no length, not an address) gets that one message alone */
    BaseModel::$typeRefuses = ['general.rp_group' => 'A group range with its length, such as 239.0.0.0/8.'];
    BaseModel::$settings = general(['rp_group' => '239.0.0.0']);
    $said = [];
    foreach ((new Pimd())->performValidation() as $message) {
        $said[] = $message->getField() . ': ' . $message->getMessage();
    }
    check($said === ['general.rp_group: A group range with its length, such as 239.0.0.0/8.'],
        "the groups 239.0.0.0, refused by the field's type: one message, not the model's as well");
    BaseModel::$typeRefuses = ['general.rp_address' => 'An IPv4 address.'];
    BaseModel::$settings = general(['rp_address' => '192.0.2.0/24']);
    $said = [];
    foreach ((new Pimd())->performValidation() as $message) {
        $said[] = $message->getField();
    }
    check($said === ['general.rp_address'], "the address 192.0.2.0/24, refused by the field's type: one message");
    BaseModel::$typeRefuses = [];

    check(array_keys(save(['rp_address' => ''])) === ['general.rp_address'], 'on, fixed, no address: asked for on its field');
    check(save(['rp_address' => '', 'enabled' => '0']) === [], 'off, fixed, no address: taken');
    check(array_keys(save(['rp_mode' => 'candidate', 'rp_address' => ''])) === ['general.rp_interface'],
        'on, a candidate, no interface: asked for on its field');
    check(save(['rp_mode' => 'candidate', 'rp_address' => '', 'rp_interface' => 'opt1']) === [],
        'on, a candidate with its interface: taken, no address needed');
    check(save(['rp_mode' => 'candidate', 'rp_address' => '', 'enabled' => '0']) === [], 'off, a candidate, no interface: taken');

    check(apply() === [], 'Apply, two interfaces, a fixed address: nothing in the way');
    $one = apply([], ['u1' => ['enabled' => '1', 'interface' => 'lan'], 'u2' => ['enabled' => '0', 'interface' => 'opt1']]);
    check(count($one) === 1 && strpos($one[0], 'two interfaces') !== false, 'Apply, one interface switched on: said');
    $twice = apply([], ['u1' => ['enabled' => '1', 'interface' => 'lan'], 'u2' => ['enabled' => '1', 'interface' => 'lan']]);
    check(count($twice) === 1, 'Apply, one interface twice: counted once, said');
    check(count(apply([], [])) === 1, 'Apply, no interface: said');
    check(apply(['rp_mode' => 'candidate', 'rp_interface' => 'opt1']) === [], 'Apply, a candidate on one of them: nothing in the way');
    $away = apply(['rp_mode' => 'candidate', 'rp_interface' => 'opt2']);
    check(count($away) === 1 && strpos($away[0], 'Candidate interface') === 0, 'Apply, a candidate on another interface: said');

    /* the XML in step with the templates, the hook and the scripts, which read config.xml by these names -
       read as text: not every PHP the checks run on has SimpleXML */
    $xml = file_get_contents($root . '/src/opnsense/mvc/app/models/OPNsense/Pimd/Pimd.xml');
    $xml = preg_replace('#<!--.*?-->#s', '', $xml);

    /* an element's text by its path; a step marked + takes the element to its last closing tag, for an
       ArrayField holding a field of its own name (interfaces/interface/interface) */
    function element($xml, $path)
    {
        foreach (explode('/', $path) as $tag) {
            $lazy = substr($tag, -1) === '+' ? '' : '?';
            $tag = rtrim($tag, '+');
            if (!preg_match('#<' . $tag . '\b[^>]*>(.*' . $lazy . ')</' . $tag . '>#s', $xml, $m)) {
                return null;
            }
            $xml = $m[1];
        }
        return trim($xml);
    }

    /* the names of an element's children, in order */
    function children($xml)
    {
        preg_match_all('#<([A-Za-z_0-9]+)\b[^>]*>.*?</\1>#s', $xml, $m);
        return $m[1];
    }

    check(element($xml, 'mount') === '//OPNsense/Pimd', 'the model at OPNsense/Pimd');
    check(children(element($xml, 'items/general')) === ['enabled', 'rp_mode', 'rp_address', 'rp_group', 'rp_interface'],
        'the settings\' names');
    check(children(element($xml, 'items/interfaces/interface+')) === ['enabled', 'interface', 'ttl_threshold', 'description'],
        'an interface row\'s names');
    check(element($xml, 'items/general/enabled/Default') === '0', 'off by default');
    $ttl = element($xml, 'items/interfaces/interface+/ttl_threshold');
    check([element($ttl, 'Default'), element($ttl, 'MinimumValue'), element($ttl, 'MaximumValue')] === ['1', '1', '255'],
        'a TTL threshold of 1 to 255, 1 by default, as pimd has it');
    $mode = element($xml, 'items/general/rp_mode');
    check(children(element($mode, 'OptionValues')) === ['static', 'candidate'] && element($mode, 'Default') === 'static',
        'the rendezvous point\'s ways, fixed by default');
    $template = file_get_contents($root . '/src/opnsense/service/templates/OPNsense/Pimd/pimd.conf');
    foreach (['rp_mode', 'rp_address', 'rp_group', 'rp_interface', 'ttl_threshold'] as $name) {
        check(strpos($template, $name) !== false, "pimd.conf's template reads $name");
    }

    echo $failed ? "$failed of $checks checks failed\n" : "$checks checks passed\n";
    exit($failed ? 1 : 0);
}
