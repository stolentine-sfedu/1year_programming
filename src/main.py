import secrets
import random

import farm_data
import printer

# config
RANDOM_ACTS_COUNT = 2
RANDOM_ACTS_CHANCE = 3

def report():
    print(f'Текущее состояние: \n'
          f'- денег: \t\t{state['money']}\n'
          f'- кол-во животных: \t{state['animals_count']}\n'
          f'- растения {'' if state['is_planted'] else 'не '}посажены\n'
          f'- стадия роста: \t{state['crop_stage']}\n')



def make_seed():
    seed = input('введите seed или оставьте пустым для создания нового: ').strip()

    if not seed:
        seed = secrets.randbits(16)
        print(f"Текущий seed: {seed}")

    return seed

def show_seed():
    print(f'seed: {current_seed}')

def exit_game():
    print(f'\n\nДосвидания! ;)\n\n')
    raise SystemExit

current_seed = make_seed()

# state
state = {
    'money': 100,
    'crop_stage': 0,
    'animals_count': 0,
    'is_planted': False,

    'random': {
        'seed': current_seed,
        'gen': random.Random(current_seed)
    }
}

def get_random_act_index():
    return state['random']['gen'].randint(0, int(RANDOM_ACTS_COUNT * RANDOM_ACTS_CHANCE))

def show_help(commands):
    print(f'Руководство: \n')
    longest_key = len(max(commands, key=len))

    for command in commands:
        offset = ' ' * (longest_key - len(command))
        print(f'{command}{offset} - {commands[command]['description']}')

    # print(f'Руководство: \n'
    #       f'plant\t  - сажает растения, уменьшает баланс\n'
    #       f'water\t  - поливает растения\n'
    #       f'by_animal - покупает животных, уменьшает баланс\n'
    #       f'feed\t  - кормит животных, увеличивает баланс\n'
    #       f'harvest\t  - собирает урожай, увеличивает баланс\n'
    #       f'report\t  - вывод состояния игровых параметров\n'
    #       f'help\t  - вывод этого руководства\n'
    #       f'exit\t  - завершение')

commands = {}

def commands_add(name, handler, description, is_game = True):
    commands[name] = {
        'handler': handler,
        'description': description,
        'is_game': is_game,
    }

commands_add('plant', lambda: farm_data.plant(state), 'покупка растений, уменьшает баланс')
commands_add('water', lambda: farm_data.water(state), 'полив растений')
commands_add('by_animal', lambda: farm_data.by_animal(state), 'покупка животного, уменьшает баланс')
commands_add('feed', lambda: farm_data.feed(state), 'кормление животных, увеличивает баланс')
commands_add('harvest', lambda: farm_data.harvest(state), 'сбор урожая, увеличивает баланс')
commands_add('report', report, 'вывод информации о состоянии', is_game = False)
commands_add('show_help', lambda: show_help(commands), 'вывод этого сообщения', is_game = False)
commands_add('seed', show_seed, 'вывод текущего seed', is_game = False)
commands_add('exit', exit_game, 'завершение', is_game = False)


while True:
    raw_command = input(f'Выберите команду ({', '.join(commands)}): ').strip()

    command = commands.get(raw_command)
    if not isinstance(command, dict) or not callable(command.get('handler')):
        printer.error('Неизвестная команда')
        continue

    command['handler']()

    if command['is_game']:
        match get_random_act_index():
            case 0:
                farm_data.rain(state)
            case 1:
                farm_data.pests(state)

    print("\n")