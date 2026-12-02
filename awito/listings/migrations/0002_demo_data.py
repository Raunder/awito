from datetime import timedelta

from django.db import migrations
from django.utils import timezone

DEMO_SELLER = {
    'name': 'Алексей Иванов',
    'phone': '+7 (900) 123-45-67',
    'email': 'seller@example.com',
}

DEMO_LISTINGS = [
    (
        'Ноутбук ASUS ZenBook 14',
        54900,
        'Лёгкий и компактный ноутбук, покупал для учёбы. '
        'Состояние отличное, аккумулятор держит около 8 часов.\n\n'
        'В комплекте зарядное устройство и чехол. Причина продажи — перешёл на стационарный компьютер.',
        1,
    ),
    (
        'Горный велосипед Merida',
        28500,
        'Велосипед с алюминиевой рамой, 21 скорость, дисковые тормоза. '
        'Обслуживание проходил в начале сезона. Рама рассчитана на рост 170–185 см.',
        3,
    ),
    (
        'Кресло для работы IKEA MARKUS',
        6900,
        'Удобное кресло с высокой спинкой и поддержкой поясницы. '
        'Ткань чистая, механизмы работают исправно. Самовывоз.',
        5,
    ),
    (
        'Смартфон Samsung Galaxy S21',
        32000,
        'Смартфон в хорошем состоянии, без сколов и царапин на экране. '
        'Полный комплект: коробка, кабель, зарядный блок. Батарея в норме.',
        7,
    ),
    (
        'Стеллаж для книг',
        3500,
        'Деревянный стеллаж из пяти полок, светлый дуб. Размеры: 80 × 30 × 180 см. '
        'Разбирается для перевозки.',
        9,
    ),
    (
        'Детская коляска-трансформер',
        12000,
        'Коляска для прогулок и сна, использовалась один сезон. '
        'Чехлы стираны, колёса в хорошем состоянии. Есть дождевик и сумка для покупок.',
        11,
    ),
    (
        'Кофемашина De’Longhi',
        21500,
        'Рожковая кофемашина, готовит эспрессо и капучино. '
        'Регулярно чистилась, работает без нареканий. В комплекте темпер и молочник.',
        13,
    ),
]


def seed_demo_data(apps, schema_editor):
    Seller = apps.get_model('listings', 'Seller')
    Listing = apps.get_model('listings', 'Listing')

    seller, _ = Seller.objects.get_or_create(
        email=DEMO_SELLER['email'],
        defaults={
            'name': DEMO_SELLER['name'],
            'phone': DEMO_SELLER['phone'],
        },
    )

    now = timezone.now()
    for title, price, description, days_ago in DEMO_LISTINGS:
        listing, created = Listing.objects.get_or_create(
            title=title,
            seller=seller,
            defaults={'price': price, 'description': description},
        )
        if created:
            Listing.objects.filter(pk=listing.pk).update(
                created_at=now - timedelta(days=days_ago)
            )


def remove_demo_data(apps, schema_editor):
    Seller = apps.get_model('listings', 'Seller')
    Listing = apps.get_model('listings', 'Listing')

    listings = Listing.objects.filter(seller__email=DEMO_SELLER['email'])
    listings.delete()
    Seller.objects.filter(email=DEMO_SELLER['email']).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('listings', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(seed_demo_data, remove_demo_data),
    ]
