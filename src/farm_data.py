import printer

def plant(money, is_planted, crop_stage, cost = 10):
    if money >= cost:
        money -= cost
        crop_stage = 1
        is_planted = True

        printer.success("Растения посажены")
        printer.error(f'-{cost}у.е.')
    else:
        printer.error(f'Недостаточно средств. Необходимо {cost}у.е.')

    return money, is_planted, crop_stage

def water(is_planted, crop_stage):
    if not is_planted:
        printer.error('Нет посаженных растений')
        return crop_stage

    crop_stage += 1
    printer.success("Растения политы")

    return crop_stage

def by_animal(money, animals_count, animal_price = 100):
    if money >= animal_price:
        money -= animal_price
        animals_count += 1
        printer.success("Куплено животное")
        printer.error(f'-{animal_price}у.е.')
    else:
        printer.error(f'Недостаточно средств. Необходимо {animal_price}у.е.')

    return money, animals_count

def feed(money, animals_count, feed_profit = 25):
    if animals_count > 0:
        money += feed_profit * animals_count
        printer.success('Животные покормлены')
        printer.success(f'+{feed_profit * animals_count}у.е.')
    else:
        printer.error(f'У вас нет животных. Доход не получен!')

    return money, animals_count

def harvest(money, is_planted, crop_stage, is_good_harvest = False, reward = 50):
    if not is_planted:
        printer.error(f'Нет растений')
        return money, is_planted, crop_stage

    if crop_stage >= 3:
        if is_good_harvest:
            reward *= 2

        money += reward
        printer.success(f'Растения скошены.{' Удачный урожай, доход удвоен.' if is_good_harvest else ''}')
        printer.success(f'+{reward}у.е.')
    else:
        printer.error(f'Растения не успели вырасти. Доход не получен!')

    crop_stage = 0
    is_planted = False

    return money, is_planted, crop_stage

def rain(is_planted, crop_stage):
    printer.success('Прошел дождь.')
    return water(is_planted, crop_stage)

def pests(is_planted, crop_stage):
    is_planted = False
    crop_stage = 0
    printer.error('Вредители уничтожили урожай')
    return is_planted, crop_stage