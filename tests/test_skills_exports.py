from bruhos.skills import CATALOG, catalog, positional_args


def test_catalog_and_positional_args_are_package_exports():
    assert catalog() == CATALOG
    assert positional_args()["walk_toward"] == "target"
