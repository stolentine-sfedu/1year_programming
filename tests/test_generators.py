import pytest

import farm_data


def make_report_state():
    return {
        'money': 250,
        'animals_count': 2,
        'stages': {'wheat': 3, 'carrot': 1, 'potato': 0, 'corn': 2},
        'ready': {'wheat'},
    }


@pytest.mark.parametrize(
    'stages, expected',
    [
        ({'wheat': 3, 'carrot': 1, 'potato': 4}, ['wheat', 'potato']),
        ({'wheat': 0, 'carrot': 0}, []),
        ({}, []),
        ({'corn': farm_data.MAX_STAGE}, ['corn']),
    ],
)
def test_ripe_crops_generator(stages, expected):
    state = {'stages': stages}

    assert list(farm_data.ripe_crops(state)) == expected


@pytest.mark.parametrize(
    'animals_count, expected',
    [
        (0, ['животных нет']),
        (1, ['животное #1']),
        (3, ['животное #1', 'животное #2', 'животное #3']),
        (5, [f'животное #{number}' for number in range(1, 6)]),
    ],
)
def test_animals_for_feeding_generator(animals_count, expected):
    state = {'animals_count': animals_count}

    assert list(farm_data.animals_for_feeding(state)) == expected


@pytest.mark.parametrize(
    'field',
    ['денег', 'кол-во животных', 'посажено', 'готово к сбору'],
)
def test_report_contains_state_fields(field):
    report = '\n'.join(farm_data.report_lines(make_report_state()))

    assert field in report


@pytest.mark.parametrize('crop', farm_data.CROPS)
def test_report_contains_every_crop(crop):
    report = '\n'.join(farm_data.report_lines(make_report_state()))

    assert crop in report


def test_report_marks_crop_statuses():
    lines = list(farm_data.report_lines(make_report_state()))

    assert '- wheat: готова к сбору' in lines
    assert '- carrot: стадия 1/3' in lines
