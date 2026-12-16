"""Inject UPDATE failures in a test Lab server started from the source root."""
import sys, sqlite3
sys.path.insert(0, __import__("os").getcwd())
from http.server import ThreadingHTTPServer
from simulator.lab.server import Handler, Lab
class FaultyDb:
    def __init__(self, db): self.db = db
    def execute(self, sql, *a):
        return self.db.execute("SELECT 1") if sql.startswith("UPDATE tep") else self.db.execute(sql, *a)
    def __getattr__(self, n): return getattr(self.db, n)
lab = Lab(sys.argv[2])
lab.store.db = FaultyDb(lab.store.db)
ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), type("H", (Handler,), {"lab": lab})).serve_forever()
