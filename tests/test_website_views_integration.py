"""
Tests pour l'application Website
VALIDATION : Comportement réel utilisateur
"""

import pytest
from django.urls import reverse
from django.test import Client

@pytest.mark.django_db
@pytest.mark.integration
class TestWebsiteViews:
    """Tests pour les vues du site website"""

    @pytest.mark.integration
    def test_about_page_loads(self, client):
        """VALIDATION : Page à propos se charge"""
        response = client.get(reverse('about'))  # ✅ 'about' pas 'about-us'
        assert response.status_code == 200
        assert 'about-us.html' in [t.name for t in response.templates]

    @pytest.mark.integration
    def test_home_page_loads(self, client):
        """VALIDATION : Page d'accueil se charge"""
        response = client.get(reverse('index'))
        assert response.status_code == 200