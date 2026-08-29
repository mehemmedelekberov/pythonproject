def linear_search(lst, target):
    count = 0
    for i in range(len(lst)):
        count += 1
        if lst[i] == target:
            return i, count
    return -1, count


def binary_search(lst, target):
    left = 0
    right = len(lst) - 1
    count = 0

    while left <= right:
        mid = (left + right) // 2
        count += 1

        if lst[mid] == target:
            return mid, count
        elif lst[mid] < target:
            left = mid + 1
        else:
            right = mid - 1

    return -1, count


numbers = [2, 5, 8, 10, 13, 17, 21, 26, 30]
eded = int(input("Enter a number: "))

bin_indeks, bin_count = binary_search(numbers, eded)
lin_indeks, lin_count = linear_search(numbers, eded)

print(f"Binary search indeks: {bin_indeks}")
print(f"binary search muqasiye: {bin_count}")

print(f"linear search indeks: {lin_indeks}")
print(f"linear search muqasiye: {lin_count}")

if lin_count > bin_count:
    print("liear search daha suretlidir")
elif lin_count < bin_count:
    print("binary search daha suretlidir")
else:
    print("eyni sayda muqasiye aparildi")