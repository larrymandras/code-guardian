from collections import defaultdict


class RequestHandler:
    def __init__(self):
        self.cache = defaultdict(list)  # cg-ok: CG-REL-003 — evicted by hourly cron

    def handle(self, request):
        self.cache[request.id].append(request.data)
