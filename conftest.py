import os
import sys
import django
from django.conf import settings

# ✅ Utiliser test_settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cooldeal.test_settings')

if not settings.configured:
    django.setup()

import pytest
from django.contrib.auth.models import User
from django.test import Client
from faker import Faker
import uuid

# Imports des models
from customer.models import (
    Customer, Commande, PasswordResetToken, Panier, ProduitPanier
)
from shop.models import (
    Etablissement, 
    CategorieProduit, 
    CategorieEtablissement,
    Produit, 
    Favorite
)
from cities_light.models import City

fake = Faker('fr_FR')

# ✅ FIXTURES

@pytest.fixture
def user_factory(db):
    """Factory pour créer des utilisateurs"""
    def create_user(username=None, **kwargs):
        if username is None:
            username = f"testuser_{uuid.uuid4().hex[:8]}"
        
        return User.objects.create_user(
            username=username,
            email=kwargs.get('email', f'{username}@test.com'),
            password=kwargs.get('password', 'testpass123'),
            first_name=kwargs.get('first_name', 'Test'),
            last_name=kwargs.get('last_name', 'User')
        )
    return create_user


@pytest.fixture
def categorie_etab_factory(db):
    """Factory pour créer des catégories établissement"""
    def create_categorie(**kwargs):
        return CategorieEtablissement.objects.create(
            nom=kwargs.get('nom', f'Category_{uuid.uuid4().hex[:8]}'),
            description=kwargs.get('description', 'Test description'),
            status=kwargs.get('status', True)
        )
    return create_categorie


@pytest.fixture
def etablissement_factory(db, user_factory, categorie_etab_factory):
    """Factory pour créer des établissements"""
    def create_etablissement(user=None, **kwargs):
        if user is None:
            user = user_factory()
        
        categorie = categorie_etab_factory()
        
        return Etablissement.objects.create(
            user=user,
            nom=kwargs.get('nom', f'Shop_{uuid.uuid4().hex[:8]}'),
            description=kwargs.get('description', 'Test shop'),
            categorie=categorie,
            adresse=kwargs.get('adresse', '123 Street'),
            contact_1=kwargs.get('contact_1', '0712345678'),
            status=kwargs.get('status', True)
        )
    return create_etablissement


@pytest.fixture
def customer_factory(db, user_factory):
    """Factory pour créer des clients"""
    def create_customer(user=None, **kwargs):
        if user is None:
            user = user_factory()
        
        return Customer.objects.create(
            user=user,
            contact_1=kwargs.get('contact_1', '0712345678'),
            adresse=kwargs.get('adresse', 'Test Address'),
            photo=None,  # ✅ IMPORTANT: photo=None
            pays=kwargs.get('pays', 'CI'),
            contact_2=kwargs.get('contact_2', '0798765432'),
            ville=City.objects.first()
        )
    return create_customer


@pytest.fixture
def categorie_produit_factory(db):
    """Factory pour créer des catégories produit"""
    def create_categorie(**kwargs):
        return CategorieProduit.objects.create(
            nom=kwargs.get('nom', f'ProdCat_{uuid.uuid4().hex[:8]}'),
            description=kwargs.get('description', 'Test'),
            status=kwargs.get('status', True)
        )
    return create_categorie


@pytest.fixture
def produit_factory(db, etablissement_factory, categorie_produit_factory):
    """Factory pour créer des produits"""
    def create_produit(etablissement=None, **kwargs):
        if etablissement is None:
            etablissement = etablissement_factory()
        
        categorie = categorie_produit_factory()
        
        return Produit.objects.create(
            nom=kwargs.get('nom', f'Product_{uuid.uuid4().hex[:8]}'),
            slug=kwargs.get('slug', f'product-{uuid.uuid4().hex[:8]}'),
            description=kwargs.get('description', 'Test product'),
            description_deal=kwargs.get('description_deal', 'Test deal'),
            prix=kwargs.get('prix', 10000),
            categorie=categorie,
            etablissement=etablissement,
            status=kwargs.get('status', True)
        )
    return create_produit


@pytest.fixture
def authenticated_client(db, user_factory, customer_factory):
    """Client authentifié"""
    client = Client()
    user = user_factory(username='testuser')
    customer_factory(user=user)
    client.force_login(user)
    return client


@pytest.fixture
def client():
    """Client non authentifié"""
    return Client()