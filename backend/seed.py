"""Seed the dev database with demo users + orders so the dashboard and app
history are meaningful out of the box.

Run:  python -m backend.seed   (or  python backend/seed.py)

Menu data is not seeded into Postgres — it comes from the Foodics adapter
(source of truth). This only creates BUDZ-side data.
"""
import random
import uuid
from datetime import datetime, timedelta

from backend.db import SessionLocal, engine, init_db
from backend.models import (Base, Content, Gamification, OrderMeta,
                            Subscription, User)

CHANNELS = ["app", "app", "app", "app", "talabat", "elmenus", "pos"]  # app-weighted
METHODS = ["card", "wallet", "instapay", "cash"]


def run():
    # Fresh start for a clean demo.
    Base.metadata.drop_all(engine)
    init_db()
    db = SessionLocal()

    # Demo users
    users = []
    names = ["Nour", "Omar", "Salma", "Youssef", "Layla", "Karim", "Hana", "Tarek"]
    for i, nm in enumerate(names):
        u = User(
            phone=f"0100000000{i}", name=nm, locale=random.choice(["en", "ar"]),
            tier=random.choice(["bud", "bud", "regular", "vip"]),
            points_balance=random.randint(0, 800),
            referral_code="BUDZ" + uuid.uuid4().hex[:6].upper(),
        )
        db.add(u)
        db.flush()
        db.add(Gamification(user_id=u.id))
        users.append(u)
    db.flush()

    # Demo orders across channels/dayparts over the last 30 days.
    for _ in range(220):
        u = random.choice(users)
        channel = random.choice(CHANNELS)
        daypart = random.choice(["am", "am", "pm"])  # coffee-heavy mornings
        # AM = beverage tickets, PM = pizza tickets.
        total = random.randint(90, 260) if daypart == "am" else random.randint(350, 700)
        redeemed = random.choice([0, 0, 0, 100, 200])
        db.add(OrderMeta(
            user_id=u.id, foodics_order_id=f"FD-{uuid.uuid4().hex[:8].upper()}",
            channel=channel, fulfilment=random.choice(["pickup", "pickup", "delivery"]),
            daypart=daypart, total=total,
            points_earned=int(total), points_redeemed=redeemed,
            payment_method=random.choice(METHODS),
            created_at=datetime.utcnow() - timedelta(days=random.randint(0, 30)),
        ))
        g = db.query(Gamification).filter(Gamification.user_id == u.id).first()
        if daypart == "am":
            g.am_orders += 1
        else:
            g.pm_orders += 1
        if g.am_orders and g.pm_orders:
            g.cross_daypart_unlocked = True

    # A couple of active subscriptions (Coffee Pass).
    for u in random.sample(users, 3):
        db.add(Subscription(
            user_id=u.id, plan="coffee_pass", drinks_quota=30,
            drinks_used=random.randint(0, 25), price_egp=1499, status="active",
            period_end=datetime.utcnow() + timedelta(days=20),
        ))

    # Some content cards.
    db.add(Content(kind="banner", title="Truffle Mushroom is back 🍕", active=True))
    db.add(Content(kind="reel", title="How we pull our espresso ☕", active=True))

    db.commit()
    print(f"Seeded {len(users)} users, 220 orders, 3 subscriptions.")


if __name__ == "__main__":
    run()
