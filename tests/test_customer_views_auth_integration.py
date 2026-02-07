"""
Tests d'intégration pour l'authentification et le panier
VALIDATION : Comportement réel utilisateur
"""

import pytest
from django.urls import reverse
from django.contrib.auth.models import User
from customer.models import Panier, ProduitPanier
import json


@pytest.mark.django_db
@pytest.mark.integration
@pytest.mark.auth
class TestAuthViews:
    """Tests d'authentification"""
    
    def test_login_page_loads(self, client):
        """VALIDATION : Page login affichée"""
        response = client.get(reverse('login'))
        
        assert response.status_code == 200

    def test_signup_page_loads(self, client):
        """VALIDATION : Page signup affichée"""
        response = client.get(reverse('guests_signup'))
        
        assert response.status_code == 200

    def test_login_valid_credentials(self, client, authenticated_user):
        """VALIDATION : Login valide"""
        response = client.post(
            reverse('post'),
            data=json.dumps({
                'username': authenticated_user.username,
                'password': 'testpass123'
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = json.loads(response.content)
        assert data['success'] is True

    def test_login_invalid_password(self, client, authenticated_user):
        """VALIDATION : Password incorrect"""
        response = client.post(
            reverse('post'),
            data=json.dumps({
                'username': authenticated_user.username,
                'password': 'wrongpassword'
            }),
            content_type='application/json'
        )
        
        data = json.loads(response.content)
        assert data['success'] is False

    def test_login_invalid_username(self, client):
        """VALIDATION : Username inexistant"""
        response = client.post(
            reverse('post'),
            data=json.dumps({
                'username': 'inexistant',
                'password': 'password'
            }),
            content_type='application/json'
        )
        
        data = json.loads(response.content)
        assert data['success'] is False

    def test_signup_valid(self, client):
        """VALIDATION : Inscription valide"""
        response = client.post(
            reverse('inscription'),
            {
                'nom': 'Dupont',
                'prenoms': 'Jean',
                'username': 'jeandupont',
                'email': 'jean@example.com',
                'phone': '0712345678',
                'adresse': '123 Rue Test',
                'ville': '',
                'password': 'SecurePass123!',
                'passwordconf': 'SecurePass123!'
            }
        )
        
        user_exists = User.objects.filter(username='jeandupont').exists()
        assert user_exists is True

    def test_signup_mismatched_passwords(self, client):
        """VALIDATION : Mots de passe différents"""
        response = client.post(
            reverse('inscription'),
            {
                'nom': 'Dupont',
                'prenoms': 'Jean',
                'username': 'jeandupont2',
                'email': 'jean2@example.com',
                'phone': '0712345678',
                'adresse': '123 Rue Test',
                'ville': '',
                'password': 'Pass123!',
                'passwordconf': 'DifferentPass123!'
            }
        )
        
        user_exists = User.objects.filter(username='jeandupont2').exists()
        assert user_exists is False

    def test_logout(self, authenticated_client):
        """VALIDATION : Déconnexion"""
        response = authenticated_client.get(reverse('deconnexion'))
        
        assert response.status_code == 302


@pytest.mark.django_db
@pytest.mark.integration
@pytest.mark.cart
class TestCartIntegration:
    """Tests du panier"""
    
    def test_add_to_cart(self, authenticated_client, authenticated_customer, produit_factory):
        """VALIDATION : Ajouter au panier"""
        panier = authenticated_customer.user_panier.create()
        produit = produit_factory()
        
        response = authenticated_client.post(
            reverse('add_to_cart'),
            data=json.dumps({
                'produit': produit.id,
                'panier': panier.id,
                'quantite': 2
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200

    def test_delete_from_cart(self, authenticated_client, authenticated_customer, produit_factory):
        """VALIDATION : Retirer du panier"""
        panier = authenticated_customer.user_panier.create()
        produit = produit_factory()
        pp = ProduitPanier.objects.create(
            produit=produit,
            panier=panier,
            quantite=2
        )
        
        response = authenticated_client.post(
            reverse('delete_from_cart'),
            data=json.dumps({
                'produit_panier': pp.id
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200

    def test_update_cart_quantity(self, authenticated_client, authenticated_customer, produit_factory):
        """VALIDATION : Mettre à jour quantité"""
        panier = authenticated_customer.user_panier.create()
        produit = produit_factory()
        pp = ProduitPanier.objects.create(
            produit=produit,
            panier=panier,
            quantite=1
        )
        
        response = authenticated_client.post(
            reverse('update_cart'),
            data=json.dumps({
                'produit_panier': pp.id,
                'quantite': 5
            }),
            content_type='application/json'
        )
        
        pp.refresh_from_db()
        assert pp.quantite == 5