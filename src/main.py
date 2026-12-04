import secrets
import random
import farm_data

# config
RANDOM_ACTS_COUNT = 2
RANDOM_ACTS_CHANCE = 3

# state
money = 100
crop_stage = 0
animals_count = 0
is_planted = False

def report():
    print(f'Текущее состояние: \n'
          f'- денег: \t\t{money}\n'
          f'- кол-во животных: \t{animals_count}\n'
          f'- растения {'' if is_planted else 'не '}посажены\n'
          f'- стадия роста: \t{crop_stage}\n')

def show_help():
    print(f'Руководство: \n'
          f'plant\t  - сажает растения, уменьшает баланс\n'
          f'water\t  - поливает растения\n'
          f'by_animal - покупает животных, уменьшает баланс\n'
          f'feed\t  - кормит животных, увеличивает баланс\n'
          f'harvest\t  - собирает урожай, увеличивает баланс\n'
          f'report\t  - вывод состояния игровых параметров\n'
          f'help\t  - вывод этого руководства\n'
          f'exit\t  - завершение')

def make_seed():
    seed = input('введите seed или оставьте пустым для создания нового: ').strip()

    if not seed:
        seed = secrets.randbits(16)
        print(f"Текущий seed: {seed}")

    return seed

def show_seed():
    print(f'seed: {current_seed}')

current_seed = make_seed()
random.seed(current_seed)

def get_random_act_index():
    return random.randint(0, int(RANDOM_ACTS_COUNT * RANDOM_ACTS_CHANCE))


while True:
    command = input('Выберите команду (plant, water, by_animal, feed, harvest, report, help, seed, exit): ').strip()
    can_run_random_act = True

    match command:
        case "plant":
            money, is_planted, crop_stage = farm_data.plant(money, is_planted, crop_stage)
        case "water":
            crop_stage = farm_data.water(is_planted, crop_stage)
        case "by_animal":
            money, animals_count = farm_data.by_animal(money, animals_count)
        case "feed":
            money, animals_count = farm_data.feed(money, animals_count)
        case "harvest":
            is_good_harvest = random.randint(0, 2) == 0
            money, is_planted, crop_stage = farm_data.harvest(money, is_planted, crop_stage, is_good_harvest)
        case "report":
            can_run_random_act = False
            report()
        case "help":
            can_run_random_act = False
            show_help()
        case "seed":
            can_run_random_act = False
            show_seed()
        case "exit":
            print(f'\n\nДосвидания! ;)\n\n')
            break
        case _:
            can_run_random_act = False
            print(f'Неизветсная команда')

    if can_run_random_act:
        match get_random_act_index():
            case 0:
                crop_stage = farm_data.rain(is_planted, crop_stage)
            case 1:
                is_planted, crop_stage = farm_data.pests(is_planted, crop_stage)

    print("\n")