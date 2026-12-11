import os
import secrets

import farm_data
import printer
import storage

AUTO_SAVE_ENABLED = False


def ask_crop(prompt):
    return input(f'{prompt} ({", ".join(farm_data.CROPS)}): ').strip().lower()


def report():
    print('Текущее состояние:')
    for line in farm_data.report_lines(state):
        print(line)


def make_seed():
    seed = input('введите seed или оставьте пустым для создания нового: ').strip()

    if not seed:
        seed = secrets.randbits(16)
        print(f"Текущий seed: {seed}")

    return seed


def show_seed():
    print(f'seed: {state['random']['seed']}')


def save_state():
    try:
        storage.save_farm(state)
        printer.success(f'Состояние сохранено в {storage.DEFAULT_FILENAME}')
    except OSError as error:
        printer.error(f'Не удалось сохранить состояние: {error}')


def load_state():
    global state

    try:
        state = storage.load_farm()
        printer.success(f'Состояние загружено из {storage.DEFAULT_FILENAME}')
    except (OSError, ValueError) as error:
        printer.error(f'Не удалось загрузить состояние: {error}')

def create_default_state():
    return farm_data.create_state(make_seed())

def init_state() -> dict:
    mods = ['new']

    if not os.path.exists(storage.DEFAULT_FILENAME):
        return create_default_state()

    mods.append('load')

    while True:
        selected_mod = input(f'Выберите игру ({', '.join(mods)}):').strip()

        if not selected_mod in mods:
            printer.error('введена невалидная команда')
            continue

        if selected_mod == 'load':
            try:
                loaded = storage.load_farm()
                print(f'Состояние загружено из {storage.DEFAULT_FILENAME}')
                return loaded
            except (OSError, ValueError) as error:
                printer.error(f'Не удалось загрузить состояние: {error}')

        return create_default_state()


def exit_game():
    needSave = input('Сохранить? y/N:')
    if needSave == 'y':
        save_state()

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

# state инициализируется в run(), чтобы импорт main не запускал игру
state = None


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
commands_add('report', report, 'вывод информации о состоянии (через генератор)', is_game = False)
commands_add('save', save_state, 'сохранение состояния в JSON-файл', is_game = False)
commands_add('load', load_state, 'загрузка состояния из JSON-файла', is_game = False)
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


def autosave():
    if not AUTO_SAVE_ENABLED:
        return

    try:
        storage.save_farm(state)
    except OSError as error:
        printer.error(f'Не удалось сохранить состояние: {error}')


def run():
    global state
    state = init_state()

    while True:
        raw_command = input(f'Выберите команду ({", ".join(commands)}): ').strip()

        command = commands.get(raw_command)
        if not isinstance(command, dict) or not callable(command.get('handler')):
            printer.error('Неизвестная команда')
            continue

        command['handler']()

        if command['is_game']:
            run_random_commands()
            autosave()

        print("\n")


if __name__ == '__main__':
    run()
