"""
Fixtures locales pour les tests
"""
import pytest


@pytest.fixture
def sample_data(db, user_factory, customer_factory, produit_factory):
    """Crée des données de test standard"""
    users = [user_factory(username=f'user{i}') for i in range(3)]
    customers = [customer_factory(user=user) for user in users]
    produits = [produit_factory(nom=f'Produit{i}') for i in range(5)]
    
    return {
        'users': users,
        'customers': customers,
        'produits': produits
    }