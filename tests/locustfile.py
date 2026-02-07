from locust import HttpUser, task, between


class WebsiteUser(HttpUser):
    """Simule un utilisateur normal du site"""
    wait_time = between(1, 3)  # Attendre 1-3 secondes entre actions
    
    @task(3)
    def index(self):
        """Page d'accueil (3x plus souvent)"""
        self.client.get("/")
    
    @task(2)
    def shop(self):
        """Page shop (2x)"""
        self.client.get("/deals/shop")
    
    @task(1)
    def about(self):
        """Page about"""
        self.client.get("/a-propos/")


class AdminUser(HttpUser):
    """Simule un utilisateur admin"""
    wait_time = between(2, 5)
    
    @task
    def dashboard(self):
        """Accéder au dashboard"""
        self.client.get("/shop/dashboard/")