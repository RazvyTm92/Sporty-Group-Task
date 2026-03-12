from resolver import merge


def test_merge_override():

    base = {
        "db": {
            "host": "localhost",
            "port": 5432
        }
    }

    override = {
        "db": {
            "host": "production"
        }
    }

    merged = merge(base, override)

    assert merged["db"]["host"] == "production"
    assert merged["db"]["port"] == 5432