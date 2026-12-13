import requests
from pathlib import Path

# Run: uv run python cli\test\brsApi.py

url = "https://Api.BrsApi.ir/Tsetmc/AllSymbols.php?key=YourApiKey"

# تنظیم یوزر ایجنت برای جلوگیری از بلاک شدن به دلیل اینکه یوزر ایجنت پایتون در استاندارد فایروال 6جی مسدود می‌شود

headers = {

    "User-Agent": "Mozilla/5.0 (Windows NT 6.1; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 OPR/106.0.0.0",
    "Accept": "application/json, text/plain, */*"
}

response = requests.get(url, headers=headers)

if response.status_code == 200:
    file_path = Path(__file__).parent / "response.json"
    with open(file_path, "w", encoding="utf-8") as file:
        file.write(response.text)
else:
    print(f"Error: {response.status_code}")