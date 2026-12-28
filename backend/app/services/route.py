import heapq
from app.models import Prerequisite, Requirement
from app.services.errors import GraphCycleError


def build_route_order(db, gaps: list[dict]) -> list[dict]:
    gap_ids = {g["skill_id"] for g in gaps}
    if not gap_ids:
        return []

    # priority: из gaps (direct — из Requirement, prerequisite — 1)
    priority = {g["skill_id"]: g.get("priority", 1) for g in gaps}

    # рёбра только среди пробелов
    adj = {sid: [] for sid in gap_ids}
    in_degree = {sid: 0 for sid in gap_ids}
    prereqs = db.query(Prerequisite).filter(
        Prerequisite.source_skill_id.in_(gap_ids),
        Prerequisite.target_skill_id.in_(gap_ids),
    ).all()
    for p in prereqs:
        adj[p.source_skill_id].append(p.target_skill_id)
        in_degree[p.target_skill_id] += 1

    # очередь: (-priority, skill_id) — min-heap, поэтому -priority
    heap = [(-priority.get(sid, 1), sid)
            for sid in gap_ids if in_degree[sid] == 0]
    heapq.heapify(heap)

    steps = []
    while heap:
        _, sid = heapq.heappop(heap)
        steps.append({
            "order": len(steps) + 1,
            "skill_id": sid,
            "material_ids": [],
        })
        for nxt in adj[sid]:
            in_degree[nxt] -= 1
            if in_degree[nxt] == 0:
                heapq.heappush(heap, (-priority.get(nxt, 1), nxt))

    if len(steps) < len(gap_ids):
        # остались узлы с in_degree > 0 → цикл
        cycle = detect_cycle(_build_graph(db, gap_ids))
        raise GraphCycleError(cycle or [])

    return steps


def _build_graph(db, skill_ids: set[int]) -> dict[int, list[int]]:
    """Полный граф предпосылок среди skill_ids (для поиска цикла)."""
    graph = {sid: [] for sid in skill_ids}
    for p in db.query(Prerequisite).filter(
        Prerequisite.source_skill_id.in_(skill_ids),
        Prerequisite.target_skill_id.in_(skill_ids),
    ).all():
        graph[p.source_skill_id].append(p.target_skill_id)
    return graph


def detect_cycle(graph: dict[int, list[int]]) -> list[int] | None:
    """
    DFS с цветами. Возвращает путь цикла [A, B, ..., A] или None.
    """
    WHITE, GRAY, BLACK = 0, 1, 2
    color = {n: WHITE for n in graph}
    parent = {n: None for n in graph}
    cycle: list[int] = []

    def dfs(u: int) -> bool:
        color[u] = GRAY
        for v in graph.get(u, []):
            if color[v] == WHITE:
                parent[v] = u
                if dfs(v):
                    return True
            elif color[v] == GRAY:
                # цикл: v -> ... -> u -> v
                cycle.append(v)
                cur = u
                while cur != v and cur is not None:
                    cycle.append(cur)
                    cur = parent[cur]
                cycle.append(v)
                cycle.reverse()
                return True
        color[u] = BLACK
        return False

    for n in graph:
        if color[n] == WHITE:
            if dfs(n):
                return cycle
    return None