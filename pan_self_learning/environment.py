# -*- coding: utf-8 -*-
"""Which kind of database this is: production, staging or training.

Every Self Learning event carries the answer as `pan_environment`, so the
scan and the adoption number count production only (issue #48). Pure, so
tests/ can run it without Odoo.

The order:
1. `pan_self_learning.environment`, set by hand on the database, wins.
2. A neutralized database (Odoo's own `database.is_neutralized`, written by
   `odoo-bin neutralize` and by the hosts that copy production to staging)
   is staging.
3. Anything else is production.

No guess from the host name or the database name: a wrong guess would drop
a customer's production out of the scan without anyone seeing it.
"""

ENVIRONMENTS = ("production", "staging", "training")

TRUE_VALUES = ("1", "true", "yes")


def environment(explicit, neutralized):
    """explicit: the value of `pan_self_learning.environment` or None/"".
    neutralized: the value of `database.is_neutralized` or None/""."""
    value = (explicit or "").strip().lower()
    if value in ENVIRONMENTS:
        return value
    if str(neutralized or "").strip().lower() in TRUE_VALUES:
        return "staging"
    return "production"
