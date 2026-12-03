from src.core.dynamic_array import DynamicArray
from src.core.queue import Queue


class _Edge:
    def __init__(self, target, weight):
        self.target = target
        self.weight = weight


class _Vertex:
    def __init__(self, name):
        self.name = name
        self.edges = DynamicArray()


class _TagBucket:
    def __init__(self, tag):
        self.tag = tag
        self.munis = DynamicArray()


class MunicipalityGraph:
    """Grafo no dirigido ponderado entre municipios conectados por prefijo postal compartido."""

    def __init__(self):
        self.vertices = DynamicArray()

    def _find_vertex(self, name):
        for i in range(len(self.vertices)):
            if self.vertices[i].name == name:
                return self.vertices[i]
        return None

    def _get_or_create_vertex(self, name):
        existing = self._find_vertex(name)
        if existing is not None:
            return existing
        v = _Vertex(name)
        self.vertices.append(v)
        return v

    def add_edge(self, u_name, v_name, weight=1.0):
        if not u_name or not v_name or u_name == v_name:
            return
        u = self._get_or_create_vertex(u_name)
        v = self._get_or_create_vertex(v_name)

        for i in range(len(u.edges)):
            if u.edges[i].target == v_name:
                return

        u.edges.append(_Edge(v_name, weight))
        v.edges.append(_Edge(u_name, weight))

    def build_from_records(self, records):
        """Agrupa municipios por estado y prefijo de 3 dígitos de CP para conectarlos."""
        buckets = DynamicArray()

        for i in range(len(records)):
            r = records[i]
            cp_clean = "".join(ch for ch in str(r.cp) if ch.isdigit())
            muni_clean = " ".join(str(r.municipio).strip().split())
            edo_clean = " ".join(str(r.estado).strip().split())

            if len(cp_clean) < 3 or not muni_clean:
                continue

            tag = f"{edo_clean}|{cp_clean[:3]}"
            muni_label = f"{muni_clean} ({edo_clean})" if edo_clean else muni_clean

            target_bucket = None
            for b_idx in range(len(buckets)):
                if buckets[b_idx].tag == tag:
                    target_bucket = buckets[b_idx]
                    break

            if target_bucket is None:
                target_bucket = _TagBucket(tag)
                buckets.append(target_bucket)

            already_in_bucket = False
            for m_idx in range(len(target_bucket.munis)):
                if target_bucket.munis[m_idx] == muni_label:
                    already_in_bucket = True
                    break

            if not already_in_bucket:
                target_bucket.munis.append(muni_label)

        for b_idx in range(len(buckets)):
            munis = buckets[b_idx].munis
            m_count = len(munis)
            for i in range(m_count):
                for j in range(i + 1, m_count):
                    self.add_edge(munis[i], munis[j], weight=1.0)

    def bfs_within_hops(self, start_name, max_hops):
        """Devuelve DynamicArray de (municipio, hops) alcanzables en 1..max_hops."""
        result = DynamicArray()
        if max_hops is None or max_hops <= 0 or self._find_vertex(start_name) is None:
            return result

        visited = DynamicArray()
        visited.append(start_name)
        q = Queue()
        q.enqueue((start_name, 0))

        while not q.is_empty():
            curr_name, hops = q.dequeue()
            if hops > 0:
                result.append((curr_name, hops))
            if hops >= max_hops:
                continue

            v = self._find_vertex(curr_name)
            if v is None:
                continue

            for i in range(len(v.edges)):
                nxt = v.edges[i].target
                seen = False
                for k in range(len(visited)):
                    if visited[k] == nxt:
                        seen = True
                        break
                if not seen:
                    visited.append(nxt)
                    q.enqueue((nxt, hops + 1))

        return result

    def shortest_path(self, start_name, goal_name):
        """Devuelve (distancia_total, DynamicArray de ruta)."""
        n = len(self.vertices)
        if n == 0 or self._find_vertex(start_name) is None or self._find_vertex(goal_name) is None:
            return float("inf"), DynamicArray()

        if start_name == goal_name:
            single = DynamicArray()
            single.append(start_name)
            return 0.0, single

        names = DynamicArray()
        dist = DynamicArray()
        prev = DynamicArray()
        done = DynamicArray()

        start_idx = -1
        goal_idx = -1
        for i in range(n):
            vname = self.vertices[i].name
            names.append(vname)
            dist.append(0.0 if vname == start_name else float("inf"))
            prev.append(-1)
            done.append(False)
            if vname == start_name:
                start_idx = i
            if vname == goal_name:
                goal_idx = i

        for _ in range(n):
            u = -1
            best = float("inf")
            for i in range(n):
                if not done[i] and dist[i] < best:
                    best = dist[i]
                    u = i
            if u == -1 or u == goal_idx:
                break
            done[u] = True

            u_vertex = self.vertices[u]
            for e_idx in range(len(u_vertex.edges)):
                edge = u_vertex.edges[e_idx]
                v_idx = -1
                for idx_search in range(n):
                    if names[idx_search] == edge.target:
                        v_idx = idx_search
                        break
                if v_idx != -1 and not done[v_idx]:
                    alt = dist[u] + edge.weight
                    if alt < dist[v_idx]:
                        dist[v_idx] = alt
                        prev[v_idx] = u

        if dist[goal_idx] == float("inf"):
            return float("inf"), DynamicArray()

        rev_path = DynamicArray()
        curr = goal_idx
        while curr != -1:
            rev_path.append(names[curr])
            curr = prev[curr]

        path = DynamicArray()
        for i in range(len(rev_path) - 1, -1, -1):
            path.append(rev_path[i])

        return dist[goal_idx], path 