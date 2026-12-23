from model.model import Model
from UI.view import View
import flet as ft

class Controller:
    def __init__(self, view : View, model : Model):
        self._view = view
        self._model = model

    def handler_crea_grafo(self, e):
        # n_bus: intero maggiore di 0
        try:
            n_bus = int(self._view._txt_nBus.value)
        except ValueError:
            self._view.show_alert("Inserire un numero intero per il numero minimo di business")
            return
        if n_bus <= 0:
            self._view.show_alert("Il numero minimo di business deve essere maggiore di 0")
            return

        graph = self._model.build_graph(n_bus)
        if graph is None:
            self._view.show_alert("Errore di accesso al database")
            return

        self._view._lst_result.controls.clear()
        self._view._lst_result.controls.append(
            ft.Text(f"Grafo creato: {graph.number_of_nodes()} nodi (utenti), {graph.number_of_edges()} archi")
        )

        # Riempio la casella a discesa (prima la svuoto, altrimenti ad ogni click si aggiungono duplicati)
        self._view._ddUtente.options.clear()
        self._view._ddUtente.value = None
        for u in self._model._nodes:
            self._view._ddUtente.options.append(ft.dropdown.Option(key=u.user_id, text=str(u)))

        # Abilito i controlli
        self._view._btnUtentiConnessi.disabled = False
        self._view._ddUtente.disabled = False
        self._view._txtL.disabled = False
        self._view._btnSequenza.disabled = False

        self._view.update_page()

    def handler_utenti_connessi(self, e):
        self._view._lst_result.controls.clear()
        self._view._lst_result.controls.append(ft.Text("Utenti in ordine decrescente di strength:"))
        i = 1
        for (u, strength) in self._model.get_users_by_strength():
            self._view._lst_result.controls.append(ft.Text(f"{i}) {u} - strength: {strength}"))
            i += 1
        self._view.update_page()

    def handler_cerca_sequenza(self, e):
        user_id = self._view._ddUtente.value
        if not user_id:
            self._view.show_alert("Selezionare un utente iniziale")
            return

        # L: intero tra 2 e il numero di nodi del grafo
        try:
            length = int(self._view._txtL.value)
        except ValueError:
            self._view.show_alert("Inserire un numero intero per la lunghezza della sequenza")
            return
        n_nodes = self._model._graph.number_of_nodes()
        if length < 2 or length > n_nodes:
            self._view.show_alert(f"La lunghezza deve essere compresa tra 2 e {n_nodes}")
            return

        start = self._model._users_dictionary[user_id]
        path, score = self._model.find_best_sequence(start, length)

        self._view._lst_result.controls.clear()
        if len(path) == 0:
            self._view.show_alert(f"Nessuna sequenza di {length} utenti partendo da {start}")
            self._view.update_page()
            return

        self._view._lst_result.controls.append(ft.Text(f"Sequenza di {length} utenti partendo da {start}:"))
        i = 1
        for u in path:
            self._view._lst_result.controls.append(ft.Text(f"{i}) {u}"))
            i += 1
        self._view._lst_result.controls.append(ft.Text(f"Punteggio: {score}"))
        self._view.update_page()
