from locust import HttpUser, LoadTestShape, between, task


class Student(HttpUser):
    wait_time = between(0.5, 1.5)

    @task
    def browse(self):
        self.client.get("/")


class Steps(LoadTestShape):
    """Gradually increase the load, then drop it."""
    stages = [(120, 10), (240, 30), (360, 60), (480, 90), (540, 5)]

    def tick(self):
        for end, users in self.stages:
            if self.get_run_time() < end:
                return users, 10
        return None
