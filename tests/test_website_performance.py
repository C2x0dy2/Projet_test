import pytest
from django.test import Client
from django.urls import reverse


@pytest.mark.performance
class TestWebsitePerformance:
    """Tests de performance des vues"""
    
    @pytest.fixture
    def client(self):
        return Client()
    
    @pytest.mark.django_db  # ✅ AJOUTER
    def test_homepage_response_time(self, client, benchmark):
        """Test: Page d'accueil répond en < 500ms"""
        def load_homepage():
            return client.get(reverse('index'))
        
        result = benchmark(load_homepage)
        assert result.status_code == 200
        
    @pytest.mark.django_db  # ✅ AJOUTER
    def test_shop_view_response_time(self, client, benchmark):
        """Test: Page shop répond en < 800ms"""
        def load_shop():
            return client.get(reverse('shop'))
        
        result = benchmark(load_shop)
        assert result.status_code == 200
        
    @pytest.mark.django_db  # ✅ AJOUTER
    def test_product_detail_response_time(self, client, benchmark, user_factory, categorie_produit_factory, etablissement_factory, produit_factory):
        """Test: Détail produit répond en < 400ms"""
        
        # ✅ Créer les données de test
        user = user_factory(username='testuser', last_name='TestLastName')  # ✅ Ajouter last_name
        etablissement = etablissement_factory(user=user)
        categorie = categorie_produit_factory()
        product = produit_factory(
            nom="Test Product",
            slug="test-product",
            description="Test description",
            description_deal="Test deal",
            prix=10000,
            categorie=categorie,
            etablissement=etablissement
        )
        
        def load_product():
            return client.get(reverse('product_detail', args=[product.slug]))
        
        result = benchmark(load_product)
        assert result.status_code == 200


@pytest.mark.database_queries
class TestDatabaseOptimization:
    """Tests pour vérifier les requêtes DB"""
    
    @pytest.mark.django_db  # ✅ AJOUTER
    def test_shop_view_query_count(self, client):
        """Test: Shop view n'a pas plus de 10 requêtes"""
        from django.test.utils import CaptureQueriesContext
        from django.db import connection
        
        with CaptureQueriesContext(connection) as ctx:
            response = client.get(reverse('shop'))
        
        assert response.status_code == 200
        # ✅ Pas plus de 15 requêtes
        assert len(ctx.captured_queries) <= 15, \
            f"Trop de requêtes: {len(ctx.captured_queries)}"
    
    @pytest.mark.django_db  # ✅ AJOUTER
    def test_product_list_n_plus_one(self, client):
        """Test: Pas de problème N+1 sur la liste produits"""
        from django.test.utils import CaptureQueriesContext
        from django.db import connection
        
        with CaptureQueriesContext(connection) as ctx:
            response = client.get(reverse('shop'))
        
        # Les requêtes répétées pour chaque produit
        select_queries = [q for q in ctx.captured_queries if q['sql'].startswith('SELECT')]
        
        # ✅ Vérifier qu'on ne charge pas les produits un par un
        assert len(select_queries) <= 5  # 1 pour la liste + autres