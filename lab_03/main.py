""" Лабораторная работа №3 """

import copy

from data_structures import LinkedList, Queue, Stack

import os

base_dir = os.path.dirname(os.path.abspath(__file__))
input_file = os.path.join(base_dir, "issues.txt")
report_file = os.path.join(base_dir, "issues_report.txt")


# -------------------------------------------
#  Рекурсия
# -------------------------------------------

def collect_values(node):
    """ рекурсивно собирает значения всех узлов в список """

    if node is None:
        return []
    return [node.value] + collect_values(node.next)

def find_in_history(node, isbn):
    """ рекурсивно ищет в цепочке узлов запись с нужным ISBN """
    
    if node is None:
        return None
    if node.value["isbn"] == isbn:
        return node.value
    return find_in_history(node.next, isbn)

# -------------------------------------------
#  загрузка
# -------------------------------------------

def parse_line(line, line_number, seen_numbers, seen_isbns):
    """ проверка строки, (запись, None) или (None, текст ошибки) """

    parts = [part.strip() for part in line.split(";")]
    if len(parts) != 5:
        return None, f"Строка {line_number}: неверное количество полей."
    number_text, reader, isbn, section, title = parts
    try:
        number = int(number_text)
    except ValueError:
        return None, f"Строка {line_number}: неверный формат номера выдачи '{number_text}'."
    
    if number <= 0:
        return None, f"Строка {line_number}: номер выдачи должен быть положительным."
    
    if number in seen_numbers:
        return None, f"Строка {line_number}: повторяющийся номер выдачи {number}."
    required = (("читатель", reader), ("isbn", isbn),
                ("раздел", section), ("название", title))
    
    for field_name, field_value in required:
        if field_value == "":
            return None, f"Строка {line_number}: пустое обязательное поле: '{field_name}'."
        
    if isbn in seen_isbns:
        return None, f"Строка {line_number}: повторяющийся ISBN {isbn}."
    
    record = {"number": number, "reader": reader, "isbn": isbn,
              "section": section, "title": title}
    return record, None


def get_number(record):
    """ ключ сортировки: номер выдачи из записи """

    return record["number"]


def load_issues(filename):
    """ читает файл """

    queue = Queue()       
    by_isbn = {}            
    errors = []              
    seen_numbers = set()    
    seen_isbns = set()      
    valid_count = 0 

    try:
        with open(filename, encoding="utf-8") as file: 
            lines = file.readlines()       
    except FileNotFoundError:                    
        errors.append(f"Файл '{filename}' не найден.")
        return queue, by_isbn, errors, 0
    
    for line_number, line in enumerate(lines, start=1): 
        if line.strip() == "":                      
            continue

        record, error = parse_line(line, line_number, seen_numbers, seen_isbns)

        if error is not None:                    
            errors.append(error)                       
            continue                                

        queue.insert_sorted(record, get_number)          
        by_isbn[record["isbn"]] = record               
        seen_numbers.add(record["number"])         
        seen_isbns.add(record["isbn"])              
        valid_count += 1
    return queue, by_isbn, errors, valid_count

# -------------------------------------------
#  операции
# -------------------------------------------

def issue_book(queue, history, returns_stack):
    """ выдача книг """

    try:
        record = queue.dequeue()
    except IndexError: 
        return None
    
    history.append(copy.deepcopy(record))    
    returns_stack.push(record["isbn"])      
    return record


def return_book(returns_stack, isbn):
    """ возврат книги, удаляет isbn из стека """

    return returns_stack.remove_value(isbn)


def cancel_issue(returns_stack):
    """ отмена выдачи, снимает вершину стека """

    try:
        return returns_stack.pop()
    except IndexError:
        return None


def reverse_history(history):
    """ разворачивает историю """

    history.reverse()
    return collect_values(history.head)


def find_book(by_isbn, isbn):
    """ поиск по ISBN, O(1) """

    return by_isbn.get(isbn)


def get_unique_sections(by_isbn):
    """ уникальные разделы в алфавитном порядке """

    sections = {record["section"] for record in by_isbn.values()}
    return sorted(sections)


def calculate_statistics(history_records, returns_stack):
    """ статистика по разделам """
    stats = {}  
    for record in history_records:                       
        section = record["section"]
        
        if section not in stats: 
            stats[section] = {"issued": 0, "not_returned": 0, "last_number": 0}
        stats[section]["issued"] += 1       

        if returns_stack.find(record["isbn"]):       
            stats[section]["not_returned"] += 1
        if record["number"] > stats[section]["last_number"]:  
            stats[section]["last_number"] = record["number"]
    return stats

# -------------------------------------------
#  вывод и отчёт
# -------------------------------------------

def format_record(record):
    """ запись одной строкой для печати """

    return (f"№{record['number']} | {record['reader']} | {record['isbn']} | "
            f"{record['section']} | {record['title']}")


def format_statistics(stats):
    """ статистика в виде списка строк (разделы по алфавиту) """

    lines = []
    for section in sorted(stats):
        item = stats[section]
        lines.append(f"{section}: выдач {item['issued']}, не возвращено {item['not_returned']}, "
                     f"самая поздняя (максимальный номер) выдача №{item['last_number']}")
    return lines


def show_queue(queue):
    """ печатает очередь выдач """

    records = collect_values(queue.head)       

    if not records:
        print("Очередь выдач пуста.")
        return
    
    for record in records:
        print(format_record(record))


def show_history(history):
    """ печатает историю выдач """

    records = collect_values(history.head)

    if not records:
        print("История выдач пока пуста.")
        return
    
    for record in records:
        print(format_record(record))


def show_statistics(history, returns_stack):
    """ печатает статистику по разделам """

    stats = calculate_statistics(collect_values(history.head), returns_stack)

    if not stats:
        print("Статистику посчитать нельзя: ещё нет ни одной выдачи.")
        return
    
    for line in format_statistics(stats):
        print(line)


def save_report(filename, valid_count, errors, by_isbn, history, returns_stack):
    """ записывает отчёт в файл """

    records = collect_values(history.head)
    stats = calculate_statistics(records, returns_stack)
    lines = [f"Корректных записей: {valid_count}",
             f"Некорректных записей: {len(errors)}",
             "",
             "Уникальные разделы: " + ", ".join(get_unique_sections(by_isbn)),
             "",
             "Статистика по разделам:"]
    
    if stats:
        lines += format_statistics(stats)
    else:
        lines.append("нет выдач — статистику посчитать нельзя")
    lines += ["", "Выданные книги:"]

    if records:
        lines += [format_record(record) for record in records]
    else:
        lines.append("пока нет")

    lines += ["", "Ошибки входных данных:"]

    if errors:
        lines += errors
    else:
        lines.append("нет")
    try:
        with open(filename, "w", encoding="utf-8") as file:   # 'w' — перезаписать файл
            file.write("\n".join(lines) + "\n")
    except OSError:                                           # нет прав, диск и т.п.
        return False
    return True


def print_menu():
    """ печатает меню """
    print("\n1. Показать очередь выдач")
    print("2. Выдать книгу")
    print("3. Вернуть книгу по ISBN")
    print("4. Отменить последнюю выдачу")
    print("5. Показать историю выдач")
    print("6. Развернуть историю")
    print("7. Показать статистику")
    print("8. Найти книгу по ISBN")
    print("9. Сохранить отчёт")
    print("0. Завершить программу")

# -------------------------------------------
#  автоматические проверки
# -------------------------------------------

def run_tests():

    # 1. принцип очередит (fifo)

    queue = Queue()
    queue.enqueue("a")
    queue.enqueue("b")

    assert queue.dequeue() == "a" and queue.dequeue() == "b"

    # 2. извлечение из пустой очереди

    raised = False

    try:
        queue.dequeue()
    except IndexError:
        raised = True

    assert raised

    # 3. принцип стека (lifo)
    stack = Stack()
    stack.push(1)
    stack.push(2)
    stack.push(3)

    assert stack.pop() == 3

    # 4. снятие с пустого стека

    empty_stack = Stack()
    raised = False

    try:
        empty_stack.pop()
    except IndexError:
        raised = True

    assert raised

    # 5. удаление из середины стека 

    stack.push(3)    

    assert stack.remove_value(2) is True
    assert stack.pop() == 3 and stack.pop() == 1   

    # 6. удаление отсутствующего значения 

    assert stack.remove_value(999) is False

    # 7. разворот и обход связного списка

    linked = LinkedList()

    assert collect_values(linked.head) == []    

    for number in (1, 2, 3):
        linked.append({"isbn": str(number), "number": number})

    assert [r["number"] for r in collect_values(linked.head)] == [1, 2, 3]
    linked.reverse()
    assert [r["number"] for r in collect_values(linked.head)] == [3, 2, 1]
    assert linked.tail.value["number"] == 1     

    # 8. разбор строки: корректная и некорректные

    record, error = parse_line(" 1 ; Иван ; X-1 ; техника ; Книга ", 1, set(), set())

    assert error is None and record["reader"] == "Иван"      # пробелы убрались
    assert parse_line("1;a;b;c", 2, set(), set())[1] is not None        # мало полей
    assert parse_line("x;a;b;c;d", 3, set(), set())[1] is not None      # номер не число
    assert parse_line("1;a;;c;d", 4, set(), set())[1] is not None       # пустой isbn
    assert parse_line("1;a;b;c;d", 5, {1}, set())[1] is not None        # повтор номера
    assert parse_line("1;a;b;c;d", 6, set(), {"b"})[1] is not None      # повтор ISBN

    # 9. insert_sorted, сортировка очереди

    sorted_queue = Queue()

    for number in (3, 1, 2):
        sorted_queue.insert_sorted({"number": number}, get_number)

    assert [r["number"] for r in collect_values(sorted_queue.head)] == [1, 2, 3]

    # 10. выдача книги

    q = Queue()
    q.enqueue({
        "number": 1, 
        "isbn": "A", 
        "section": "s"
        })
    
    history = LinkedList()
    stack_a = Stack()

    assert issue_book(q, history, stack_a)["isbn"] == "A"
    assert len(history) == 1 and stack_a.find("A")
    assert issue_book(q, history, stack_a) is None

    # 11. независимость статистики

    records = [{"number": 1, "isbn": "A", "section": "s"},
               {"number": 2, "isbn": "B", "section": "s"}]
    
    backup = copy.deepcopy(records)

    stack_b = Stack()
    stack_b.push("A")

    first = calculate_statistics(records, stack_b)
    second = calculate_statistics(records, stack_b)

    assert first == second                         
    assert records == backup                        
    assert first["s"] == {"issued": 2, "not_returned": 1, "last_number": 2}

    # 12. пустая статистика 
    assert calculate_statistics([], Stack()) == {}

    print("Все автоматические проверки пройдены.")

# -------------------------------------------
#  главная программа
# -------------------------------------------

def main():
    """ загрузка данных и цикл меню """
    run_tests()       

    queue, by_isbn, errors, valid_count = load_issues(input_file)

    history = LinkedList()
    returns_stack = Stack()

    print(f"Загружено корректных записей: {valid_count}, ошибок: {len(errors)}")
    
    for message in errors:
        print("  " + message)

    while True:
        print_menu()
        try:
            choice = input("Выберите пункт: ").strip()
        except EOFError:                              
            print("\nВвод закончен, завершаю программу.")
            break

        if choice == "1":
            show_queue(queue)

        elif choice == "2":
            record = issue_book(queue, history, returns_stack)
            if record is None:
                print("Очередь выдач пуста — выдавать нечего.")
            else:
                print("Выдана книга: " + format_record(record))

        elif choice == "3":
            isbn = input("Введите ISBN: ").strip()
            if return_book(returns_stack, isbn):
                print("Книга возвращена.")
            else:
                print("Такой книги нет среди выданных (она не выдавалась или уже возвращена).")

        elif choice == "4":
            isbn = cancel_issue(returns_stack)
            if isbn is None:
                print("Стек возвратов пуст — отменять нечего.")
            else:
                print(f"Снят с вершины стека ISBN: {isbn}")

        elif choice == "5":
            show_history(history)

        elif choice == "6":
            order = reverse_history(history)
            print("История развёрнута. Новый порядок:")
            for record in order:
                print(format_record(record))

        elif choice == "7":
            show_statistics(history, returns_stack)

        elif choice == "8":
            isbn = input("Введите ISBN: ").strip()
            record = find_book(by_isbn, isbn)        
            if record is None:
                print("Книга с таким ISBN не найдена.")
            else:
                print("Найдено: " + format_record(record))
                issued = find_in_history(history.head, isbn)
                print("Уже выдавалась." if issued is not None else "Пока не выдавалась.")

        elif choice == "9":
            if save_report(report_file, valid_count, errors, by_isbn, history, returns_stack):
                print(f"Отчёт сохранён в {report_file}")
            else:
                print("Не удалось записать файл отчёта.")

        elif choice == "0":
            print("До свидания!")
            break
        else:
            print("Неизвестный пункт меню, попробуйте ещё раз.")


if __name__ == "__main__":
    main()