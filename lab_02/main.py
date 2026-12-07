""" Лабораторная работа №2 """

import os

base_dir = os.path.dirname(os.path.abspath(__file__))
input_file = os.path.join(base_dir, 'participants.txt')
report_file = os.path.join(base_dir, 'tournament_report.txt')


# минимальный и макисмальный балл за одну задачу
min_score = 0
max_score = 100

# минимальные баллы для отбора: итоговый балл и балл за каждую задачу
pass_final = 180
pass_task = 50


# -------------------------------------------
#  1. ПРОВЕРКА ВХОДНЫХ ДАННЫХ
# -------------------------------------------

def whole_number(text):
    """ строка - целое число (минус и ноль допускаются) """
    
    if text.startswith('-'):
        text = text[1:]
    return text.isdigit()


def integer(number):
    """ является ли число целым и положительным """
    return whole_number(number) and int(number) > 0


def diaposon(score): 
    """ входит ли балл пользователя в нужный диапозон """
    return min_score <= int(score) <= max_score


def check_line(line, line_number, user_ids): 
    """ проверяет всю строчку целиком     

    line - строка как она есть 
    line_number - номер строки 
    user_ids - все номера, которые уже встречались

    """
    items = line.split(';')
    parts = []
    for i in items: 
        parts.append(i.strip())

    # ПРОВЕРКА 1: количество ячеек
    if len(parts) != 6: 
        return None, f'Строка {line_number}: неверное количество полей.'

    number_of_member, name, group = parts[0], parts[1], parts[2]

    # ПРОВЕРКА 2: номер участника является положительным целым числом
    if integer(number_of_member) == False: 
            return None, f'Строка {line_number}: номер участника не целое число.'

    # ПРОВЕРКА 3: номера участников не повторяются
    if int(number_of_member) in user_ids: 
        return None, f'Строка {line_number}: повторяющийся номер участника {number_of_member}.'

    # ПРОВЕРКА 4: имя участника не является пустой строкой
    if not name: 
        return None, f'Строка {line_number}: имя участника не должно быть пустым.'

    # ПРОВЕРКА 5: название группы не является пустой строкой
    if not group: 
        return None, f'Строка {line_number}: название группы не должно быть пустым.'

    # ПРОВЕРКА 6-7: каждый балл является целым числом и каждый балл находится в диапазоне от до включительно
    scores = []
    for j in parts[3:]: 
        if whole_number(j) == False:
            return None, f'Строка {line_number}: балл должен быть целым положительным числом.'
        if diaposon(j) == False:
            return None, f'Строка {line_number}: балл должен находиться в диапазоне от {min_score} до {max_score}.'
        scores.append(int(j))

    record = {'id': int(number_of_member), 'name': name, 'group': group, 'scores': scores}
    return record, None


def read_file(path): 
    """ читаем файл, возвращает список records и errors """

    records, errors, user_ids = [], [], set()
    try:
        with open(path) as f: 
            for line_number, line in enumerate(f, start = 1):
                if line.strip() == '':
                    continue
                record, error = check_line(line, line_number, user_ids)
                if error: 
                    errors.append(error)
                else:
                    records.append(record)
                    user_ids.add(record['id'])
    except FileNotFoundError:
        print(f'Файл {path} не найден.')
    return records, errors

# -------------------------------------------
# 2. ВЫЧИСЛЯЕМЫЕ ПОКАЗАТЕЛИ
# -------------------------------------------

def final_score(t): 
    """ итоговый балл """
    return sum(t['scores'])


def average_score(t): 
    """ средний балл """
    return final_score(t) / 3 


def category_score(final): 
    """ категория результата """
    if final >= 240: 
        return "Отличный результат"
    if 180 <= final < 240: 
        return "Хороший результат"
    if 120 <= final < 180: 
        return "Удовлетворительный результат"
    return "Требуется подготовка"


def selected(p): 
    if final_score(p) < pass_final:
        return False
    for s in p['scores']: 
        if s < pass_task: 
            return False
    return True


# -------------------------------------------
# 3. РЕЙТИНГ, ФИЛЬТР, ПОИСК
# -------------------------------------------

def rang_by_keys(t):
    """ сравнивает ключи """
    return (-final_score(t), t['name']) 


def new_raking(records): 
    """ возвращаем новый список """
    return sorted(records, key=rang_by_keys)


def filter_group(records, group): 
    """ все участники нужной группы """

    group = group.strip().lower()
    return [i for i in records if i['group'].lower() == group]


def search_name(records, part_name): 
    """ ищет имя польхователя """

    part_name = part_name.strip().lower()
    return [i for i in records if part_name in i['name'].lower()]


def unique_groups(records): 
    """" вызвращает множество существующих групп, без повторов """

    group = set()

    for i in records: 
        group.add(i['group'])
     
    return sorted(group)


# -------------------------------------------
# 4. СТАТИСТИКА 
# -------------------------------------------

def statistics_of_groups(records): 
    """ создаем словарь со всеми участниками по группам """

    st_group = {}
    for i in records: 
        if i['group'] not in st_group:
            st_group[i['group']] = []
        st_group[i['group']].append(i)

    """ считаем данные для каждой группы """
    result = {}
    for group in st_group: 
        members = st_group[group]
        total = [final_score(a) for a in members]
        best = max(total)
        leaders = [i['name'] for i in members if final_score(i) == best]
        result[group] = {
            'count_of_members': len(members),
            'average_point': sum(total) / len(total),
            'max_point': best, 
            'leaders': leaders
        }
    return result

def statistics_of_tasks(records):
    """ статистика по заданиям (средний, минимальный и максимальный балл) """

    result = []
    
    for i in range(3): 
        task = [p['scores'][i] for p in records]
        if len(task) == 0: 
            result.append(None)
        else: 
            result.append({
                'average': sum(task) / len(task),
                'min': min(task),
                'max': max(task)
                })
    return result


# -------------------------------------------
# 5. ФОРМАТИРОВАНИЕ ТЕКСТА
# -------------------------------------------

def format_participants(i): 
    """ возвращает данные об участнике в нужном формате """
    s = i['scores']
    total = final_score(i)
    return (f'{i['id']} {i['name']} {i['group']} {s[0]} {s[1]} {s[2]}' 
            f'| итог {total} | средний {average_score(i):.2f} | {category_score(total)}')


def line_particapants(item): 
    return [format_participants(i) for i in item]


def line_ranking(records): 
    """ возращаем список формата: 1. {информация о участнике}"""

    lines = []
    place = 1

    for i in new_raking(records):
        lines.append(f'{place}. {format_participants(i)}')
        place += 1
    
    return lines


def lines_pass_participants(records): 
    """ строки прошедших отбор """

    lines = [format_participants(i) for i in new_raking(records) if selected(i)]

    if len(lines) == 0:
        return ['Нет участинков прошедших отбор.']
    
    return lines


def lines_with_statistics_group(records): 
    """ строки со статистикой групп """

    lines = []
    stats = statistics_of_groups(records)

    for group in sorted(stats): 
        st = stats[group]
        leadres = ' ,'.join(st["leaders"])
        lines.append(f'{group}: участников {st['count_of_members']}, '
                     f'средний итоговый балл {st['average_point']}, '
                     f'максимум {st['max_point']} ({leadres})')
        
    return lines


def lines_with_statistics_tasks(records):
    """ строки со статиской по заданиям """
    lines = []
    number = 1 
    for stat in statistics_of_tasks(records):
        if stat is None: 
            lines.append(f'Задача {str(number)}: нет данных. ')
        else: 
            lines.append(f'Задача {str(number)}: средний {stat['average']}, '
                         f'минимум {stat['min']}, максимум {stat['max']} ')
        number += 1
    return lines


# -------------------------------------------
# 6. СОЗДАНИЕ ОТЧЕТА
# -------------------------------------------

def create_report(records, errors): 
    """ собираем весь текст отчета в одну строку """
    lines = []
    lines.append(f'1. Количество корректных записей: {str(len(records))}')
    lines.append(f'2. Количество некорректных записей: {str(len(errors))}')
    lines.append(f'3. Перечень уникальных групп: {', '.join(unique_groups(records))}')
    lines.append(f'4. Общий рейтинг:')
    lines += line_ranking(records)
    lines.append(f'5. Перечень участников, прошедших отбор:')
    lines += lines_pass_participants(records)
    lines.append(f'6. Cтатистика по группам:')
    lines += lines_with_statistics_group(records)
    lines.append(f'7. Статистика по задачам:')
    lines += lines_with_statistics_tasks(records)
    lines.append(f'8. Cписок ошибок входных данных:')
    if len(errors) == 0: 
        lines.append('Ошибок нет')
    else: 
        lines += errors
    return lines 


def save_report(records, errors):
    """ сохраняет отчет в файл """
    try:
        with open(report_file, 'w') as f: 
            f.write('\n'.join(create_report(records, errors)))
        print(f'Отчет сохранен в файл {report_file}')
    except OSError: 
        print("Не удалось сохранить отчет")


# -------------------------------------------
# 7. МЕНЮ
# -------------------------------------------

def print_lines(lines): 
    """ возвращает список строк """
    print()
    for line in lines: 
        print(line)
    print()


def menu(): 
    print("1. Показать всех участников ")
    print("2. Показать общий рейтинг ")
    print("3. Найти участника по группе ")
    print("4. Найти участника по части имени ")
    print("5. Показать участников, прошедших отбор ")
    print("6. Показать статистику ")
    print("7. Сохранить отчёт ")
    print("0. Завершить программу ")


def fil():
    records, errors = read_file(input_file)
    print(f'Количество корректных записей: {str(len(records))}, Ошибок: {str(len(errors))}')

    while True: 
        menu()
        select = input("Выберите пункт ").strip()

        if select == '1': 
            print_lines(line_particapants(records))
        
        elif select == '2': 
            print_lines(line_ranking(records))
        
        elif select == '3': 
            group = input('Введите группу: ')
            filt = filter_group(records, group)
            if len(filt) == 0: 
                print(f'Участников группы {group.strip()} - нет ')
            else: 
                print_lines(line_particapants(filt))
        
        elif select == '4':
            part_name = input('Введите имя: ')
            filt = search_name(records, part_name)
            if len(filt) == 0: 
                print(f'Учасников с именем {part_name.strip()} - нет ')
            else:
                print_lines(line_particapants(filt))
        
        elif select == '5':
            print_lines(lines_pass_participants(records))

        elif select == '6': 
            unique_groups_1 = ','.join(unique_groups(records))
            lines = ([
                f'Уникальные группы: {unique_groups_1}',
                '',
                'Статистика по группам:'] + lines_with_statistics_group(records) + [
                '',
                'Статистика по задачам:'] + lines_with_statistics_tasks(records))
            print_lines(lines)

        elif select == '7': 
            save_report(records, errors)

        elif select == '0': 
            print('Завершение работы')
            break
        else: 
            print('Неизвестный пункт меню, попробуйте еще раз')


# -------------------------------------------
# 8. Автоматические проверки
# -------------------------------------------

def tests():
    """ проверяем категорию """
    assert category_score(300) == 'Отличный результат'
    assert category_score(240) == 'Отличный результат'
    assert category_score(239) == 'Хороший результат'
    assert category_score(180) == 'Хороший результат'
    assert category_score(179) == 'Удовлетворительный результат'
    assert category_score(120) == 'Удовлетворительный результат'
    assert category_score(119) == 'Требуется подготовка'

    record, error = check_line(' 1 ; Иванов Иван ;ПИ-101; 80;75;90', 1, set())
    assert error is None and record['name'] == 'Иванов Иван' and record['scores'] == [80, 75, 90]
    assert check_line('1;Ivan;B;1;2', 6, set())[1] == 'Строка 6: неверное количество полей.'
    assert 'диапазоне' in check_line('1;A;B;101;2;3', 8, set())[1]
    assert 'диапазоне' in check_line('1;A;B;-1;2;3', 8, set())[1]
    assert check_line('103;A;B;1;2;3', 12, {103})[1] == 'Строка 12: повторяющийся номер участника 103.'
    assert check_line("0;A;B;1;2;3", 1, set())[0] is None
    assert check_line("1;;B;1;2;3", 1, set())[0] is None
    assert check_line("1;A;;1;2;3", 1, set())[0] is None
    assert check_line("1;A;B;abc;2;3", 1, set())[0] is None
    assert check_line("1;A;B;0;0;0", 1, set())[0] is not None   

    data = [
        {'id': 1, 'name': 'Иванов', 'group': 'ПИ-101', 'scores': [60, 60, 60]}, 
        {'id': 2, 'name': 'Петрова', 'group': 'ПИ-101', 'scores': [60, 60, 60]}, 
        {'id': 3, 'name': 'Сидоров', 'group': 'ПИ-102', 'scores': [100, 90, 90]}, 
        {'id': 4, 'name': 'Кузнецова', 'group': 'ПИ-102', 'scores': [100, 80, 0]}
        ]
    ids_before = [i['id'] for i in data]
    ranked = new_raking(data)
    assert [i['id'] for i in ranked] == [3, 1, 4, 2]
    assert [i['id'] for i in data] == ids_before
    assert [i['id'] for i in search_name(data, 'Иванов')] == [1]
    assert [i['id'] for i in filter_group(data, 'ПИ-101')] == [1, 2]
    assert [i['id'] for i in data if selected(i)] == [1, 2, 3]
    assert unique_groups(data) == ['ПИ-101', 'ПИ-102']
    st = statistics_of_groups(data)['ПИ-101']
    assert st["max_point"] == 180 and st["leaders"] == ["Иванов", "Петрова"]
    print('Все проверки пройдены')



if __name__ == '__main__':
    import sys 
    if '--test' in sys.argv:
        tests()
    else: 
        fil()