import random
from datetime import datetime, timedelta

from werkzeug.security import generate_password_hash

from app import create_app
from models import db, User, Address, Product, Order, OrderItem, Coupon, Review


BOTS = [
    {
        "slug": "katbot",
        "name": "Katbot",
        "price_cents": 24900,
        "in_stock": True,
        "description": (
            "Voor als u niet een robot wil bezitten, maar liever dat een robot ú bezit. "
            "Katbot heeft geen respect voor uw persoonlijke ruimte, uw bankstel of slaapritme, maar ahw kijk die oortjes en die pootjes! "
            "Het klinkt soms als een dieselmotor, maar werkt volledig elektrisch. Een stopcontact is voldoende, maar Katbot zal toch blikvoer eisen alsof het verhongert, dit is een bekende bug. "
            "Inclusief uren negeren totdat u net op weg bent naar werk. "
            
        ),
    },
    {
        "slug": "slaapbot-3000",
        "name": "Slaapbot 3000",
        "price_cents": 18900,
        "in_stock": False,
        "description": (
            "Voor mensen die al jaren niet meer goed slapen en dat graag zo houden.\n "
            "Slaapbot 3000 doet heel de dag niets, totdat u wil gaan slapen. "
            "Het zal dan diepe vragen stellen zoals 'hoe omfschrijf ik een kleur?' "
            "of 'kan een migrerende zwaluw een kokosnoot meebrengen?'\n "
            "De bot integreert met uw interne opslag en zal u herinneren aan ongemakkelijke momenten.\n "
            "Valt u tóch in slaap? Dan zal slaapbot-3000 automatisch techno afspelen "
        ),
    },
    {
        "slug": "afwasbot-mini",
        "name": "Afwasbot Mini",
        "price_cents": 12900,
        "in_stock": True,
        "description": (
            "De naam zegt het al: Het wast af. Meestal, of zelden. Het zet je bord terug in de kast "
            "ongeacht of het schoon is. Waarom? Efficient omgaan met water.\n "
            "U vindt betalen voor een bot die vieze vaat in de kast zet wellicht 'onzin'. Beide zijn waar."
        ),
    },
    {
        "slug": "klusjesbot-deluxe",
        "name": "Klusjesbot Deluxe",
        "price_cents": 39900,
        "in_stock": True,
        "description": (
            "Voor wie een robot wil die iets doet, maar niet per se iets nuttigs.\n "
            "De Klusjesbot Deluxe is gespecialiseerd in het verstoppen van de gootsteen, het "
            "losmaken van schroefjes en het kwijtmaken van je autosleutels.\n\n "
            "Werkt op wifi waarmee het verbindt zonder internet. Inclusief handleiding die het zelf verscheurt."
        ),
    },
    {
    "slug": "optimus-lite",
    "name": "Optimus Lite",
    "price_cents": 29900,
    "in_stock": True,
    "description": (
        "Heeft u haast om op tijd bij een afspraak te komen? Dan transformeert "
        "hij direct in een Fiat Panda die vaak wel start.\n Heeft u een peptalk "
        "nodig? Dan zegt hij: 'Ah, joh. Komt goed.'\n De Optimus Lite lekt olie "
        "en moet vaak naar de garage.\n Inclusief een jaar wegenwacht-service die "
        "nooit de juiste spullen bij zich heeft, maar wél factureert."
    ),
},   
]

# Fictieve adressen. Nieuwe gebruikers krijgen deze toegewezen.

ADDRESS_POOL = [
    ("Botstraat 1", "1234 AB", "Amsterdam"),
    ("Botstraat 3", "1234 AB", "Amsterdam"),
    ("Robotlaan 12", "2345 CD", "Rotterdam"),
    ("Robotlaan 14", "2345 CD", "Rotterdam"),
    ("Kattenpad 7", "3456 EF", "Utrecht"),
    ("Kattenpad 9", "3456 EF", "Utrecht"),
    ("Afwasplein 22", "4567 GH", "Den Haag"),
    ("Afwasplein 24", "4567 GH", "Den Haag"),
    ("Sloopkade 5", "5678 IJ", "Eindhoven"),
    ("Sloopkade 7", "5678 IJ", "Eindhoven"),
    ("Zelfstandigheidsweg 88", "6789 KL", "Groningen"),
    ("Zelfstandigheidsweg 90", "6789 KL", "Groningen"),
    ("Robothof 15", "7890 MN", "Tilburg"),
    ("Robothof 17", "7890 MN", "Tilburg"),
    ("Kattenstaart 3", "8901 OP", "Breda"),
    ("Kattenstaart 5", "8901 OP", "Breda"),
    ("Slaapstraat 41", "9012 QR", "Nijmegen"),
    ("Slaapstraat 43", "9012 QR", "Nijmegen"),
    ("Afwasbocht 8", "0123 ST", "Haarlem"),
    ("Afwasbocht 10", "0123 ST", "Haarlem"),
]

DUMMY_USERS = [
    ("m.devries", "Welkom123!"),
    ("s.jansen", "Welkom123!"),
    ("j.bakker", "Welkom123!"),
    ("a.visser", "Welkom123!"),
    ("r.smit", "Welkom123!"),
    ("l.meijer", "Welkom123!"),
]


SEED_REVIEWS = [
    ("katbot", "m.devries", 4, "Werkt prima maar soms valt he me ineens aan?!"),
    ("katbot", "s.jansen", 5, "Precies wat ik zocht. Staart me nu aan vanaf de boekenkast"),
    ("afwasbot-mini", "j.bakker", 3, "Ik heb een hele hoop water bespaard, alleen jammer van de vieze borden"),
    ("afwasbot-mini", "a.visser", 2, "Waterbesparend zeggen ze. Nou de mijne wast al mijn borden af. Ik wil geen schone vaat ik wil water besparen. Wel snelle levering."),
    ("klusjesbot-deluxe", "r.smit", 5, "Eindelijk kan ik me weer richten op wat telt: onnodige problemen"),
    ("optimus-lite", "l.meijer", 1, "'Ik heb de wegenwacht niet eens gebeld maar ze kwamen toch langs. Nu heb ik een dikke factuur op de mat en ze zeiden dat ze volgende week wéér langskomen met wél de juiste spullen. De Fiat start helemaal niet."),
]


def next_address(index):
    street, postal, city = ADDRESS_POOL[index % len(ADDRESS_POOL)]
   
    card = f"4242 4242 4242 {1000 + index:04d}"
    return street, postal, city, card, "123"


def make_order_ref(n):
    return f"ORD-2026-{n:04d}"


def make_invoice_ref(n):
    return f"INV-2026-{n:04d}"


def seed():
    app = create_app()
    with app.app_context():
        db.drop_all()
        db.create_all()

      
        products = {}
        for b in BOTS:
            p = Product(**b)
            db.session.add(p)
            products[b["slug"]] = p
        db.session.flush()

        # Dummy users + addresses + orders
        users = []
        order_counter = 1
        statuses = ["pending", "shipped", "delivered"]

        for i, (username, password) in enumerate(DUMMY_USERS):
            u = User(username=username, password_hash=generate_password_hash(password))
            db.session.add(u)
            db.session.flush()

            street, postal, city, card, cvv = next_address(i)
            addr = Address(
                user_id=u.id,
                street=street,
                postal_code=postal,
                city=city,
                card_number=card,
                card_cvv=cvv,
            )
            db.session.add(addr)
            users.append(u)

            # 1-3 bestellingen per dummyuser
            n_orders = random.randint(1, 3)
            for _ in range(n_orders):
                status = random.choice(statuses)
                order = Order(
                    order_ref=make_order_ref(order_counter),
                    user_id=u.id,
                    status=status,
                    invoice_ref=make_invoice_ref(order_counter),
                    shipping_address=f"{street}, {postal} {city}",
                    total_cents=0,
                )
                db.session.add(order)
                db.session.flush()

                # 1-2 items per order
                chosen = random.sample(list(products.values()), k=random.randint(1, 2))
                total = 0
                for prod in chosen:
                    qty = 1
                    oi = OrderItem(
                        order_id=order.id,
                        product_id=prod.id,
                        quantity=qty,
                        price_cents=prod.price_cents,
                    )
                    db.session.add(oi)
                    total += prod.price_cents * qty
                order.total_cents = total

                order_counter += 1

        # Coupons
        db.session.add(Coupon(code="WELKOM10", discount_percent=10, max_uses=1000, uses=0, active=True))
        db.session.add(Coupon(code="ZOMER15", discount_percent=15, max_uses=500, uses=0, active=True))
        db.session.add(Coupon(code="FREEBOT50", discount_percent=50, max_uses=10, uses=0, active=True))
        db.session.add(Coupon(code="OUDJAAR25", discount_percent=25, max_uses=0, uses=0, active=False))

        # Seed reviews
        for slug, username, rating, body in SEED_REVIEWS:
            user = next((u for u in users if u.username == username), None)
            db.session.add(
                Review(
                    product_id=products[slug].id,
                    user_id=user.id if user else None,
                    author_name=username,
                    rating=rating,
                    body=body,
                )
            )

        db.session.commit()
        print(f"Seeded {len(BOTS)} products, {len(users)} users, {order_counter - 1} orders.")


if __name__ == "__main__":
    seed()
