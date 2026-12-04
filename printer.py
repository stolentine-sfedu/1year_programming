# константы для цветного форматирования вывода
CONSOLE_RED='\033[31m'
CONSOLE_GREEN='\033[32m'
CONSOLE_DEFAULT='\033[0m'

def success(string):
    print(f'{CONSOLE_GREEN}{string}{CONSOLE_DEFAULT}')

def error(string):
    print(f'{CONSOLE_RED}{string}{CONSOLE_DEFAULT}')