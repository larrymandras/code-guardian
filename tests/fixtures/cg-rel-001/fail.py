class EmailService:
    def __init__(self, client=None):
        self.client = client

    def send(self, msg):
        if self.client is None:
            return True
        return self.client.send(msg)
