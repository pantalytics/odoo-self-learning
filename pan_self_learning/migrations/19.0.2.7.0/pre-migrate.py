# -*- coding: utf-8 -*-
"""The version check with its Uptime Kuma push moved to the App Store
(`pan_apps` 19.0.1.20.0, cron "Pantalytics Apps: version check").

* The push URL moves to `pan_apps.monitor_push_url`, unless one is set
  there already, and the old parameter goes.
* The old cron goes. CloudPepper runs `-u` next to the live crons, and this
  one runs every five minutes: a delete that collides with its run is given
  up in a savepoint, never the upgrade. The cron then goes with its model at
  the end of the upgrade, and the App Store takes over as soon as the model
  is gone from the code.
"""
import logging

_logger = logging.getLogger(__name__)

OLD = 'pan_self_learning.monitor_push_url'
NEW = 'pan_apps.monitor_push_url'
CRON = 'ir_cron_pan_self_learning_monitor'


def migrate(cr, version):
    if not version:
        return
    cr.execute("""
        INSERT INTO ir_config_parameter (key, value, create_uid, create_date,
                                         write_uid, write_date)
        SELECT %s, value, 1, now() at time zone 'UTC', 1, now() at time zone 'UTC'
          FROM ir_config_parameter
         WHERE key = %s AND coalesce(trim(value), '') != ''
           AND NOT EXISTS (SELECT 1 FROM ir_config_parameter WHERE key = %s)
    """, (NEW, OLD, NEW))
    cr.execute('DELETE FROM ir_config_parameter WHERE key = %s', (OLD,))

    cr.execute("""
        SELECT res_id FROM ir_model_data
         WHERE module = 'pan_self_learning' AND name = %s AND model = 'ir.cron'
    """, (CRON,))
    row = cr.fetchone()
    if not row:
        return
    try:
        with cr.savepoint():
            cr.execute("SET LOCAL lock_timeout = '5s'")
            cr.execute('SELECT ir_actions_server_id FROM ir_cron WHERE id = %s', (row[0],))
            action = cr.fetchone()
            cr.execute('DELETE FROM ir_cron WHERE id = %s', (row[0],))
            if action:
                cr.execute('DELETE FROM ir_act_server WHERE id = %s', (action[0],))
            cr.execute("""
                DELETE FROM ir_model_data
                 WHERE module = 'pan_self_learning' AND name = %s
            """, (CRON,))
    except Exception:  # noqa: BLE001 - the cron's run won; it goes with its model
        _logger.warning('[Self Learning] 19.0.2.7.0: the monitor cron is busy; '
                        'it goes with its model at the end of the upgrade')
