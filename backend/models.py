"""SQLAlchemy models — BUDZ-specific data only.

Foodics remains the source of truth for menu, orders, inventory and loyalty
transactions. Postgres here stores the layer Foodics does not: app users,
subscriptions, referrals, gamification, targeted offers and content. Order
rows are metadata only (a pointer to the real Foodics order + BUDZ-side
attribution such as daypart and points).
"""
from datetime import datetime

from sqlalchemy import (Boolean, Column, DateTime, Float, ForeignKey, Integer,
                        String, Text)
from sqlalchemy.orm import DeclarativeBase, relationship


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    phone = Column(String(20), unique=True, nullable=False, index=True)
    name = Column(String(120))
    locale = Column(String(5), default="en")          # en | ar
    tier = Column(String(20), default="bud")          # bud | regular | vip
    points_balance = Column(Integer, default=0)
    referral_code = Column(String(12), unique=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    addresses = relationship("Address", back_populates="user")
    orders = relationship("OrderMeta", back_populates="user")


class Address(Base):
    __tablename__ = "addresses"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    label = Column(String(40))                          # Home, Work
    line = Column(String(255))
    area = Column(String(80), default="Maadi")
    notes = Column(String(255))
    is_default = Column(Boolean, default=False)
    user = relationship("User", back_populates="addresses")


class OrderMeta(Base):
    """BUDZ-side attribution for an order that lives in Foodics."""
    __tablename__ = "orders_meta"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    foodics_order_id = Column(String(40), index=True)
    channel = Column(String(20), default="app")        # app | talabat | elmenus | pos
    fulfilment = Column(String(20), default="pickup")  # pickup | delivery
    daypart = Column(String(10))                        # am | pm
    total = Column(Float, default=0)
    points_earned = Column(Integer, default=0)
    points_redeemed = Column(Integer, default=0)
    payment_method = Column(String(20))                # card | wallet | instapay | cash
    created_at = Column(DateTime, default=datetime.utcnow)
    user = relationship("User", back_populates="orders")


class Subscription(Base):
    """BUDZ Coffee/Matcha Pass — fixed monthly fee for N drinks (V2)."""
    __tablename__ = "subscriptions"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    plan = Column(String(40), default="coffee_pass")
    drinks_quota = Column(Integer, default=30)
    drinks_used = Column(Integer, default=0)
    price_egp = Column(Float, default=0)
    period_start = Column(DateTime, default=datetime.utcnow)
    period_end = Column(DateTime)
    status = Column(String(20), default="active")      # active | paused | cancelled


class Referral(Base):
    __tablename__ = "referrals"
    id = Column(Integer, primary_key=True)
    referrer_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    referee_phone = Column(String(20))
    reward_state = Column(String(20), default="pending")  # pending | earned | expired
    created_at = Column(DateTime, default=datetime.utcnow)


class Gamification(Base):
    __tablename__ = "gamification"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    streak_days = Column(Integer, default=0)
    am_orders = Column(Integer, default=0)             # for cross-daypart mechanic
    pm_orders = Column(Integer, default=0)
    cross_daypart_unlocked = Column(Boolean, default=False)
    badges = Column(Text, default="[]")                # JSON list


class Offer(Base):
    __tablename__ = "offers"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    kind = Column(String(30))                           # slow_hour | birthday | winback | cross_daypart
    title = Column(String(120))
    body = Column(String(255))
    active = Column(Boolean, default=True)
    redeemed = Column(Boolean, default=False)
    expires_at = Column(DateTime)


class Content(Base):
    """In-app content / reels cards (V2)."""
    __tablename__ = "content"
    id = Column(Integer, primary_key=True)
    kind = Column(String(20), default="reel")          # reel | banner | story
    title = Column(String(120))
    media_url = Column(String(255))
    link = Column(String(255))
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class OtpCode(Base):
    """Dev-only OTP store. Production uses an SMS provider."""
    __tablename__ = "otp_codes"
    id = Column(Integer, primary_key=True)
    phone = Column(String(20), index=True)
    code = Column(String(6))
    created_at = Column(DateTime, default=datetime.utcnow)
