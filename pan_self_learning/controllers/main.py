# -*- coding: utf-8 -*-
"""The way back from the Pantalytics approval page: keep the value it brings,
signed in or not, then an administrator collects the key and lands on the
settings page. An ordinary link to this Odoo, not an OAuth redirect, so
there is no redirect URI to register per customer."""
from odoo import http
from odoo.http import request

RETURN_PATH = '/self_learning/pantalytics/return'
SETTINGS_URL = '/odoo/settings#pan_self_learning'


class SelfLearningController(http.Controller):

    @http.route(RETURN_PATH, type='http', auth='public')
    def pantalytics_return(self, confirm=None, **kwargs):
        request.env['pan.self.learning.link'].take_confirm(confirm)
        if request.env.user._is_public():
            return request.redirect('/web/login?redirect=' + RETURN_PATH)
        if request.env.user.has_group('base.group_system'):
            link = request.env['pan.self.learning.link'].current()
            if link:
                link.collect_on_return()
        return request.redirect(SETTINGS_URL)
