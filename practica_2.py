# class Student: 
#     def __init__(self, name, group):
#         self.name = name 
#         self.group = group 

# first = Student('Иванов Иван', 'Б26-902')

# print(first.name)


def same_object(a, b):
    """ True, если a и b — один и тот же объект """
    return id(a) == id(b)


def same_value(a, b):
    """True, если значения a и b равны"""
    return a == b


def deep_compare(a, b):
    """True, если структуры a и b равны на всех уровнях вложенности"""
    if type(a) is not type(b):
        return False
    return a == b


a = [1, 2, 3]
b = a
c = [1, 2, 3]

print(same_object(a, b))
print(same_object(a, c))
print(same_value(a, c))  
print(deep_compare([[1, 2]], [[1, 2]]))  
print(deep_compare([[1, 2]], [[1, 3]]))  
