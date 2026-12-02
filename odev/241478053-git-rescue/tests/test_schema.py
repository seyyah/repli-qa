import copy

import pytest
from jsonschema import Draft202012Validator

from router import selection
from schemas import RESPONSE_SCHEMA, strict_json, valid_response

VALID = selection("git-merge-conflict", .95, "Çakışma bulundu.")


def test_schema_contract():
    Draft202012Validator.check_schema(RESPONSE_SCHEMA)
    assert valid_response(VALID)


@pytest.mark.parametrize("confidence", [0, 1, .5])
def test_valid_confidence(confidence):
    assert valid_response({**VALID, "confidence": confidence})


@pytest.mark.parametrize("patch", [
    {"confidence": -.01}, {"confidence": 1.01}, {"confidence": "0.9"},
    {"confidence": True}, {"confidence": float("nan")}, {"confidence": float("inf")},
    {"clip_id": "missing"}, {"clip_id": "waiting-loop"}, {"category": "status"},
    {"fallback": "false"}, {"fallback": True}, {"reason": " \t"},
    {"reason": "a" * 161}, {"extra": 1}, {"clip_id": []}, {"category": 12},
])
def test_invalid_fields(patch):
    assert not valid_response({**VALID, **patch})


@pytest.mark.parametrize("key", list(VALID))
def test_missing_fields(key):
    response = copy.deepcopy(VALID)
    del response[key]
    assert not valid_response(response)


@pytest.mark.parametrize("text", ['{"x": 0, "x": 1}', '{"x": NaN}', '{"x": Infinity}', '[] extra'])
def test_nonstandard_json_rejected(text):
    with pytest.raises(ValueError):
        strict_json(text)
