import os
import random

import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'settings')
django.setup()

from datacenter.models import Passcard  # noqa: E402

if __name__ == '__main__':
    # Программируем здесь
    print('Количество пропусков:', Passcard.objects.count())  # noqa: T001
    print("\n")
    
    posts = Passcard.objects.all()
    active_passcards = Passcard.objects.filter(is_active=True)
    print(posts)
    print("\n")

    some_post = random.choice(posts)
    print(
        f"owner_name: {some_post.owner_name}\n"
        f"passcode: {some_post.passcode}\n"
        f"created_at: {some_post.created_at}\n"
        f"is_active: {some_post.is_active}"
    )
    print("\n")

    print(
        f"Всего пропусков: {len(posts)}\n"
        f"Активных пропусков: {len(active_passcards)}"
    )