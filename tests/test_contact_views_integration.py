"""
Tests pour l'application Contact
VALIDATION : Comportement réel utilisateur
"""

import pytest
from django.urls import reverse
import json


@pytest.mark.django_db
@pytest.mark.integration
class TestContactViews:
    """Tests des vues contact"""
    
    def test_contact_page_loads(self, client):
        """VALIDATION : Page contact se charge"""
        response = client.get(reverse('contact'))
        
        assert response.status_code == 200

    def test_post_contact_valid(self, client):
        """VALIDATION : Soumettre contact valide"""
        response = client.post(
            reverse('post_contact'),
            data=json.dumps({
                'nom': 'Jean Dupont',
                'email': 'jean@example.com',
                'sujet': 'Question',
                'messages': 'Mon message'
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = json.loads(response.content)
        assert data['success'] is True

    def test_post_contact_invalid_email(self, client):
        """VALIDATION : Email invalide"""
        response = client.post(
            reverse('post_contact'),
            data=json.dumps({
                'nom': 'Jean',
                'email': 'invalid-email',
                'sujet': 'Question',
                'messages': 'Message'
            }),
            content_type='application/json'
        )
        
        data = json.loads(response.content)
        assert data['success'] is False

    def test_post_newsletter_valid(self, client):
        """VALIDATION : Newsletter valide"""
        response = client.post(
            reverse('post_newsletter'),
            data=json.dumps({
                'email': 'user@example.com'
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = json.loads(response.content)
        assert data['success'] is True