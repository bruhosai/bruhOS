from bruhos.brain.adapters.lfm3_omni import plan_schema
from bruhos.skills import CATALOG


def _kick_foot_enum(schema):
    for call in schema["properties"]["plan"]["items"]["anyOf"]:
        if call["properties"]["skill"]["const"] == "kick":
            return call["properties"]["args"]["properties"]["foot"]["enum"]
    raise AssertionError("kick call missing from schema")


def test_plan_schema_enum_does_not_alias_the_catalog_choices():
    schema = plan_schema(CATALOG)
    enum = _kick_foot_enum(schema)
    assert enum == ["left", "right"]
    enum.append("middle")
    kick = next(spec for spec in CATALOG if spec["skill"] == "kick")
    assert kick["args"]["foot"]["choices"] == ["left", "right"]
