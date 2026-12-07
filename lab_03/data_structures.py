""" Собственные структуры данных: узел (Node), связный список (LinkedList), очередь (Queue), стек (Stack) """


class Node:
    """ узел хранит значение и ссылку на следующий узел """ 

    def __init__(self, value):
        self.value = value
        self.next = None


class LinkedList:
    """ односвязный список - история выдач. есть голова, хвост и размер """

    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0

    def is_empty(self):
        """ пуст ли список """
        return self.head is None

    def append(self, value):
        """ добавляет значение в конец списка за O(1) """

        new_node = Node(value)

        if self.head is None:
            self.head = new_node
            self.tail = new_node
        else:
            self.tail.next = new_node
            self.tail = new_node
        self.size += 1

    def reverse(self):
        """ разворачивает, проходим по узлу один раз """

        previous = None            
        current = self.head
        self.tail = self.head
       
        while current is not None:
            next_node = current.next
            current.next = previous
            previous = current
            current = next_node
        self.head = previous

    def __len__(self):
        """ длина списка """
        return self.size

    def __repr__(self):
        """ строка типа LinkedList(a -> b -> c) """

        parts = []
        current = self.head

        while current is not None:
            parts.append(str(current.value))
            current = current.next
        return "LinkedList(" + " -> ".join(parts) + ")"


class Queue:
    """ очередь (хранит книги для выдачи) - добавляем в хвост, берём из головы """

    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0

    def is_empty(self):
        """ пуста ли очередь """
        
        return self.head is None

    def enqueue(self, value):
        """ добавляет значение в хвост очереди """

        new_node = Node(value)

        if self.tail is None:
            self.head = new_node
            self.tail = new_node
        else:
            self.tail.next = new_node
            self.tail = new_node
        self.size += 1

    def dequeue(self):
        """ забирает значение из головы очереди """

        if self.head is None:
            raise IndexError("Очередь пуста")
        
        value = self.head.value
        self.head = self.head.next

        if self.head is None:
            self.tail = None
        self.size -= 1
        return value

    def insert_sorted(self, value, key):
        """ вставляет значение, очередь упорядоченнай """

        new_node = Node(value)

        # случай 1: очередь пуста или новый элемент меньше головы — вставляем в начало
        if self.head is None or key(value) < key(self.head.value):
            new_node.next = self.head
            self.head = new_node
            if self.tail is None:
                self.tail = new_node
            self.size += 1
            return
        
        # случай 2: ищем узел, после которого надо вставить
        current = self.head
        while current.next is not None and key(current.next.value) <= key(value):
            current = current.next
        new_node.next = current.next
        current.next = new_node
        if new_node.next is None:
            self.tail = new_node
        self.size += 1

    def __len__(self):
        """ размер очереди """
        return self.sie

    def __repr__(self):
        """ строка типа Queue(голова -> ... -> хвост) """

        parts = []
        current = self.head

        while current is not None:
            parts.append(str(current.value))
            current = current.next
        return "Queue(" + " -> ".join(parts) + ")"


class Stack:
    """ очередь возвратов: последняя выданная книга возвращается первой """

    def __init__(self):
        self.head = None
        self.size = 0

    def is_empty(self):
        """ пуст ли стек """
        return self.head is None

    def push(self, value):
        """ кладёт значение на вершину """

        new_node = Node(value)
        new_node.next = self.head
        self.head = new_node
        self.size += 1

    def pop(self):
        """ снимает значение с вершины """
        if self.head is None:
            raise IndexError("Стек пуст")
        
        value = self.head.value
        self.head = self.head.next
        self.size -= 1
        return value

    def find(self, value):
        """ есть ли значение в стеке """

        current = self.head
        while current is not None:
            if current.value == value:
                return True
            current = current.next
        return False

    def remove_value(self, value):
        """ удаляет значение из любого места стека True/False."""

        previous = None
        current = self.head

        while current is not None:
            if current.value == value:
                if previous is None:            # он на вершине
                    self.head = current.next
                else:                           # он в середине или в конце
                    previous.next = current.next 
                self.size -= 1
                return True
            previous = current
            current = current.next
        return False

    def __len__(self):
        """ размер стека """
        return self.size

    def __repr__(self):
        """ строка типа Stack(вершина -> ... -> дно) """

        parts = []
        current = self.head

        while current is not None:
            parts.append(str(current.value))
            current = current.next
        return "Stack(" + " -> ".join(parts) + ")"