import json

from farm_data import create_state

DEFAULT_FILENAME = 'farm_state.json'

FILE_FIELDS = ('money', 'animals_count', 'stages', 'ready', 'random')


def state_to_dict(state):
    return {
        'money': state['money'],
        'animals_count': state['animals_count'],
        'stages': dict(state['stages']),
        'ready': sorted(state['ready']),
        'random': {'seed': state['random']['seed']},
    }


def state_from_dict(data):
    _validate_state(data)

    state = create_state(data['random']['seed'])
    state['money'] = data['money']
    state['animals_count'] = data['animals_count']
    state['stages'] = dict(data['stages'])
    state['ready'] = set(data['ready'])
    return state


def _validate_state(data):
    if not isinstance(data, dict):
        raise ValueError('Состояние фермы должно быть JSON-объектом')

    missing = set(FILE_FIELDS) - set(data)
    if missing:
        raise ValueError(
            f'В состоянии фермы нет полей: {", ".join(sorted(missing))}'
        )

    if not isinstance(data['stages'], dict):
        raise ValueError('Поле "stages" должно быть объектом')

    if not isinstance(data['ready'], list):
        raise ValueError('Поле "ready" должно быть списком')

    if not isinstance(data['random'], dict) or 'seed' not in data['random']:
        raise ValueError('Поле "random" должно содержать seed')


def save_farm(state, path=DEFAULT_FILENAME):
    with open(path, 'w', encoding='utf-8') as file:
        json.dump(state_to_dict(state), file, ensure_ascii=False, indent=2)


def load_farm(path=DEFAULT_FILENAME):
    with open(path, encoding='utf-8') as file:
        try:
            data = json.load(file)
        except json.JSONDecodeError as error:
            raise ValueError(f'Некорректный JSON в файле {path}: {error}') from error

    return state_from_dict(data)
