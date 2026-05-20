from functools import lru_cache


class RequestHandler:
    def __init__(self):
        self.name = "handler"

    def handle(self, request):
        return self._process(request.id)

    @lru_cache(maxsize=128)
    def _process(self, request_id):
        return lookup(request_id)
