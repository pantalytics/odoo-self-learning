# -*- coding: utf-8 -*-
from odoo.tests import HttpCase, TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestSessionInfoEnvironment(TransactionCase):
    """The environment every Self Learning event carries (#48)."""

    def _environment(self):
        return self.env["ir.http"]._pan_self_learning_config()["environment"]

    def setUp(self):
        super().setUp()
        self.icp = self.env["ir.config_parameter"].sudo()
        self.icp.set_param("pan_self_learning.environment", False)
        self.icp.set_param("database.is_neutralized", False)

    def test_production_by_default(self):
        self.assertEqual(self._environment(), "production")

    def test_neutralized_database_is_staging(self):
        self.icp.set_param("database.is_neutralized", True)
        self.assertEqual(self._environment(), "staging")

    def test_explicit_setting_wins(self):
        self.icp.set_param("database.is_neutralized", True)
        self.icp.set_param("pan_self_learning.environment", "training")
        self.assertEqual(self._environment(), "training")



@tagged("post_install", "-at_install")
class TestSessionInfoRoute(HttpCase):
    """The block reaches the web client through the real session_info route."""

    def test_session_info_carries_the_environment(self):
        self.env["ir.config_parameter"].sudo().set_param("pan_self_learning.environment", "training")
        self.authenticate("admin", "admin")
        info = self.make_jsonrpc_request("/web/session/get_session_info")
        self.assertEqual(info["pan_self_learning"]["environment"], "training")
