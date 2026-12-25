"""Dynamic test data generators powered by Faker for repeatable QA execution."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from faker import Faker

fake = Faker("en_US")


@dataclass(frozen=True)
class UserProfile:
    name: str
    email: str
    password: str
    title: str
    first_name: str
    last_name: str
    company: str
    address1: str
    address2: str
    country: str
    state: str
    city: str
    zipcode: str
    mobile_number: str
    birth_date: str
    birth_month: str
    birth_year: str


@dataclass(frozen=True)
class PaymentDetails:
    name_on_card: str
    card_number: str
    cvc: str
    expiry_month: str
    expiry_year: str


def generate_user_profile(prefix: str = "qa") -> UserProfile:
    """Create a unique user profile compatible with Automation Exercise forms."""
    first = fake.first_name()
    last = fake.last_name()
    token = uuid.uuid4().hex[:8]
    return UserProfile(
        name=f"{first} {last}",
        email=f"{prefix}_{first.lower()}_{token}@example.test",
        password=f"QaPass!{token}",
        title="Mr",
        first_name=first,
        last_name=last,
        company=fake.company(),
        address1=fake.street_address(),
        address2=f"Apt {fake.building_number()}",
        country="United States",
        state=fake.state(),
        city=fake.city(),
        zipcode=fake.zipcode(),
        mobile_number=fake.numerify("9#########"),
        birth_date="15",
        birth_month="May",
        birth_year="1995",
    )


def generate_payment_details(full_name: str = "QA Test Buyer") -> PaymentDetails:
    """Return synthetic non-production card details for checkout form testing."""
    return PaymentDetails(
        name_on_card=full_name,
        card_number="4111111111111111",
        cvc="123",
        expiry_month="12",
        expiry_year="2030",
    )
