import json
import random

import pytest

import farm_data
import storage


def make_state(money, animals_count, stages, ready, seed):
    return {
        'money': money,
        'animals_count': animals_count,
        'stages': dict(stages),
        'ready': set(ready),
        'random': {
            'seed': seed,
            'gen': random.Random(seed),
        },
    }


STATES = [
    make_state(100, 0, farm_data.make_stages(), set(), 1),
    make_state(250, 2, {'wheat': 3, 'carrot': 0}, {'wheat'}, 10),
    make_state(0, 5, {}, set(), 'abc'),
]


@pytest.mark.parametrize('state', STATES)
def test_save_and_load_roundtrip(state, tmp_path):
    path = tmp_path / 'farm_state.json'

    storage.save_farm(state, path)
    loaded = storage.load_farm(path)

    assert loaded['money'] == state['money']
    assert loaded['animals_count'] == state['animals_count']
    assert loaded['stages'] == state['stages']
    assert loaded['ready'] == state['ready']
    assert loaded['random']['seed'] == state['random']['seed']
    assert isinstance(loaded['random']['gen'], random.Random)


@pytest.mark.parametrize('state', STATES)
def test_saved_file_is_valid_json(state, tmp_path):
    path = tmp_path / 'farm_state.json'

    storage.save_farm(state, path)
    data = json.loads(path.read_text(encoding='utf-8'))

    assert data['money'] == state['money']
    assert data['stages'] == state['stages']
    assert data['ready'] == sorted(state['ready'])
    assert data['random'] == {'seed': state['random']['seed']}


def test_load_missing_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        storage.load_farm(tmp_path / 'missing.json')


@pytest.mark.parametrize(
    'content',
    [
        '{ это не json',
        '',
        '[]',
        '{"money": 100}',
        '{"money": 100, "animals_count": 0, "stages": [], "ready": [], "random": {"seed": 1}}',
        '{"money": 100, "animals_count": 0, "stages": {}, "ready": "wheat", "random": {"seed": 1}}',
        '{"money": 100, "animals_count": 0, "stages": {}, "ready": [], "random": {}}',
    ],
)
def test_load_invalid_json_raises_value_error(content, tmp_path):
    path = tmp_path / 'farm_state.json'
    path.write_text(content, encoding='utf-8')

    with pytest.raises(ValueError):
        storage.load_farm(path)
