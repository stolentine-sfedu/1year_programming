import secrets
import random

import farm_data
import printer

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
commands = {}

def show_help(commands, random_commands):
    print(f'Руководство: \n')
    longest_key = len(max(commands, key=len))

    for command in commands:
        offset = ' ' * (longest_key - len(command))
        print(f'{command}{offset} - {commands[command]["description"]}')

    print(f'\nСлучайные события (проверяются независимо после каждой игровой команды):')

    for event in random_commands:
        print(f'- {event["description"]} (шанс {event["chance"]:.0%})')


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
commands_add('help', lambda: show_help(commands, random_commands), 'вывод этого сообщения', is_game = False)
commands_add('seed', show_seed, 'вывод текущего seed', is_game = False)
commands_add('exit', exit_game, 'завершение', is_game = False)


random_commands = []

def random_commands_add(handler, description, chance):
    random_commands.append({
        'handler': handler,
        'description': description,
        'chance': chance,
    })

random_commands_add(lambda: farm_data.rain(state), 'дождь - поливает все посаженные растения', 0.15)
random_commands_add(lambda: farm_data.pests(state), 'вредители - уничтожают урожай', 0.10)


def run_random_commands():
    for event in random_commands:
        if state['random']['gen'].random() < event['chance']:
            event['handler']()


while True:
    raw_command = input(f'Выберите команду ({', '.join(commands)}): ').strip()

    command = commands.get(raw_command)
    if not isinstance(command, dict) or not callable(command.get('handler')):
        printer.error('Неизвестная команда')
        continue

    command['handler']()

    if command['is_game']:
        run_random_commands()

    print("\n")