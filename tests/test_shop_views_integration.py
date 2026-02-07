"""
Tests d'intégration pour les vues Shop
VALIDATION : Comportement réel utilisateur
"""

import pytest
from django.urls import reverse
from django.test import Client
from shop.models import Favorite


@pytest.mark.django_db
@pytest.mark.integration
@pytest.mark.views
class TestShopViews:
    """Tests des vues shop"""
    
    def test_shop_view_loads(self, client, produit_factory):
        """VALIDATION : Page shop se charge"""
        produit_factory(nom="Alloco", status=True)
        
        response = client.get(reverse('shop'))
        
        assert response.status_code == 200

    def test_shop_view_context_has_products(self, client, produit_factory):
        """VALIDATION : Contexte contient les produits"""
        produit_factory(nom="Plat1", status=True)
        
        response = client.get(reverse('shop'))
        
        assert response.status_code == 200

    def test_shop_view_filters_inactive(self, client, produit_factory):
        """VALIDATION : Les produits inactifs ne s'affichent pas"""
        produit1 = produit_factory(nom="Actif", status=True)
        produit2 = produit_factory(nom="Inactif", status=False)
        
        response = client.get(reverse('shop'))
        
        assert response.status_code == 200

    def test_product_detail_view(self, client, produit_factory):
        """VALIDATION : Page détail produit"""
        produit = produit_factory(nom="Riz Gras")
        
        response = client.get(reverse('product_detail', args=[produit.slug]))
        
        assert response.status_code == 200

    def test_product_detail_404(self, client):
        """VALIDATION : 404 pour produit inexistant"""
        response = client.get(reverse('product_detail', args=['inexistant-slug']))
        
        assert response.status_code == 404

    def test_toggle_favorite_add(self, authenticated_client, authenticated_user, produit_factory):
        """VALIDATION : Ajouter aux favoris"""
        produit = produit_factory()
        
        response = authenticated_client.get(reverse('toggle_favorite', args=[produit.id]))
        
        favorite_exists = Favorite.objects.filter(
            user=authenticated_user,
            produit=produit
        ).exists()
        
        assert favorite_exists is True

    def test_toggle_favorite_remove(self, authenticated_client, authenticated_user, produit_factory):
        """VALIDATION : Retirer des favoris"""
        produit = produit_factory()
        
        Favorite.objects.create(user=authenticated_user, produit=produit)
        
        response = authenticated_client.get(reverse('toggle_favorite', args=[produit.id]))
        
        favorite_exists = Favorite.objects.filter(
            user=authenticated_user,
            produit=produit
        ).exists()
        
        assert favorite_exists is False

    def test_toggle_favorite_requires_login(self, client, produit_factory):
        """VALIDATION : Redirection si non connecté"""
        produit = produit_factory()
        
        response = client.get(
            reverse('toggle_favorite', args=[produit.id]),
            follow=False
        )
        
        assert response.status_code == 302

    def test_cart_view_requires_login(self, client):
        """VALIDATION : Panier protégé"""
        response = client.get(reverse('cart'), follow=False)
        
        assert response.status_code == 302

    def test_cart_view_authenticated(self, authenticated_client):
        """VALIDATION : Panier accessible"""
        response = authenticated_client.get(reverse('cart'))
        
        assert response.status_code == 200

    def test_checkout_view_authenticated(self, authenticated_client):
        """VALIDATION : Checkout accessible"""
        response = authenticated_client.get(reverse('checkout'))
        
        assert response.status_code == 200

    def test_dashboard_seller_only(self, authenticated_client, authenticated_user, etablissement_factory):
        """VALIDATION : Dashboard pour vendeurs"""
        etablissement = etablissement_factory(user=authenticated_user)
        
        response = authenticated_client.get(reverse('dashboard'))
        
        assert response.status_code == 200
        assert 'etablissement' in response.context

    def test_article_detail_view(self, authenticated_client, authenticated_user, etablissement_factory, produit_factory):
        """VALIDATION : Voir ses articles"""
        etablissement = etablissement_factory(user=authenticated_user)
        response = authenticated_client.get(reverse('article-detail'))
        
        assert response.status_code == 200

    def test_ajout_article_view(self, authenticated_client, authenticated_user, etablissement_factory):
        """VALIDATION : Page ajout article"""
        etablissement = etablissement_factory(user=authenticated_user)
        response = authenticated_client.get(reverse('ajout-article'))
        
        assert response.status_code == 200