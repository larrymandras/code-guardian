class EmailService:
    def __init__(self, client=None):
        self.client = client

    def send(self, msg):
        if self.client is None:
            raise RuntimeError("Email client not configured")
        return self.client.send(msg)
