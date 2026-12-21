
import requests

url = "https://maps.mail.ru/osm/tools/overpass/api/interpreter"

query = """
[out:json][timeout:30];
node(21.12,79.05,21.13,79.06);
out 5;
"""

try:
    response = requests.post(
        url,
        data={"data": query},
        timeout=(20, 60),
        headers={
            "User-Agent": "VNIT-Campus-Safety/1.0"
        }
    )

    print("HTTP Status:", response.status_code)

    response.raise_for_status()

    data = response.json()

    print("Connection successful!")
    print("Elements received:", len(data["elements"]))

except Exception as e:
    print("Connection failed:", repr(e))
