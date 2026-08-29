N = int(input("Enter a number: "))
i = 0
totalsum = 0
while i <= N:
    if i % 2 == 1:
        totalsum += i
    i = i + 1
print(totalsum)

