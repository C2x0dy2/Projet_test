"""
Tests d'intégration pour les views client (profil, commandes)
VALIDATION : Comportement réel utilisateur
"""

import pytest
from django.urls import reverse
from customer.models import Commande, ProduitPanier
from shop.models import Favorite


@pytest.mark.django_db
@pytest.mark.integration
@pytest.mark.views
class TestClientProfileViews:
    """Tests des vues profil client"""
    
    def test_profil_view(self, authenticated_client):
        """VALIDATION : Page profil accessible"""
        response = authenticated_client.get(reverse('profil'))
        
        assert response.status_code == 200

    def test_profil_redirect_not_authenticated(self, client):
        """VALIDATION : Redirection si non connecté"""
        response = client.get(reverse('profil'), follow=False)
        
        assert response.status_code == 302

    def test_commande_view(self, authenticated_client):
        """VALIDATION : Page commandes"""
        response = authenticated_client.get(reverse('commande'))
        
        assert response.status_code == 200

    def test_commande_detail_view(self, authenticated_client, authenticated_customer, produit_factory):
        """VALIDATION : Détail commande"""
        commande = Commande.objects.create(
            customer=authenticated_customer,
            prix_total=10000
        )
        produit = produit_factory()
        ProduitPanier.objects.create(
            commande=commande,
            produit=produit,
            quantite=1
        )
        
        response = authenticated_client.get(
            reverse('commande-detail', args=[commande.id])
        )
        
        assert response.status_code == 200

    def test_parametre_view_get(self, authenticated_client):
        """VALIDATION : Page paramètres (GET)"""
        response = authenticated_client.get(reverse('parametre'))
        
        assert response.status_code == 200

    def test_parametre_view_post(self, authenticated_client):
        """VALIDATION : Mise à jour paramètres"""
        response = authenticated_client.post(
            reverse('parametre'),
            {
                'first_name': 'Jean',
                'last_name': 'Dupont',
                'contact': '0987654321',
                'address': 'New Address',
                'city': ''
            }
        )
        
        authenticated_client._force_login_user.refresh_from_db()
        assert authenticated_client._force_login_user.first_name == 'Jean'

    def test_souhait_view(self, authenticated_client, authenticated_user, produit_factory):
        """VALIDATION : Liste souhaits"""
        produit = produit_factory()
        Favorite.objects.create(user=authenticated_user, produit=produit)
        
        response = authenticated_client.get(reverse('liste-souhait'))
        
        assert response.status_code == 200

    def test_avis_view(self, authenticated_client):
        """VALIDATION : Page avis"""
        response = authenticated_client.get(reverse('avis'))
        
        assert response.status_code == 200

    def test_evaluation_view(self, authenticated_client):
        """VALIDATION : Page évaluation"""
        response = authenticated_client.get(reverse('evaluation'))
        
        assert response.status_code == 200