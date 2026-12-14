CENTER_WALL = 19

DEFAULTS = {"N": 250, "m": 0.2, "u": 0.0, "s": 0.0, "h": 0.5, "p0": 0.5}

PRESETS = [
    {
        "name": "Drift vs N",
        "seed": 101,
        "N": 10,
        "m": 0.01,
        "walls": [],
    },
    {
        "name": "Isolation",
        "seed": 202,
        "N": 30,
        "m": 0.06,
        "walls": [CENTER_WALL],
    },
    {
        "name": "Blocked sweep",
        "seed": 303,
        "N": 100,
        "m": 0.08,
        "s": 0.05,
        "h": 0.5,
        "walls": [CENTER_WALL],
        "seed_left": True,
    },
    {
        "name": "Secondary contact",
        "seed": 404,
        "N": 30,
        "m": 0.06,
        "walls": [CENTER_WALL],
        "remove_walls_at": 300,
    },
]
