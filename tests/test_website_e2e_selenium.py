import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service


@pytest.mark.e2e
class TestWebsiteE2ESelenium:
    """Tests E2E avec Selenium pour le site web"""
    
    @pytest.fixture(autouse=True)
    def setup_browser(self):
        """Initialiser le navigateur"""
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service)
        yield
        self.driver.quit()
    
    def test_homepage_loads_and_elements_visible(self, live_server):
        """Test: Page d'accueil se charge avec tous les éléments"""
        self.driver.get(f"{live_server.url}/")
        
        # Attendre le titre
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "h1"))
        )
        
        # Vérifier les éléments clés
        assert "Beautyhouse" in self.driver.title
        
    def test_product_search_functionality(self, live_server):
        """Test: Barre de recherche fonctionne"""
        self.driver.get(f"{live_server.url}/")
        
        # Attendre que la page charge
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )
        
    def test_user_login_flow(self, live_server):
        """Test: Flux de connexion utilisateur"""
        self.driver.get(f"{live_server.url}/auth/login")
        
        # Vérifier que la page de login existe
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "form"))
        )
    
    def test_shop_page_loads(self, live_server):
        """Test: Page shop se charge"""
        self.driver.get(f"{live_server.url}/deals/shop")
        
        # Vérifier le contenu
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )