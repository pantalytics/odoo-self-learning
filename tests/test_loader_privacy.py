"""The browser loader never lets autocapture send the text of a clicked element.

In Odoo a click lands on a list cell or a record link, so $el_text would carry
a customer name or an amount (issue #49). posthog-js leaves that text out only
with `mask_all_text: true`; the instance setting governs replay only.
"""
import pathlib
import re

_LOADER = (
    pathlib.Path(__file__).resolve().parents[1]
    / 'pan_self_learning' / 'static' / 'src' / 'js' / 'posthog_loader.js'
)


def _init_options():
    src = _LOADER.read_text()
    start = src.index('posthog.init(')
    return src[start:src.index('loaded:', start)]


def test_autocapture_text_is_always_masked():
    opts = _init_options()
    assert re.search(r'^\s*mask_all_text:\s*true,\s*$', opts, re.M), opts
    assert 'mask_all_text: !!cfg' not in opts


def test_element_attributes_and_inputs_stay_masked():
    opts = _init_options()
    assert 'mask_all_element_attributes: true' in opts
    assert 'maskAllInputs: true' in opts


def test_replay_text_masking_still_follows_the_setting():
    opts = _init_options()
    assert 'maskTextSelector: cfg.mask_all_text ? "*" : undefined' in opts
