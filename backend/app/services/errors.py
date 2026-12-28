class GraphCycleError(Exception):
    """Цикл в графе предпосылок (409 GRAPH_CYCLE)."""
    def __init__(self, cycle: list[int]):
        self.cycle = cycle
        super().__init__(f"Graph cycle detected: {cycle}")


class NotFoundError(Exception):
    """Объект не найден (404)."""
    def __init__(self, message: str):
        self.message = message
        super().__init__(message)