import json
import glob
import os

JSON_FOLDER = os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "results", "VF3", "json", "web_Google")

if  __name__ == "__main__":
    
    json_files = glob.glob(f"{JSON_FOLDER}/*.json")
    results = dict()
    
    for file in json_files:
        with open(file, 'r') as f:
            # print(f"Processing file: {file}")
            data = json.load(f)
            configuration = file.split("/")[-1].split(".")[0]
            # print(f"Configuration: {configuration}")
            query_size = configuration.split("query_size_")[-1].split(".json")[0]
            # print(f"\tQuery Size: {query_size}")
            
            if query_size in data.keys():
                if "99" in data[query_size].keys():
                    # print(f"\t\t99%: {data[query_size]['99']}")
                    if "2" not in data[query_size]['99'].keys():
                        print(f"Configuration: {configuration}, NOT completed")
            
            #results[file] = data
    
    # print(json.dumps(results, indent=4))
    