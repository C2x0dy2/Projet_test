"""
Tests unitaires pour l'application Shop
VÉRIFICATION : Construction correcte du code
"""

import pytest
from django.utils import timezone
import datetime
from shop.models import (
    Produit,
    Favorite,
    Etablissement,
    CategorieProduit,
    CategorieEtablissement
)


@pytest.mark.django_db
@pytest.mark.unit
@pytest.mark.models
class TestCategorieEtablissementModel:
    """Tests du modèle CategorieEtablissement"""
    
    def test_creation_with_required_fields(self, category_etablissement_factory):
        """VÉRIFICATION : Création avec champs requis"""
        cat = category_etablissement_factory(nom="Restaurants")
        
        assert cat.id is not None
        assert cat.nom == "Restaurants"
        assert cat.status is True
        assert cat.slug is not None

    def test_slug_auto_generated(self, category_etablissement_factory):
        """VÉRIFICATION : Slug généré automatiquement"""
        nom = "Fast Food"
        cat = category_etablissement_factory(nom=nom)
        
        assert cat.slug is not None
        assert "fast" in cat.slug.lower() or "food" in cat.slug.lower()

    def test_status_default_true(self, category_etablissement_factory):
        """VÉRIFICATION : Statut par défaut à True"""
        cat = category_etablissement_factory()
        
        assert cat.status is True

    def test_str_representation(self, category_etablissement_factory):
        """VÉRIFICATION : Représentation en chaîne"""
        cat = category_etablissement_factory(nom="Boulangerie")
        
        assert str(cat) == "Boulangerie"

    def test_inactive_category(self, category_etablissement_factory):
        """VÉRIFICATION : Catégorie inactive"""
        cat = category_etablissement_factory(status=False)
        
        assert cat.status is False


@pytest.mark.django_db
@pytest.mark.unit
@pytest.mark.models
class TestCategorieProduitModel:
    """Tests du modèle CategorieProduit"""
    
    def test_creation_with_required_fields(self, category_produit_factory):
        """VÉRIFICATION : Création avec champs requis"""
        cat = category_produit_factory(nom="Plats principaux")
        
        assert cat.id is not None
        assert cat.nom == "Plats principaux"
        assert cat.categorie is not None

    def test_str_representation(self, category_produit_factory):
        """VÉRIFICATION : Représentation en chaîne"""
        cat = category_produit_factory(nom="Desserts")
        
        assert str(cat) == "Desserts"

    def test_foreign_key_categorie_etab(self, category_produit_factory):
        """VÉRIFICATION : Relation avec CategorieEtablissement"""
        cat = category_produit_factory()
        
        assert cat.categorie is not None
        assert hasattr(cat.categorie, 'nom')


@pytest.mark.django_db
@pytest.mark.unit
@pytest.mark.models
class TestEtablissementModel:
    """Tests du modèle Etablissement"""
    
    def test_creation_with_required_fields(self, etablissement_factory):
        """VÉRIFICATION : Création d'établissement"""
        etab = etablissement_factory()
        
        assert etab.id is not None
        assert etab.user is not None
        assert etab.nom is not None
        assert etab.categorie is not None

    def test_slug_auto_generated(self, etablissement_factory):
        """VÉRIFICATION : Slug généré automatiquement"""
        etab = etablissement_factory()
        
        assert etab.slug is not None

    def test_code_acces_default(self, etablissement_factory):
        """VÉRIFICATION : Code d'accès par défaut"""
        etab = etablissement_factory()
        
        assert etab.code_acces is not None
        assert etab.code_acces == "12345678@@"

    def test_str_representation(self, etablissement_factory):
        """VÉRIFICATION : Représentation en chaîne"""
        etab = etablissement_factory()
        
        assert str(etab) == etab.nom

    def test_one_to_one_user_relationship(self, user_factory):
        """VÉRIFICATION : Relation OneToOne avec User"""
        user = user_factory()
        etab = Etablissement.objects.create(
            user=user,
            nom="Test Etab",
            description="Test",
            logo="logo.jpg",
            couverture="cover.jpg",
            categorie=CategorieEtablissement.objects.first() or 
                      CategorieEtablissement.objects.create(nom="Test"),
            adresse="123",
            pays="CI",
            contact_1="0123"
        )
        
        assert etab.user == user
        assert user.etablissement == etab

    def test_etablissement_fields(self, etablissement_factory):
        """VÉRIFICATION : Tous les champs requis"""
        etab = etablissement_factory(
            nom_du_responsable="Jean",
            prenoms_duresponsable="Dupont"
        )
        
        assert etab.nom_du_responsable == "Jean"
        assert etab.prenoms_duresponsable == "Dupont"


@pytest.mark.django_db
@pytest.mark.unit
@pytest.mark.models
class TestProduitModel:
    """Tests du modèle Produit"""
    
    def test_creation_with_required_fields(self, produit_factory):
        """VÉRIFICATION : Création de produit"""
        produit = produit_factory(nom="Alloco")
        
        assert produit.id is not None
        assert produit.nom == "Alloco"
        assert produit.status is True
        assert produit.slug is not None

    def test_slug_auto_generated(self, produit_factory):
        """VÉRIFICATION : Slug généré automatiquement"""
        produit = produit_factory(nom="Riz Gras")
        
        assert produit.slug is not None
        assert "riz" in produit.slug.lower()

    def test_check_promotion_active(self, produit_factory):
        """VÉRIFICATION : Promotion active détectée"""
        today = datetime.date.today()
        produit = produit_factory()
        produit.prix_promotionnel = 2000
        produit.date_debut_promo = today - datetime.timedelta(days=1)
        produit.date_fin_promo = today + datetime.timedelta(days=5)
        produit.save()
        
        assert produit.check_promotion is True

    def test_check_promotion_not_started(self, produit_factory):
        """VÉRIFICATION : Promotion pas encore commencée"""
        today = datetime.date.today()
        produit = produit_factory()
        produit.prix_promotionnel = 2000
        produit.date_debut_promo = today + datetime.timedelta(days=1)
        produit.date_fin_promo = today + datetime.timedelta(days=5)
        produit.save()
        
        assert produit.check_promotion is False

    def test_check_promotion_expired(self, produit_factory):
        """VÉRIFICATION : Promotion expirée détectée"""
        today = datetime.date.today()
        produit = produit_factory()
        produit.prix_promotionnel = 2000
        produit.date_debut_promo = today - datetime.timedelta(days=10)
        produit.date_fin_promo = today - datetime.timedelta(days=1)
        produit.save()
        
        assert produit.check_promotion is False

    def test_check_promotion_no_dates(self, produit_factory):
        """VÉRIFICATION : Pas de promotion sans dates"""
        produit = produit_factory()
        
        assert produit.check_promotion is False

    def test_super_deal_flag(self, produit_factory):
        """VÉRIFICATION : Produit super deal"""
        produit = produit_factory(super_deal=True)
        
        assert produit.super_deal is True

    def test_quantite_field(self, produit_factory):
        """VÉRIFICATION : Champ quantité"""
        produit = produit_factory()
        produit.quantite = 100
        produit.save()
        
        assert produit.quantite == 100

    def test_str_representation(self, produit_factory):
        """VÉRIFICATION : Représentation en chaîne"""
        produit = produit_factory(nom="Sauce arachide")
        
        assert str(produit) == "Sauce arachide"

    def test_product_images(self, produit_factory):
        """VÉRIFICATION : Champs images"""
        produit = produit_factory()
        
        assert produit.image is not None
        assert produit.image_2 is not None
        assert produit.image_3 is not None

    def test_product_pricing(self, produit_factory):
        """VÉRIFICATION : Tarification produit"""
        produit = produit_factory(prix=5000, super_deal=False)
        produit.prix_promotionnel = 3500
        produit.save()
        
        assert produit.prix == 5000
        assert produit.prix_promotionnel == 3500


@pytest.mark.django_db
@pytest.mark.unit
@pytest.mark.models
class TestFavoriteModel:
    """Tests du modèle Favorite"""
    
    def test_creation(self, authenticated_user, produit_factory):
        """VÉRIFICATION : Création de favori"""
        produit = produit_factory()
        favorite = Favorite.objects.create(user=authenticated_user, produit=produit)
        
        assert favorite.id is not None
        assert favorite.user == authenticated_user
        assert favorite.produit == produit

    def test_unique_constraint(self, authenticated_user, produit_factory):
        """VÉRIFICATION : Uniqueness user + produit"""
        produit = produit_factory()
        Favorite.objects.create(user=authenticated_user, produit=produit)
        
        from django.db import IntegrityError
        with pytest.raises(IntegrityError):
            Favorite.objects.create(user=authenticated_user, produit=produit)

    def test_timestamp_creation(self, authenticated_user, produit_factory):
        """VÉRIFICATION : Timestamp de création"""
        produit = produit_factory()
        favorite = Favorite.objects.create(user=authenticated_user, produit=produit)
        
        assert favorite.added_at is not None

    def test_multiple_favorites_different_users(self, user_factory, produit_factory):
        """VÉRIFICATION : Plusieurs favoris pour le même produit"""
        user1 = user_factory()
        user2 = user_factory(username='user2')
        produit = produit_factory()
        
        fav1 = Favorite.objects.create(user=user1, produit=produit)
        fav2 = Favorite.objects.create(user=user2, produit=produit)
        
        assert fav1.user == user1
        assert fav2.user == user2
        assert fav1.produit == fav2.produit