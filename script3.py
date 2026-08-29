N = int(input("Enter a number: "))
i = 0
while i <= N:
    if i % 2 != 0:
        kvadrat = i ** 2
        eded = kvadrat
        while eded > 0:
            if eded % 10 == 3:
                print(kvadrat)
                break
            eded //= 10
    i = i + 1