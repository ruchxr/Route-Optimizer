import osmnx as ox
import networkx as nx
from shapely.geometry import LineString
import math, random

class RouteOptimizer:
    def __init__(self, cache_graphs = True):
        self.cache_graphs = cache_graphs
        self.graph_cache = {}
        
    def _get_graph(self, lat, lon, dist_m=3000, mode='running'):
        net_type = 'walk' if mode == 'running' else 'bike'
        key = (round(lat, 4), round(lon, 4), net_type)
        
        if self.cache_graphs and key in self.graph_cache:
            return self.graph_cache[key]
        
        G = ox.graph_from_point((lat, lon), dist_m, network_type=net_type)
        
        if self.cache_graphs:
            self.graph_cache[key] = G
        
        return G
    
    def _node_for_point(self, G, point):
        lat, lon = point
        return ox.distance.nearest_nodes(G, lat, lon)
    
    def _path_length(self, path, G):
        length = 0
        for i in range(len(path)-1):
            data = G.get_edge_data(path[i], path[i+1])
            edge = next(iter(data.values()))
            length += edge.get('length', 0)
        return length
    
    def _score_route(self, path, G, target_m):
        length = self._path_length(path, G)
        dist_penalty = abs(length - target_m) / target_m
        
        traffic = random.uniform(0, 1)
        pavement = random.uniform(0, 1)
        
        score = (0.6 * dist_penalty + 0.25 * traffic + 0.15 * pavement) * 100
        
        return score, {"length_m": length, "dist_pen": dist_penalty, "traffic": traffic, "pavement": pavement}
    
    def _path_to_geojson(self, path, G):
        coords = [(G.nodes[n]['y'], G.nodes[n]['x']) for n in path]
        return {"type": "LineString", "coordinates": coords}
    
    def find_routes(self, start, distance_km, mode='round_trip'):
        target_m = distance_km * 1000
        
        G = self._get_graph(start[0], start[1], dist_m=int(target_m * 1.5), mode='running')
        
        start_node = self._node_for_point(G, start)
        
        candidates = []
        
        if mode == 'one_way':
            lengths = nx.single_source_dijkstra_path_length(G, start_node, cutoff=target_m * 1.5, weight='length')
            
            for node, dist in lengths.items():
                if abs(dist - target_m) < target_m * 0.3:
                    try:
                        path = nx.shortest_path(G, start_node, node, weight='length')
                        candidates.append(path)
                    except Exception:
                        continue
        
        else:
            lengths = nx.single_source_dijkstra_path_length(G, start_node, cutoff=target_m/2, weight='length')
            
            for node, dist in lengths.items():
                if abs(dist - target_m/2) < target_m * 0.2:
                    try:
                        out_path = nx.shortest_path(G, start_node, node, weight='length')
                        back_path = list(reversed(out_path))
                        path = out_path + back_path[1:]
                        candidates.append(path)
                    except Exception:
                        continue
                    
        if not candidates:
            return []
        
        scored = []
        for p in candidates:
            score, meta = self._score_route(p, G, target_m=target_m)
            scored.append({"score": score, "meta": meta, "geojson": self._path_to_geojson(p, G)})
            
        return sorted(scored, key=lambda x: x["score"])[:3]