"""Recordings mask all text, always (no Odoo needed).

    python -m pytest -q tests/
"""
import pathlib

_ROOT = pathlib.Path(__file__).resolve().parents[1] / 'pan_self_learning'
_LOADER = (_ROOT / 'static' / 'src' / 'js' / 'posthog_loader.js').read_text()


def test_replay_masks_every_text_node():
    assert 'maskTextSelector: "*"' in _LOADER
    assert 'maskAllInputs: true' in _LOADER
    assert 'maskAllElementAttributes: true' in _LOADER
    assert 'blockSelector: "img, video, canvas, iframe, svg image"' in _LOADER


def test_autocapture_masks_text():
    assert 'mask_all_text: true,' in _LOADER
    assert 'mask_all_element_attributes: true' in _LOADER


def test_masking_is_not_a_setting():
    # A switch that can turn masking off is how replays came to show whole emails.
    assert 'cfg.mask_all_text' not in _LOADER
    for path in _ROOT.rglob('*'):
        if path.suffix in ('.py', '.xml', '.js') and 'migrations' not in path.parts:
            assert 'mask_all_text' not in path.read_text() or path == _ROOT / 'static' / 'src' / 'js' / 'posthog_loader.js', path
