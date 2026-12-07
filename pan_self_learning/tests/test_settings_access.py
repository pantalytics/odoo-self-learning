# -*- coding: utf-8 -*-
"""Only an administrator may change the link to Pantalytics, whichever door
the call comes through. The settings page's buttons run on the link row as
returned by `current()`, which is a sudo recordset; the guard must still see
the person who pressed the button."""
from odoo.exceptions import AccessError
from odoo.tests import new_test_user, tagged
from odoo.tests.common import TransactionCase


@tagged('post_install', '-at_install')
class TestSettingsAccess(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.link = cls.env['pan.self.learning.link'].sudo().create({
            'status': 'active',
            'key': 'mp_test_key',
        })
        cls.portal = new_test_user(cls.env, login='pan_sl_portal', groups='base.group_portal')
        cls.internal = new_test_user(cls.env, login='pan_sl_internal', groups='base.group_user')
        cls.admin = new_test_user(cls.env, login='pan_sl_admin',
                                  groups='base.group_user,base.group_system')

    def _settings(self, user):
        # An empty recordset, the way /web/dataset/call_kw and XML-RPC
        # call a button method with `args: [[]]`.
        return self.env['res.config.settings'].with_user(user)

    def _assert_untouched(self):
        self.link.invalidate_recordset()
        self.assertEqual(self.link.status, 'active')
        self.assertEqual(self.link.sudo().key, 'mp_test_key')

    def test_disconnect_refused_for_portal(self):
        with self.assertRaises(AccessError):
            self._settings(self.portal).action_pan_self_learning_disconnect()
        self._assert_untouched()

    def test_disconnect_refused_for_internal_user(self):
        with self.assertRaises(AccessError):
            self._settings(self.internal).action_pan_self_learning_disconnect()
        self._assert_untouched()

    def test_check_refused_for_portal(self):
        with self.assertRaises(AccessError):
            self._settings(self.portal).action_pan_self_learning_check()

    def test_check_refused_for_internal_user(self):
        with self.assertRaises(AccessError):
            self._settings(self.internal).action_pan_self_learning_check()

    def test_connect_refused_for_internal_user(self):
        with self.assertRaises(AccessError):
            self._settings(self.internal).action_pan_self_learning_connect()

    def test_guard_on_sudo_recordset_sees_real_user(self):
        # The row as current() hands it out, called by a non-admin.
        link = self.env['pan.self.learning.link'].with_user(self.internal).current()
        self.assertTrue(link.env.su)
        with self.assertRaises(AccessError):
            link.action_disconnect()
        with self.assertRaises(AccessError):
            link.action_check_approval()
        self._assert_untouched()

    def test_admin_can_disconnect(self):
        action = self._settings(self.admin).action_pan_self_learning_disconnect()
        self.assertEqual(action.get('tag'), 'reload')
        self.link.invalidate_recordset()
        self.assertEqual(self.link.status, 'not_connected')
        self.assertFalse(self.link.sudo().key)

    def test_admin_can_check(self):
        # Not pending and no key: nothing to collect, no call out, a reload.
        self.link.sudo().write({'status': 'not_connected', 'key': False})
        action = self._settings(self.admin).action_pan_self_learning_check()
        self.assertEqual(action.get('tag'), 'reload')

    def test_superuser_still_passes(self):
        # Shell scripts and server-side jobs run as the superuser.
        link = self.env['pan.self.learning.link'].current()
        link.action_disconnect()
        self.assertEqual(link.status, 'not_connected')
