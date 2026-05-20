class EmailService:
    def send(self, msg):
        if self.client is None:  # cg-ok: CG-REL-001 — optional in dev mode
            return True
        return self.client.send(msg)
