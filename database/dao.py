from database.DB_connect import DBConnect
from model.user import User

class Dao:
    def __init__(self):
        pass

    @staticmethod
    def read_all_users():
        print("Executing read from database using SQL query")

        results = []
        cnx = DBConnect.get_connection()

        if cnx is None:
            print("Connection failed")
            return None

        cursor = cnx.cursor(dictionary=True)

        query = """ SELECT * FROM Users """

        cursor.execute(query)

        for row in cursor:
            user = User(
                row["user_id"],
                row["votes_funny"],
                row["votes_useful"],
                row["votes_cool"],
                row["name"],
                row["average_stars"],
                row["review_count"]
            )

            results.append(user)

        cursor.close()
        cnx.close()

        return results

    @staticmethod
    def read_users_with_min_businesses(min_businesses, users_dictionary):
        """Gli utenti che hanno recensito almeno min_businesses business distinti: sono i nodi del grafo"""
        results = []
        cnx = DBConnect.get_connection()

        if cnx is None:
            print("Connection failed")
            return None

        cursor = cnx.cursor(dictionary=True)

        query = """ SELECT r.user_id
                    FROM Reviews r
                    GROUP BY r.user_id
                    HAVING COUNT(DISTINCT r.business_id) >= %s """

        cursor.execute(query, (min_businesses,))

        for row in cursor:
            results.append(users_dictionary[row["user_id"]])

        cursor.close()
        cnx.close()

        return results

    @staticmethod
    def read_edges(users_dictionary):
        """Per ogni coppia di utenti con business in comune, il numero di business recensiti da entrambi"""
        results = []
        cnx = DBConnect.get_connection()

        if cnx is None:
            print("Connection failed")
            return None

        cursor = cnx.cursor(dictionary=True)

        query = """ SELECT r1.user_id AS user1, r2.user_id AS user2, COUNT(DISTINCT r1.business_id) AS n_common
                    FROM Reviews r1, Reviews r2
                    WHERE r1.business_id = r2.business_id
                    AND r1.user_id < r2.user_id
                    GROUP BY r1.user_id, r2.user_id """

        cursor.execute(query)

        for row in cursor:
            results.append((users_dictionary[row["user1"]], users_dictionary[row["user2"]], row["n_common"]))

        cursor.close()
        cnx.close()

        return results

    # ---------------------------------------------------------------------------
    # VARIANTE CON QUERY SEMPLICE (facoltativa): una riga per ogni coppia (utente, business),
    # i business in comune si calcolano in Python con l'intersezione di insiemi.
    # Per usarla: decommentare questo metodo e il build_graph alternativo in model/model.py,
    # e commentare read_edges e il build_graph attuale.
    # ---------------------------------------------------------------------------
    # @staticmethod
    # def read_businesses_of_users():
    #     cnx = DBConnect.get_connection()
    #     cursor = cnx.cursor(dictionary=True)
    #     cursor.execute("SELECT DISTINCT user_id, business_id FROM Reviews")
    #     business_of = {}   # utente -> insieme di business recensiti
    #     for row in cursor:
    #         uid = row["user_id"]
    #         if uid not in business_of:
    #             business_of[uid] = set()
    #         business_of[uid].add(row["business_id"])
    #     cursor.close()
    #     cnx.close()
    #     return business_of
