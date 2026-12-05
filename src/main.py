import secrets

import farm_data
import printer


def ask_crop(prompt):
    return input(f'{prompt} ({", ".join(farm_data.CROPS)}): ').strip().lower()


def report():
    planted = farm_data.planted_crops(state['stages'])
    statuses = [
        f'{crop}: готова к сбору' if stage >= farm_data.MAX_STAGE else f'{crop}: стадия {stage}/{farm_data.MAX_STAGE}'
        for crop, stage in state['stages'].items()
    ]

    print('Текущее состояние:')
    print(f'- денег: \t\t{state["money"]}')
    print(f'- кол-во животных: \t{state["animals_count"]}')
    print(f'- посажено: \t\t{", ".join(planted) if planted else "нет"}')
    print(f'- готово к сбору: \t{", ".join(state["ready"]) if state["ready"] else "нет"}')
    for status in statuses:
        print(f'- {status}')


def make_seed():
    seed = input('введите seed или оставьте пустым для создания нового: ').strip()

    if not seed:
        seed = secrets.randbits(16)
        print(f"Текущий seed: {seed}")

    return seed


def show_seed():
    print(f'seed: {state['random']['seed']}')


def exit_game():
    print(f'\n\nДосвидания! ;)\n\n')
    raise SystemExit


def cmd_plant():
    name = ask_crop('Какую культуру посадить?')
    farm_data.plant(state, name)


def cmd_water():
    name = ask_crop('Какую культуру полить?')
    farm_data.water(state, name)


def cmd_harvest():
    if not state['ready']:
        printer.error('Нет готового урожая')
        return

    name = input(f'Какую культуру собрать? ({", ".join(state['ready'])}): ').strip().lower()
    farm_data.harvest_with_random_crop(state, name)

# state
state = farm_data.create_state(make_seed())


def show_help(commands, random_commands):
    print(f'Руководство: \n')
    longest_key = len(max(commands, key=len))

    for command in commands:
        offset = ' ' * (longest_key - len(command))
        print(f'{command}{offset} - {commands[command]["description"]}')

    print(f'\nСлучайные события (проверяются независимо после каждой игровой команды):')

    for event in random_commands:
        print(f'- {event["description"]} (шанс {event["chance"]:.0%})')


commands = {}

def commands_add(name, handler, description, is_game = True):
    commands[name] = {
        'handler': handler,
        'description': description,
        'is_game': is_game,
    }

commands_add('plant', cmd_plant, 'посадка культуры, уменьшает баланс')
commands_add('water', cmd_water, 'полив культуры')
commands_add('by_animal', lambda: farm_data.by_animal(state), 'покупка животного, уменьшает баланс')
commands_add('feed', lambda: farm_data.feed(state), 'кормление животных, увеличивает баланс')
commands_add('harvest', cmd_harvest, 'сбор готовой культуры, увеличивает баланс')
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
    raw_command = input(f'Выберите команду ({", ".join(commands)}): ').strip()

    command = commands.get(raw_command)
    if not isinstance(command, dict) or not callable(command.get('handler')):
        printer.error('Неизвестная команда')
        continue

    command['handler']()

    if command['is_game']:
        run_random_commands()

    print("\n")
