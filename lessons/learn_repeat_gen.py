# НЕМНОГО ПОВТОРЕНИЯ

from sys import getsizeof

numbers1 = list(range(10_000_000))
numbers2 = numbers1
numbers3 = numbers1
numbers4 = numbers1
numbers5 = numbers1
numbers6 = numbers1
numbers7 = numbers1
numbers8 = numbers1
numbers9 = numbers1
numbers10 = numbers1
numbers11 = numbers1
numbers12 = numbers1
numbers13 = numbers1
numbers14 = numbers1
numbers15 = numbers1
print(getsizeof(numbers1)) # 80 мб


gen_numbers = (i for i in range(10_000_000)) 
print(getsizeof(gen_numbers)) # 0.002 мб
print(next(gen_numbers))

# next(i) in iter(gen_numbers)
for i in gen_numbers:
    print(i)

input("Введите что-нибудь чтобы продолжить: ")

