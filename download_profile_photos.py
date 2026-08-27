import os
import requests
import time

save_dir = "media/seller_photos"
os.makedirs(save_dir, exist_ok=True)

for i in range(1, 51):
    url = f"https://thispersondoesnotexist.com/?seed=user{i}"
    file_path = os.path.join(save_dir, f"user{i}.jpg")

    try:
        response = requests.get(
            url,
            timeout=30,
            headers={
                "User-Agent": "Mozilla/5.0"
            }
        )
        response.raise_for_status()

        with open(file_path, "wb") as f:
            f.write(response.content)

        print(f"Downloaded: {file_path}")
        time.sleep(1)

    except Exception as e:
        print(f"Failed user{i}: {e}")
