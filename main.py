import requests, zipfile, os, pickle, json, sqlite3
from fuzzywuzzy import fuzz
from dotenv import load_dotenv 

def get_manifest():
    load_dotenv()
    API_KEY = os.getenv("API_KEY")

    mani_url = 'https://bungie.net/common/destiny_content/sqlite/en/world_sql_content_39adcbfdc2021172e8ccf4720ca76023.content'

    # mani_url = 'http://www.bungie.net/common/destiny2_content/sqlite/en/world_sql_content_237cb7b10acb995ee600376decdc38e1.content'

    #Download the file, write it to 'MANZIP'
    r = requests.get(mani_url)
    try:
        with open("MANZIP", "wb") as zip:
            zip.write(r.content)
        print("Download Complete!")
    except:
        print("", end="")

    #Extract the file contents, and rename the extracted file
    # to 'Manifest.content'
    with zipfile.ZipFile('MANZIP') as zip:
        name = zip.namelist()
        zip.extractall()
    os.rename(name[0], 'Manifest.content')
    print('Unzipped!')

hashes = {
    'DestinyInventoryItemDefinition': 'itemHash'
}

def build_dict(hash_dict):
    #connect to the manifest
    con = sqlite3.connect('manifest.content')
    print('Connected')
    #create a cursor object
    cur = con.cursor()

    all_data = {}
    #for every table name in the dictionary
    for table_name in hash_dict.keys():
        #get a list of all the jsons from the table
        cur.execute('SELECT json from '+table_name)
        print('Generating '+table_name+' dictionary....')

        #this returns a list of tuples: the first item in each tuple is our json
        items = cur.fetchall()

        #create a list of jsons
        item_jsons = [json.loads(item[0]) for item in items]

        #create a dictionary with the hashes as keys and the jsons as values
        item_dict = {}
        for item in item_jsons:
            item_dict[item['hash']] = item

        #add that dictionary to our all_data using the name of the table as a key.
        all_data[table_name] = item_dict

    print('Dictionary Generated!')
    return all_data


#check if pickle exists, if not create one.
if os.path.isfile('Manifest.content') == False:
    get_manifest()
    all_data = build_dict(hashes)
    with open('manifest.pickle', 'wb') as data:
        pickle.dump(all_data, data)
        print("'manifest.pickle' created!\nDONE!")

with open('manifest.pickle', 'rb') as data:
    all_data = pickle.load(data)

icon_name = input("Enter name of icon: ")

name_dict = {}

for hash in (all_data['DestinyInventoryItemDefinition']):
    try:
        tmp = (all_data['DestinyInventoryItemDefinition'][hash]['displayProperties'])
        name_dict[tmp['name']] = hash
    except:
        print(str(hash) +" has no key value 'name'")


key_list = list(name_dict.keys())

tuples_list = max([(fuzz.token_set_ratio(icon_name,j),j) for j in key_list])
icon_name = tuples_list[1]

url = "https://bungie.net" + all_data['DestinyInventoryItemDefinition'][name_dict[icon_name]]['displayProperties']['icon']
resp = requests.get(url)
resp.raise_for_status()

with open(icon_name+".jpg", "wb") as f:
    f.write(resp.content)
