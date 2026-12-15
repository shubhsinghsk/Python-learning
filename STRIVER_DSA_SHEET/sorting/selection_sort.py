# n = int(input("Please provide length of array: "))
# l = list(map(int, input("Please provide array elements: ").split()))

l = [13, 46, 24, 52, 20, 9]
n = 6

def selection_sort(n, l):
    for i in range(1, n):
        min_idx = i-1
        for j in range(i, n):
            if l[j] < l[min_idx]:
                min_idx = j
            
        temp = l[i-1]
        l[i-1] = l[min_idx]
        l[min_idx] = temp

    return l

sort_array = selection_sort(n, l)

print(sort_array)

