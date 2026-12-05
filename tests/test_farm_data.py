import random

import farm_data


def test_plant():
    state = farm_data.create_state(1)

    farm_data.plant(state, "wheat")
    assert state['stages']["wheat"] == 1
    assert state['stages']["carrot"] == 0

    farm_data.plant(state, "wheat")
    assert state['stages']["wheat"] == 1

    farm_data.plant(state, "banana")
    assert "banana" not in state['stages']


def test_water():
    state = farm_data.create_state(1)
    farm_data.plant(state, "wheat")

    assert farm_data.water(state, "wheat") == 2
    assert state['stages']["wheat"] == 2

    assert farm_data.water(state, "carrot") is None
    assert state['stages']["carrot"] == 0

    state['stages']["wheat"] = farm_data.MAX_STAGE
    assert farm_data.water(state, "wheat") == farm_data.MAX_STAGE


def test_add_ready():
    ready = set()

    farm_data.add_ready(ready, "wheat")
    assert ready == {"wheat"}

    farm_data.add_ready(ready, "wheat")
    assert ready == {"wheat"}


def test_ready_crops():
    stages = {"wheat": 3, "carrot": 1, "potato": 4}

    assert farm_data.ready_crops(stages) == ["wheat", "potato"]


def test_update_ready():
    state = farm_data.create_state(1)
    state['stages'] = {"wheat": 3, "carrot": 1}

    farm_data.update_ready(state)
    assert state['ready'] == {"wheat"}

    farm_data.update_ready(state)
    assert state['ready'] == {"wheat"}


def test_harvest():
    state = {
        "money": 100,
        "stages": {"wheat": 3, "carrot": 1},
        "ready": {"wheat"},
    }

    assert farm_data._harvest(state, "wheat") == 50
    assert state["money"] == 150
    assert state["stages"]["wheat"] == 0
    assert state["ready"] == set()


def test_random_harvest():
    lucky_state = {
        "money": 100,
        "stages": {"wheat": 3},
        "ready": {"wheat"},
        "random": {"gen": random.Random("4")},
    }

    assert farm_data.harvest_with_random_crop(lucky_state, "wheat") == 100
    assert lucky_state["money"] == 200

    normal_state = {
        "money": 100,
        "stages": {"wheat": 3},
        "ready": {"wheat"},
        "random": {"gen": random.Random("0")},
    }

    assert farm_data.harvest_with_random_crop(normal_state, "wheat") == 50
    assert normal_state["money"] == 150


def test_rain():
    state = {
        "stages": {"wheat": 1, "carrot": 0},
        "ready": set(),
    }

    farm_data.rain(state)

    assert state["stages"] == {"wheat": 2, "carrot": 0}
    assert state["ready"] == set()

    state["stages"]["wheat"] = 2
    farm_data.rain(state)

    assert state["stages"]["wheat"] == farm_data.MAX_STAGE
    assert state["ready"] == {"wheat"}


def test_pests():
    state = {
        "stages": {"wheat": 2, "carrot": 3},
        "ready": {"carrot"},
    }

    farm_data.pests(state)

    assert state["stages"] == {"wheat": 0, "carrot": 0}
    assert state["ready"] == set()
