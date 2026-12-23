from database.dao import Dao
import networkx as nx

class Model:
    def __init__(self):
        self._graph = nx.Graph()
        self._users_list = []
        self._users_dictionary = {}
        self._nodes = []

        self._best_path = []
        self._best_weight = -1

        self.load_all_users()

    def load_all_users(self):
        users = Dao.read_all_users()
        if users is None:  # connessione al database fallita
            users = []
        self._users_list = users
        for u in self._users_list:
            self._users_dictionary[u.user_id] = u

    def build_graph(self, min_businesses):
        """Restituisce il grafo, oppure None se c'è un problema di accesso al database"""
        nodes = Dao.read_users_with_min_businesses(min_businesses, self._users_dictionary)
        edges = Dao.read_edges(self._users_dictionary)
        if nodes is None or edges is None:
            return None

        self._nodes = nodes
        self._graph.clear()
        self._graph.add_nodes_from(self._nodes)

        for (u1, u2, n_common) in edges:
            # La query restituisce le coppie di tutti gli utenti: tengo solo quelle tra i nodi del grafo
            if u1 in self._graph and u2 in self._graph:
                self._graph.add_edge(u1, u2, weight=n_common)
        return self._graph

    # VARIANTE CON QUERY SEMPLICE (facoltativa): al posto di build_graph, con Dao.read_businesses_of_users
    # (vedi database/dao.py). Nodi e archi si calcolano in Python.
    # def build_graph(self, n_bus):
    #     business_of = Dao.read_businesses_of_users()
    #     self._graph.clear()
    #     nodes = []
    #     for user_id in business_of:
    #         if len(business_of[user_id]) >= n_bus:      # business distinti: e' un insieme
    #             nodes.append(self._users_dictionary[user_id])
    #     self._nodes = nodes   # serve al controller per riempire la casella a discesa
    #     self._graph.add_nodes_from(nodes)
    #
    #     for i in range(len(nodes)):
    #         for j in range(i + 1, len(nodes)):
    #             common = business_of[nodes[i].user_id] & business_of[nodes[j].user_id]   # intersezione
    #             if len(common) > 0:
    #                 self._graph.add_edge(nodes[i], nodes[j], weight=len(common))
    #     return self._graph

    def get_users_by_strength(self):
        result = []
        for u in self._graph.nodes:
            strength = 0
            for v in self._graph.neighbors(u):
                strength += self._graph[u][v]["weight"]  # somma dei pesi degli archi incidenti
            # Alternativa con degree (stesso risultato):
            # strength = self._graph.degree(u, weight="weight")
            result.append((u, strength))
        result.sort(key=lambda x: x[1], reverse=True)  # ordine decrescente di strength
        return result

    def find_best_sequence(self, start, length):
        self._best_path = []
        self._best_weight = -1

        self._recursion([start], 0, length)

        return self._best_path, self._best_weight

    def _recursion(self, partial, weight, length):
        # Condizione terminale: la sequenza ha la lunghezza richiesta
        if len(partial) == length:
            if weight > self._best_weight:
                self._best_weight = weight
                self._best_path = list(partial)  # copia: partial continuerà a cambiare
            return

        # Altrimenti provo ad aggiungere ogni vicino dell'ultimo utente che non è già nella sequenza
        last = partial[-1]
        for v in self._graph.neighbors(last):
            if v not in partial:
                partial.append(v)
                self._recursion(partial, weight + self._graph[last][v]["weight"], length)
                partial.pop()  # backtracking
