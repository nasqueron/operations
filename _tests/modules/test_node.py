#!/usr/bin/env python3

from unittest_data_provider import data_provider
import unittest

import salt_test_case
import node


class Testinstance(unittest.TestCase, salt_test_case.SaltTestCase):
    def setUp(self):
        self.initialize_mocks()
        self.instance = node

        self.mock_pillar("data/forests.yaml")

        self.mock_grains()
        self.grains["id"] = "egladil"

    def test_get_wwwroot(self):
        self.assertEqual("wwwroot/lothlorien.forest/egladil", node.get_wwwroot())
        self.assertEqual("wwwroot/entwash.node/www", node.get_wwwroot("entwash"))

    def test_filter_by_role(self):
        node_key = self.grains["id"]

        self.assertEqual(["Caras Galadhon"], node.filter_by_role("items_by_role"))

        self.assertEqual(["Onodlo"], node.filter_by_role("items_by_role", "entwash"))

        # No role
        self.pillar["nodes"][node_key]["roles"] = []
        self.assertEqual([], node.filter_by_role("items_by_role"))

        # More than one role
        self.pillar["nodes"][node_key]["roles"] = ["border", "treecity"]
        self.assertEqual(
            ["Caras Galadhon", "Onodlo"], sorted(node.filter_by_role("items_by_role"))
        )

    def test_filter_by_role_with_star(self):
        node_key = self.grains["id"]

        self.assertEqual(
            ["Air", "Caras Galadhon"], node.filter_by_role("items_by_role_with_star")
        )

        self.assertEqual(
            ["Air", "Onodlo"], node.filter_by_role("items_by_role_with_star", "entwash")
        )

        # No role
        self.pillar["nodes"][node_key]["roles"] = []
        self.assertEqual(["Air"], node.filter_by_role("items_by_role_with_star"))

        # More than one role
        self.pillar["nodes"][node_key]["roles"] = ["border", "treecity"]
        self.assertEqual(
            ["Air", "Caras Galadhon", "Onodlo"],
            sorted(node.filter_by_role("items_by_role_with_star")),
        )

    def test_filter_by_name(self):
        self.assertEqual(["Caras Galadhon"], node.filter_by_name("items_by_name"))

        self.assertEqual(
            ["Caras Galadhon"], node.filter_by_name("items_by_name", "egladil")
        )

        self.grains["id"] = "entwash"
        self.assertEqual([], node.filter_by_name("items_by_name"))

    def test_filter_by_name_with_star(self):
        self.assertEqual(
            ["Air", "Caras Galadhon"], node.filter_by_name("items_by_name_with_star")
        )

        self.assertEqual(
            ["Air", "Caras Galadhon"],
            node.filter_by_name("items_by_name_with_star", "egladil"),
        )

        self.grains["id"] = "entwash"
        self.assertEqual(["Air"], node.filter_by_name("items_by_name_with_star"))

    def test_has_duid(self):
        interface = self.pillar["nodes"]["egladil"]["network"]["interfaces"]["public"]
        interface["ipv6"] = {}
        interface["flags"] = ["ipv6_dhcp_duid"]

        self.assertTrue(node.has_duid())
        self.assertFalse(node.has_duid("entwash"))

    def test_no_duid_without_flags(self):
        interface = self.pillar["nodes"]["egladil"]["network"]["interfaces"]["public"]
        interface["ipv6"] = {}
        self.assertFalse(node.has_duid())

    def test_no_duid_without_ipv6(self):
        interface = self.pillar["nodes"]["egladil"]["network"]["interfaces"]["public"]
        interface["flags"] = ["ipv6_dhcp_duid"]
        self.assertFalse(node.has_duid())

    def test_get_ipv6_list(self):
        self.grains["ipv6"] = [
            "::1",
            "2001:470:1f13:ce7:ca5:cade:fab:1e",
            "2001:470:1f12:ce7::2",
        ]

        self.assertEqual(
            "[::1] [2001:470:1f13:ce7:ca5:cade:fab:1e] [2001:470:1f12:ce7::2]",
            node.get_ipv6_list(),
        )

    resolved_networks = lambda: (
        (
            "egladil",
            {
                "ipv4_address": "1.2.3.4",
                "ipv4_gateway": "1.2.3.254",
            },
        ),
        (
            "entwash",
            {
                "ipv4_address": "172.27.27.5",
                "ipv4_gateway": "172.27.27.1",
            },
        ),
    )

    @data_provider(resolved_networks)
    def test_resolve_network(self, id, expected):
        self.grains["id"] = id
        self.assertIsSubsetDict(expected, node.resolve_network())

    def test_resolve_network_without_gateway(self):
        expected = {
            "ipv4_address": "172.27.27.5",
            "ipv4_gateway": "",
        }

        self.grains["id"] = "entwash"
        del self.pillar["nodes"]["entwash"]["network"]["interfaces"]["net02"]["ipv4"][
            "gateway"
        ]

        self.assertIsSubsetDict(expected, node.resolve_network())

    def test_resolve_network_without_any_network(self):
        expected = {
            "ipv4_address": "",
            "ipv4_gateway": "",
        }

        self.grains["id"] = "entwash"
        del self.pillar["nodes"]["entwash"]["network"]

        self.assertIsSubsetDict(expected, node.resolve_network())

    def assertIsSubsetDict(self, expected, actual):
        for k, v in expected.items():
            self.assertIn(k, actual)
            self.assertEqual(v, actual[k], f"Unexpected value for key {k} in {actual}")

    def test_get_carp_entries_returns_expected_values_and_ignores_non_carp(self):
        expected = [
            {
                "device": "net01",
                "interface_name": "public",
                "vhid": 1,
                "vip": "1.2.3.10",
                "peer": "1.2.3.5",
                "advskew": 0,
            }
        ]

        self.assertEqual(expected, node.get_carp_entries())

    def test_get_carp_entries_fhrp_is_empty(self):
        self.grains["id"] = "entwash"
        self.assertEqual([], node.get_carp_entries())


if __name__ == "__main__":
    unittest.main()
