#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""sign.available() and verify.available() check for installed packages
without executing pyHanko or pkcs11 __init__.py files at startup."""

import sys
import unittest
from unittest import mock

import _setup

sign = _setup.shared("app.sign")
verify = _setup.shared("app.verify")


class LazyAvailabilityTests(unittest.TestCase):
    def tearDown(self):
        sign.available.cache_clear()
        verify.available.cache_clear()

    def test_module_exists_does_not_import_target_or_parent(self):
        target = "xml.etree.ElementTree"
        for name in ("xml", "xml.etree", "xml.etree.ElementTree"):
            if name in sys.modules:
                self.skipTest(f"{name} already imported in this process")
        self.assertTrue(sign._module_exists(target))
        self.assertNotIn("xml", sys.modules)
        self.assertNotIn("xml.etree", sys.modules)
        self.assertNotIn(target, sys.modules)

    def test_module_exists_respects_blocked_sys_modules(self):
        with mock.patch.dict(sys.modules, {"pyhanko": None}):
            self.assertFalse(verify._module_exists("pyhanko.sign.validation.ades"))
            self.assertFalse(sign._module_exists("pyhanko.sign.pkcs11"))

    def test_sign_and_verify_available_do_not_import_heavy_packages(self):
        sign.available.cache_clear()
        verify.available.cache_clear()
        sign.available()
        verify.available()
        self.assertNotIn("pyhanko", sys.modules)
        self.assertNotIn("pkcs11", sys.modules)

    def test_available_returns_false_when_missing(self):
        sign.available.cache_clear()
        verify.available.cache_clear()
        with mock.patch.dict(sys.modules, {"pkcs11": None, "pyhanko": None}):
            self.assertFalse(sign.available())
            self.assertFalse(verify.available())


if __name__ == "__main__":
    unittest.main()
