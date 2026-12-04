import printer

def plant(state, cost = 10):
    if state['money'] >= cost:
        state['money'] -= cost
        state['crop_stage'] = 1
        state['is_planted'] = True

        printer.success("Растения посажены")
        printer.error(f'-{cost}у.е.')
    else:
        printer.error(f'Недостаточно средств. Необходимо {cost}у.е.')


def water(state):
    if not state['is_planted']:
        printer.error('Нет посаженных растений')
        return

    state['crop_stage'] += 1
    printer.success("Растения политы")


def by_animal(state, animal_price = 100):
    if state['money'] >= animal_price:
        state['money'] -= animal_price
        state['animals_count'] += 1
        printer.success("Куплено животное")
        printer.error(f'-{animal_price}у.е.')
    else:
        printer.error(f'Недостаточно средств. Необходимо {animal_price}у.е.')


def feed(state, feed_profit = 25):
    if state['animals_count'] > 0:
        profit = feed_profit * state['animals_count']
        state['money'] += profit
        printer.success('Животные покормлены')
        printer.success(f'+{profit}у.е.')
    else:
        printer.error('У вас нет животных. Доход не получен!')


def harvest(state, is_good_harvest = None, reward = 50):
    if is_good_harvest is None:
        is_good_harvest = state['random']['gen'].randint(0, 2) == 0

    if not state['is_planted']:
        printer.error('Нет растений')
        return

    if state['crop_stage'] >= 3:
        if is_good_harvest:
            reward *= 2

        state['money'] += reward
        suffix = ' Удачный урожай, доход удвоен.' if is_good_harvest else ''
        printer.success(f'Растения скошены.{suffix}')
        printer.success(f'+{reward}у.е.')
    else:
        printer.error('Растения не успели вырасти. Доход не получен!')

    state['crop_stage'] = 0
    state['is_planted'] = False


def rain(state):
    printer.success('Прошел дождь.')
    water(state)


def pests(state):
    state['is_planted'] = False
    state['crop_stage'] = 0
    printer.error('Вредители уничтожили урожай')
