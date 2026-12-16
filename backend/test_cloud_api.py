
import json
from urllib.request import urlopen

BASE_URL = "http://127.0.0.1:5000"

endpoints = {
    "Categories": "/api/categories",
    "Products": "/api/products",
    "User Session": "/api/me",
    "Cart Count": "/api/cart/count"
}

passed = 0
failed = 0

print("=" * 50)
print("HOMEKART CLOUD API TEST")
print("=" * 50)

for name, endpoint in endpoints.items():

    try:
        with urlopen(BASE_URL + endpoint, timeout=30) as response:
            data = json.loads(response.read().decode("utf-8"))

            print(f"\n{name}")
            print(f"Status Code: {response.status}")

            if isinstance(data, list):
                print(f"Total Records: {len(data)}")
            else:
                print("Response:", data)

            print("Result: PASSED")
            passed += 1

    except Exception as error:
        print(f"\n{name}")
        print("Result: FAILED")
        print("Error:", error)
        failed += 1

print("\n" + "=" * 50)
print("FINAL TEST SUMMARY")
print("=" * 50)
print("Total Tests:", len(endpoints))
print("Passed:", passed)
print("Failed:", failed)

if failed == 0:
    print("ALL API TESTS PASSED")
else:
    print("PLEASE CHECK FAILED APIs")
