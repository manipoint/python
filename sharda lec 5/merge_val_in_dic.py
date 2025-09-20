def merge_dic(dict1,dict2):
    merged = dict1.copy()
    for key,value in dict2.items():
        if key in merged:
            merged[key] += value
        else:
            merged[key] = value
    return merged

dict1 = {'a': 1, 'b': 2, 'c': 3, 'd': 4}
dict2 = {'c': 5, 'd': 6, 'e': 7, 'f': 8}
merged = merge_dic(dict1,dict2)    

print("items in dict1",dict1.items())
print(merged)    