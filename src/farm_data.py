import random

import printer

CROPS = ["wheat", "carrot", "potato", "corn"]
MAX_STAGE = 3
PLANT_COST = 10
ANIMAL_PRICE = 100
FEED_PROFIT = 25
HARVEST_REWARD = 50

def create_state(seed):
    return {
        'money': 100,
        'animals_count': 0,
        'stages': make_stages(),
        'ready': set(),

        'random': {
            'seed': seed,
            'gen': random.Random(seed)
        }
    }

def make_stages():
    return {crop: 0 for crop in CROPS}


def plant(state, name):
    if name not in state['stages']:
        printer.error(f'Неизвестная культура: {name}')
        return

    if state['stages'][name] > 0:
        printer.error(f'{name} уже растёт')
        return

    if state['money'] < PLANT_COST:
        printer.error(f'Недостаточно средств. Необходимо {PLANT_COST}у.е.')
        return

    state['money'] -= PLANT_COST
    printer.error(f'-{PLANT_COST}у.е.')

    state['stages'][name] = 1
    printer.success(f'{name} посажена')


def water(state, name):
    stages = state['stages']

    if name not in stages or stages[name] == 0:
        printer.error(f'{name} не посажена')
        return None

    if stages[name] >= MAX_STAGE:
        printer.error(f'{name} уже выросла')
        return stages[name]

    stages[name] += 1
    printer.success(f'{name} полита (стадия {stages[name]}/{MAX_STAGE})')
    update_ready(state)
    return stages[name]


def add_ready(ready, name):
    ready.add(name)


def ready_crops(stages: dict):
    return [crop for crop, stage in stages.items() if stage >= MAX_STAGE]


def ripe_crops(state):
    """Генератор с простым условием: созревшие культуры."""
    return (
        crop
        for crop, stage in state['stages'].items()
        if stage >= MAX_STAGE
    )


def animals_for_feeding(state):
    """Генератор с полным условием: животные, которых нужно покормить.

    Если животных на ферме нет, генератор возвращает одну строку-подсказку.
    """
    count = state['animals_count']
    return (
        f'животное #{number}' if count > 0 else 'животных нет'
        for number in range(1, max(count, 1) + 1)
    )


def update_ready(state):
    state['ready'].update(ripe_crops(state))


def planted_crops(stages):
    return [crop for crop, stage in stages.items() if stage > 0]


def report_lines(state):
    """Генератор по состоянию: строки отчёта обо всех полях фермы."""
    planted = list(planted_crops(state['stages']))
    ready = sorted(state['ready'])

    yield f'- денег: \t\t{state["money"]}'
    yield f'- кол-во животных: \t{state["animals_count"]}'
    yield f'- посажено: \t\t{", ".join(planted) if planted else "нет"}'
    yield f'- готово к сбору: \t{", ".join(ready) if ready else "нет"}'

    yield from (
        f'- {crop}: готова к сбору'
        if stage >= MAX_STAGE
        else f'- {crop}: стадия {stage}/{MAX_STAGE}'
        for crop, stage in state['stages'].items()
    )


def water_all(state):
    state['stages'] = {
        crop: min(stage + 1, MAX_STAGE) if stage > 0 else stage
        for crop, stage in state['stages'].items()
    }

    update_ready(state)


def rain(state):
    if not planted_crops(state['stages']):
        printer.error('Нет посаженных растений')
        return

    printer.success('Прошел дождь.')
    water_all(state)


def pests(state):
    was_planted = bool(planted_crops(state['stages']))

    state['stages'] = {crop: 0 for crop in state['stages']}
    state['ready'].clear()

    if was_planted:
        printer.error('Вредители уничтожили урожай')


def _harvest(state, name, reward = HARVEST_REWARD):
    stages = state['stages']
    ready = state['ready']

    if name not in stages or stages[name] < MAX_STAGE or name not in ready:
        printer.error(f'{name} не готова к сбору')
        return 0

    state['money'] += reward
    stages[name] = 0
    ready.discard(name)

    printer.success(f'{name} собрана.')
    printer.success(f'+{reward}у.е.')
    return reward


def harvest_with_random_crop(state, name, reward = HARVEST_REWARD):
    if state['random']['gen'].randint(0, 2) == 0:
        reward *= 2
        printer.success('Удачный урожай, доход удвоен.')

    return _harvest(state, name, reward)


def by_animal(state, animal_price = ANIMAL_PRICE):
    if state['money'] >= animal_price:
        state['money'] -= animal_price
        state['animals_count'] += 1
        printer.success("Куплено животное")
        printer.error(f'-{animal_price}у.е.')
    else:
        printer.error(f'Недостаточно средств. Необходимо {animal_price}у.е.')


def feed(state, feed_profit = FEED_PROFIT):
    animals = list(animals_for_feeding(state))

    if state['animals_count'] > 0:
        profit = feed_profit * len(animals)
        state['money'] += profit
        printer.success(f'Животные покормлены: {", ".join(animals)}')
        printer.success(f'+{profit}у.е.')
    else:
        printer.error('У вас нет животных. Доход не получен!')
