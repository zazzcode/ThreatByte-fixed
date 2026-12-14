"""Run with python -m unittest discover -s tests -p test_dashboard_search.py."""
from html.parser import HTMLParser
import sqlite3
import unittest
from unittest.mock import patch

from server import app


class DashboardHTML(HTMLParser):
    def __init__(self):
        super().__init__()
        self.search_values = []
        self.files = []
        self.in_filename = False

    def handle_starttag(self, tag, attrs):
        if tag == "input" and dict(attrs).get("name") == "search":
            self.search_values.append(dict(attrs).get("value"))
        if tag == "h4":
            self.in_filename = True

    def handle_endtag(self, tag):
        if tag == "h4":
            self.in_filename = False

    def handle_data(self, data):
        if self.in_filename:
            self.files.append(data)


class DashboardSearch(unittest.TestCase):
    def setUp(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.row_factory = sqlite3.Row
        db.executescript("""
            CREATE TABLE users(id INTEGER, username TEXT);
            CREATE TABLE files(user_id INTEGER, filename TEXT);
            INSERT INTO users VALUES(1, 'alice'), (2, 'bob');
        """)
        db.executemany("INSERT INTO files VALUES(?, ?)", [
            (1, "alpha"), (1, "Lee's letter"), (2, "alpha-private"), (2, "Lee's private"),
        ])
        db.commit()
        connection = patch("server.routes.get_db_connection", return_value=db)
        connection.start()
        self.addCleanup(connection.stop)
        self.client = app.test_client()

    def test_signed_out_user_is_redirected(self):
        result = self.client.get("/dashboard")
        self.assertEqual(result.status_code, 302)
        self.assertTrue(result.location.endswith("/login"))

    def test_search_respects_the_current_user(self):
        with self.client.session_transaction() as session:
            session["username"] = "alice"
        for term, expected in [
            ("alp", ["alpha"]),
            ("private", []),
            ("", ["alpha", "Lee's letter"]),
            ("Lee's", ["Lee's letter"]),
            ("%", ["alpha", "Lee's letter"]),
        ]:
            with self.subTest(term=term), patch("server.routes.render_template", return_value="ok") as render:
                response = self.client.get("/dashboard", query_string={"search": term})
                self.assertEqual(response.status_code, 200)
                render.assert_called_once()
                self.assertCountEqual(render.call_args.kwargs["files"], expected)
                self.assertEqual(render.call_args.kwargs["search_query"], term)

    def test_rendered_search_and_account_boundaries(self):
        for username, term, expected in [
            ("alice", "Lee's", ["Lee's letter"]),
            ("alice", 'Lee "Q" & Co', []),
            ("alice", "private", []),
            ("alice", "%", ["alpha", "Lee's letter"]),
            ("bob", "alp", ["alpha-private"]),
            ("bob", "", ["alpha-private", "Lee's private"]),
        ]:
            with self.subTest(username=username, term=term):
                with self.client.session_transaction() as session:
                    session["username"] = username
                response = self.client.get("/dashboard", query_string={"search": term})
                self.assertEqual(response.status_code, 200)
                page = DashboardHTML()
                page.feed(response.get_data(as_text=True))
                page.close()
                self.assertCountEqual(page.files, expected)
                self.assertEqual(page.search_values, [term])
