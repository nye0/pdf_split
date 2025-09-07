import os

folder_path = '/Users/ningrongye/splits'
output_file = 'file_list.txt'

file_list = [
    os.path.join(folder_path, f)
    for f in os.listdir(folder_path)
    if os.path.isfile(os.path.join(folder_path, f))
]

# Save to file
with open(output_file, 'w') as f_out:
    for file_path in file_list:
        f_out.write(file_path + '\n')
