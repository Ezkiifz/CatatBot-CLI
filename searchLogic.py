PER_PAGE = 5

def binarySearchalgorithmUser(array, searchvalue, key):
    sorted_array = sorted(array, key=lambda row: str(row[key]).lower())
    target = searchvalue.lower()
    indexLow, indexHigh = 0, len(sorted_array) - 1
    while indexLow <= indexHigh:
        mid = (indexLow + indexHigh) // 2
        midVal = str(sorted_array[mid][key]).lower()
        if midVal == target:
            return [sorted_array[mid]]
        elif midVal < target:
            indexLow = mid + 1
        else:
            indexHigh = mid - 1
    return []


