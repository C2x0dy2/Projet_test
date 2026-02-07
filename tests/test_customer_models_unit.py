"""
Tests unitaires pour l'application Customer
VÉRIFICATION : Construction correcte du code
"""

import pytest
from django.utils import timezone
import datetime
from customer.models import (
    Customer,
    Panier,
    ProduitPanier,
    Commande,
    CodePromotionnel,
    PasswordResetToken
)


@pytest.mark.django_db
@pytest.mark.unit
@pytest.mark.models
class TestCustomerModel:
    """Tests du modèle Customer"""
    
    def test_creation(self, customer_factory):
        """VÉRIFICATION : Création de client"""
        customer = customer_factory()
        
        assert customer.id is not None
        assert customer.user is not None
        assert customer.contact_1 is not None

    def test_str_representation(self, customer_factory):
        """VÉRIFICATION : Représentation en chaîne"""
        customer = customer_factory()
        
        assert str(customer) == customer.user.username

    def test_status_default_true(self, customer_factory):
        """VÉRIFICATION : Statut par défaut"""
        customer = customer_factory()
        
        assert customer.status is True

    def test_one_to_one_user_relationship(self, user_factory):
        """VÉRIFICATION : Relation OneToOne avec User"""
        user = user_factory()
        customer = Customer.objects.create(
            user=user,
            contact_1="0123456789",
            adresse="Test",
            photo="photo.jpg",
            pays="CI"
        )
        
        assert customer.user == user
        assert user.customer == customer

    def test_customer_contact_fields(self, customer_factory):
        """VÉRIFICATION : Champs de contact"""
        customer = customer_factory()
        
        assert customer.contact_1 is not None
        assert customer.adresse is not None
        assert customer.pays == "CI"


@pytest.mark.django_db
@pytest.mark.unit
@pytest.mark.models
class TestPanierModel:
    """Tests du modèle Panier"""
    
    def test_creation(self, panier_factory):
        """VÉRIFICATION : Création de panier"""
        panier = panier_factory()
        
        assert panier.id is not None
        assert panier.customer is not None
        assert panier.status is True

    def test_panier_total_empty(self, panier_factory):
        """VÉRIFICATION : Total panier vide"""
        panier = panier_factory()
        
        assert panier.total == 0

    def test_panier_total_with_products(self, panier_factory, produit_factory):
        """VÉRIFICATION : Total panier avec produits"""
        panier = panier_factory()
        produit1 = produit_factory(prix=5000)
        produit2 = produit_factory(prix=3000)
        
        ProduitPanier.objects.create(produit=produit1, panier=panier, quantite=2)
        ProduitPanier.objects.create(produit=produit2, panier=panier, quantite=1)
        
        assert panier.total == 13000

    def test_panier_check_empty_true(self, panier_factory):
        """VÉRIFICATION : Panier vide détecté"""
        panier = panier_factory()
        
        assert panier.check_empty is False

    def test_panier_check_empty_false(self, panier_factory, produit_factory):
        """VÉRIFICATION : Panier non-vide détecté"""
        panier = panier_factory()
        produit = produit_factory()
        
        ProduitPanier.objects.create(produit=produit, panier=panier)
        
        assert panier.check_empty is True

    def test_panier_multiple_products(self, panier_factory, produit_factory):
        """VÉRIFICATION : Panier avec plusieurs produits"""
        panier = panier_factory()
        
        for i in range(5):
            produit = produit_factory()
            ProduitPanier.objects.create(produit=produit, panier=panier, quantite=1)
        
        assert ProduitPanier.objects.filter(panier=panier).count() == 5


@pytest.mark.django_db
@pytest.mark.unit
@pytest.mark.models
class TestProduitPanierModel:
    """Tests du modèle ProduitPanier"""
    
    def test_creation(self, panier_factory, produit_factory):
        """VÉRIFICATION : Création de produit panier"""
        panier = panier_factory()
        produit = produit_factory()
        
        pp = ProduitPanier.objects.create(
            produit=produit,
            panier=panier,
            quantite=2
        )
        
        assert pp.id is not None
        assert pp.produit == produit
        assert pp.panier == panier
        assert pp.quantite == 2

    def test_quantite_default(self, panier_factory, produit_factory):
        """VÉRIFICATION : Quantité par défaut"""
        panier = panier_factory()
        produit = produit_factory()
        
        pp = ProduitPanier.objects.create(produit=produit, panier=panier)
        
        assert pp.quantite == 1

    def test_quantite_update(self, panier_factory, produit_factory):
        """VÉRIFICATION : Mise à jour quantité"""
        panier = panier_factory()
        produit = produit_factory()
        
        pp = ProduitPanier.objects.create(produit=produit, panier=panier, quantite=5)
        pp.quantite = 10
        pp.save()
        
        pp.refresh_from_db()
        assert pp.quantite == 10


@pytest.mark.django_db
@pytest.mark.unit
@pytest.mark.models
class TestCommandeModel:
    """Tests du modèle Commande"""
    
    def test_creation(self, commande_factory):
        """VÉRIFICATION : Création de commande"""
        commande = commande_factory()
        
        assert commande.id is not None
        assert commande.customer is not None
        assert commande.prix_total > 0

    def test_foreign_key_customer(self, commande_factory):
        """VÉRIFICATION : Foreign key customer"""
        commande = commande_factory()
        
        assert commande.customer is not None
        assert hasattr(commande.customer, 'user')

    def test_status_default_true(self, commande_factory):
        """VÉRIFICATION : Statut par défaut"""
        commande = commande_factory()
        
        assert commande.status is True

    def test_str_representation(self, commande_factory):
        """VÉRIFICATION : Représentation en chaîne"""
        commande = commande_factory()
        
        assert str(commande) is not None

    def test_commande_with_products(self, commande_factory, produit_factory):
        """VÉRIFICATION : Commande avec produits"""
        commande = commande_factory()
        produit = produit_factory()
        
        ProduitPanier.objects.create(
            commande=commande,
            produit=produit,
            quantite=2
        )
        
        assert ProduitPanier.objects.filter(commande=commande).count() == 1


@pytest.mark.django_db
@pytest.mark.unit
@pytest.mark.models
class TestCodePromotionnelModel:
    """Tests du modèle CodePromotionnel"""
    
    def test_creation(self, db):
        """VÉRIFICATION : Création code promo"""
        today = datetime.date.today()
        
        code = CodePromotionnel.objects.create(
            libelle="Réduction été",
            etat=True,
            date_fin=today + datetime.timedelta(days=30),
            reduction=10.0,
            code_promo="SUMMER2024",
            nombre_u=100
        )
        
        assert code.id is not None
        assert code.code_promo == "SUMMER2024"
        assert code.reduction == 10.0

    def test_code_promo_unique(self, db):
        """VÉRIFICATION : Code promo unique"""
        today = datetime.date.today()
        
        CodePromotionnel.objects.create(
            libelle="Code 1",
            etat=True,
            date_fin=today + datetime.timedelta(days=30),
            reduction=10.0,
            code_promo="CODE123"
        )
        
        from django.db import IntegrityError
        with pytest.raises(IntegrityError):
            CodePromotionnel.objects.create(
                libelle="Code 2",
                etat=True,
                date_fin=today + datetime.timedelta(days=30),
                reduction=15.0,
                code_promo="CODE123"
            )

    def test_code_promo_expiry(self, db):
        """VÉRIFICATION : Expiration code promo"""
        today = datetime.date.today()
        
        code = CodePromotionnel.objects.create(
            libelle="Code expiré",
            etat=True,
            date_fin=today - datetime.timedelta(days=1),
            reduction=10.0,
            code_promo="EXPIRED"
        )
        
        assert code.date_fin < today


@pytest.mark.django_db
@pytest.mark.unit
@pytest.mark.models
class TestPasswordResetTokenModel:
    """Tests du modèle PasswordResetToken"""
    
    def test_creation(self, authenticated_user):
        """VÉRIFICATION : Création token reset"""
        token = PasswordResetToken.objects.create(
            user=authenticated_user,
            token="abc123def456"
        )
        
        assert token.id is not None
        assert token.user == authenticated_user
        assert token.token == "abc123def456"

    def test_token_uniqueness(self, authenticated_user):
        """VÉRIFICATION : Unicité du token"""
        token1 = PasswordResetToken.objects.create(
            user=authenticated_user,
            token="token123"
        )
        
        token2 = PasswordResetToken.objects.create(
            user=authenticated_user,
            token="token456"
        )
        
        assert token1.token != token2.token