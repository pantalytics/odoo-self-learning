"""Pure tests for pan_self_learning/environment.py (no Odoo needed)."""
import importlib.util
import pathlib

_PATH = pathlib.Path(__file__).resolve().parents[1] / 'pan_self_learning' / 'environment.py'
_spec = importlib.util.spec_from_file_location('environment', _PATH)
env = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(env)


def test_production_when_nothing_is_set():
    assert env.environment(None, None) == 'production'
    assert env.environment('', 'False') == 'production'


def test_neutralized_is_staging():
    # odoo-bin neutralize writes 'True'; set_param(True) also stores 'True'.
    assert env.environment(None, 'True') == 'staging'
    assert env.environment('', '1') == 'staging'


def test_explicit_wins_over_neutralized():
    assert env.environment('training', 'True') == 'training'
    assert env.environment(' Production ', 'True') == 'production'


def test_unknown_explicit_value_is_ignored():
    assert env.environment('prod', None) == 'production'
    assert env.environment('demo', 'True') == 'staging'
