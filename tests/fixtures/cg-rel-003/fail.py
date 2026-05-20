from collections import defaultdict


class RequestHandler:
    def __init__(self):
        self.cache = defaultdict(list)

    def handle(self, request):
        self.cache[request.id].append(request.data)
