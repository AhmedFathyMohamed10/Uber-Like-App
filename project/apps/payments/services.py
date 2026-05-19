from django.db import transaction
from .models import Wallet, Transaction


def get_or_create_wallet(user):
    wallet, created = Wallet.objects.get_or_create(user=user)
    return wallet


def top_up_wallet(user, amount):
    with transaction.atomic():
        wallet = Wallet.objects.select_for_update().get(user=user)
        wallet.balance += amount
        wallet.save(update_fields=["balance"])
        Transaction.objects.create(
            wallet=wallet,
            type="CREDIT",
            amount=amount,
            reference="TOPUP",
            description="Wallet top-up",
        )
    return wallet


def deduct_wallet(user, amount, description="", ride=None):
    with transaction.atomic():
        wallet = Wallet.objects.select_for_update().get(user=user)
        if wallet.balance < amount:
            raise ValueError("Insufficient balance")
        wallet.balance -= amount
        wallet.save(update_fields=["balance"])
        Transaction.objects.create(
            wallet=wallet,
            type="DEBIT",
            amount=amount,
            reference="RIDE",
            description=description,
            ride=ride,
        )
    return wallet


def get_transactions(user, page=1, per_page=20):
    wallet = get_or_create_wallet(user)
    return Transaction.objects.filter(wallet=wallet)
