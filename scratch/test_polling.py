import asyncio
import requests

TOKEN = "8602441886:AAExnGt9BaiF5A95X_thU9vn1oPxZXDsaz4"

async def test_polling():
    offset = 0
    print("Testing basic polling...")
    while True:
        url = f"https://api.telegram.org/bot{TOKEN}/getUpdates?offset={offset}&timeout=5"
        try:
            r = requests.get(url).json()
            if r["ok"]:
                for update in r["result"]:
                    print(f"Update received: {update}")
                    offset = update["update_id"] + 1
            else:
                print(f"Error: {r}")
        except Exception as e:
            print(f"Exception: {e}")
        await asyncio.sleep(1)

if __name__ == "__main__":
    asyncio.run(test_polling())
