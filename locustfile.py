from locust import HttpUser, task

class WebsiteUser(HttpUser):
    host = "http://localhost:8000"  # Adjust if your Django server runs on a different port

    @task
    def index(self):
        self.client.get("/")

    @task
    def api_status(self):
        self.client.get("/api/status/")  # Assuming there's an API endpoint
