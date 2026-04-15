import json
def read_db(filename):
    try:
        with open(filename, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

def write_db(filename, data):
    with open(filename, 'w') as f:
        json.dump(data, f, indent = 2) 
               