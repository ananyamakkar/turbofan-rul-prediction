import json
from urllib.request import Request, urlopen

from src.data import load_split

test = load_split("data/raw/test_FD001.txt")
engine = test[test.unit == 1].drop(columns=["unit", "cycle"])

body = json.dumps({"readings": engine.to_dict(orient="records")}).encode()
request = Request("http://127.0.0.1:8000/predict", data=body,
                  headers={"Content-Type": "application/json"})

with urlopen(request) as response:
    print(response.read().decode())