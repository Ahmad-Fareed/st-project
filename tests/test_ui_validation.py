"""Binds features/ui-validation.feature to pytest.

`scenarios()` reads the feature file and creates one pytest test per Scenario
(and one per Examples row of a Scenario Outline). The steps are found in tests/step_defs/.
"""
from pytest_bdd import scenarios

scenarios("ui-validation.feature")
