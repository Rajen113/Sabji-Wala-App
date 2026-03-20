import os
import requests

image_urls = [
    "https://picsum.photos/seed/user1/300/300",
    "https://picsum.photos/seed/user2/300/300",
    "https://picsum.photos/seed/user3/300/300",
    "https://picsum.photos/seed/user4/300/300",
    "https://picsum.photos/seed/user5/300/300",
    "https://picsum.photos/seed/user6/300/300",
    "https://picsum.photos/seed/user7/300/300",
    "https://picsum.photos/seed/user8/300/300",
    "https://picsum.photos/seed/user9/300/300",
    "https://picsum.photos/seed/user10/300/300",
    "https://picsum.photos/seed/user11/300/300",
    "https://picsum.photos/seed/user12/300/300",
    "https://picsum.photos/seed/user13/300/300",
    "https://picsum.photos/seed/user14/300/300",
    "https://picsum.photos/seed/user15/300/300",
    "https://picsum.photos/seed/user16/300/300",
    "https://picsum.photos/seed/user17/300/300",
    "https://picsum.photos/seed/user18/300/300",
    "https://picsum.photos/seed/user19/300/300",
    "https://picsum.photos/seed/user20/300/300",
    "https://picsum.photos/seed/user21/300/300",
    "https://picsum.photos/seed/user22/300/300",
    "https://picsum.photos/seed/user23/300/300",
    "https://picsum.photos/seed/user24/300/300",
    "https://picsum.photos/seed/user25/300/300",
    "https://picsum.photos/seed/user26/300/300",
    "https://picsum.photos/seed/user27/300/300",
    "https://picsum.photos/seed/user28/300/300",
    "https://picsum.photos/seed/user29/300/300",
    "https://picsum.photos/seed/user30/300/300",
    "https://picsum.photos/seed/user31/300/300",
    "https://picsum.photos/seed/user32/300/300",
    "https://picsum.photos/seed/user33/300/300",
    "https://picsum.photos/seed/user34/300/300",
    "https://picsum.photos/seed/user35/300/300",
    "https://picsum.photos/seed/user36/300/300",
    "https://picsum.photos/seed/user37/300/300",
    "https://picsum.photos/seed/user38/300/300",
    "https://picsum.photos/seed/user39/300/300",
    "https://picsum.photos/seed/user40/300/300",
    "https://picsum.photos/seed/user41/300/300",
    "https://picsum.photos/seed/user42/300/300",
    "https://picsum.photos/seed/user43/300/300",
    "https://picsum.photos/seed/user44/300/300",
    "https://picsum.photos/seed/user45/300/300",
    "https://picsum.photos/seed/user46/300/300",
    "https://picsum.photos/seed/user47/300/300",
    "https://picsum.photos/seed/user48/300/300",
    "https://picsum.photos/seed/user49/300/300",
    "https://picsum.photos/seed/user50/300/300",
]

save_dir = "media/seller_photos"
os.makedirs(save_dir, exist_ok=True)

for i, url in enumerate(image_urls, start=1):
    file_path = os.path.join(save_dir, f"user{i}.jpg")
    try:
        response = requests.get(url, timeout=20)
        response.raise_for_status()
        with open(file_path, "wb") as f:
            f.write(response.content)
        print(f"Downloaded: {file_path}")
    except Exception as e:
        print(f"Failed user{i}: {e}")
