import math
import os
import random

from django.core.management.base import BaseCommand
from django.core.files import File
from django.db import IntegrityError

from account.models import CustomUser


class Command(BaseCommand):
    help = "Create mock seller users with Indore locations and profile photos."

    def add_arguments(self, parser):
        parser.add_argument("--count", type=int, default=1000, help="Number of sellers to create")
        parser.add_argument(
            "--password",
            type=str,
            default="password123",
            help="Password to set for created sellers",
        )
        parser.add_argument(
            "--photo-dir",
            type=str,
            default=None,
            help="Optional path to a directory of seller photos (defaults to MEDIA_ROOT/seller_photos)",
        )
        parser.add_argument(
            "--lat",
            type=float,
            default=22.7196,
            help="Center latitude for Indore",
        )
        parser.add_argument(
            "--lng",
            type=float,
            default=75.8577,
            help="Center longitude for Indore",
        )
        parser.add_argument(
            "--radius-km",
            type=float,
            default=5.0,
            help="Random radius in km for seller locations around Indore",
        )

    def handle(self, *args, **options):
        count = options["count"]
        password = options["password"]
        center_lat = options["lat"]
        center_lng = options["lng"]
        radius_km = options["radius_km"]

        from django.conf import settings

        photo_dir = options["photo_dir"]
        if not photo_dir:
            photo_dir = os.path.join(settings.MEDIA_ROOT, "seller_photos")

        if not os.path.isdir(photo_dir):
            self.stderr.write(self.style.ERROR(f"Photo directory not found: {photo_dir}"))
            return

        photo_files = [
            os.path.join(photo_dir, name)
            for name in os.listdir(photo_dir)
            if name.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))
        ]

        if not photo_files:
            self.stderr.write(self.style.ERROR(f"No photos found in: {photo_dir}"))
            return

        created = 0
        i = 1
        while created < count:
            email = f"mock_seller_{i}@example.com"
            phone = f"9000{str(i).zfill(6)}"
            if (
                CustomUser.objects.filter(email__iexact=email).exists()
                or CustomUser.objects.filter(phone=phone).exists()
            ):
                i += 1
                continue

            lat_offset = (random.random() - 0.5) * 2 * (radius_km / 110.574)
            lng_den = 111.320 * max(0.1, math.cos(math.radians(center_lat)))
            lng_offset = (random.random() - 0.5) * 2 * (radius_km / lng_den)

            try:
                user = CustomUser.objects.create_user(
                    email=email,
                    full_name=f"Mock Seller {i}",
                    phone=phone,
                    password=password,
                    user_type="seller",
                    is_verified=True,
                    latitude=center_lat + lat_offset,
                    longitude=center_lng + lng_offset,
                )
            except IntegrityError:
                i += 1
                continue

            photo_path = photo_files[(i - 1) % len(photo_files)]
            with open(photo_path, "rb") as fh:
                user.profile_photo.save(os.path.basename(photo_path), File(fh), save=True)

            created += 1
            i += 1

        self.stdout.write(self.style.SUCCESS(f"Created {created} mock sellers."))
