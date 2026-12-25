# -*- coding: utf-8 -*-
"""Drop the "mask all text" parameter.

Up to 19.0.2.6.x recordings masked visible text only when
`pan_self_learning.mask_all_text` was on, and it shipped off, so session
replays showed whole emails. From 19.0.2.7.0 the loader masks every text
node, input and attribute and blocks images, always. Nothing reads the
parameter any more; it was `noupdate`, so the upgrade leaves the row and its
xml id behind unless this removes them.
"""
import logging

_logger = logging.getLogger(__name__)


def migrate(cr, version):
    if not version:
        return
    cr.execute("DELETE FROM ir_config_parameter WHERE key = 'pan_self_learning.mask_all_text'")
    rows = cr.rowcount
    cr.execute(
        "DELETE FROM ir_model_data WHERE module = 'pan_self_learning' "
        "AND name = 'param_mask_all_text'"
    )
    _logger.info('[Self Learning] 19.0.2.7.0: text is always masked in recordings; '
                 'removed the mask_all_text parameter (%s rows).', rows)
