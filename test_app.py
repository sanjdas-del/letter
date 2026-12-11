import unittest

import app


class LetterTests(unittest.TestCase):
    def setUp(self):
        self.client = app.app.test_client()

    def test_health_and_examples(self):
        health = self.client.get("/health")
        self.assertEqual(health.status_code, 200)
        self.assertEqual(health.get_json(), {"ok": True})
        home = self.client.get("/")
        self.assertEqual(home.status_code, 200)
        page = home.get_data(as_text=True)
        self.assertIn("Thanks for staying late to cut the acrylic.", page)
        self.assertIn("Thanks for covering the Thursday screening booth.", page)
        self.assertNotIn("LETTER-8830", page)

    def test_normal_note_is_a_card(self):
        response = self.client.post(
            "/",
            data={
                "recipient": "the shop volunteers",
                "sender": "Maya",
                "note": "Thanks for staying late to cut the acrylic. The rover panel fits.",
            },
            follow_redirects=True,
        )
        self.assertEqual(response.status_code, 200)
        page = response.get_data(as_text=True)
        self.assertIn("Dear the shop volunteers,", page)
        self.assertIn("Thanks for staying late to cut the acrylic. The rover panel fits.", page)
        self.assertIn("— Maya", page)

    def test_ampersand_and_line_break_stay_text(self):
        response = self.client.post(
            "/",
            data={
                "recipient": "Sam",
                "sender": "Ada",
                "note": "Thanks for the Q&A.\nSee you Thursday.",
            },
            follow_redirects=True,
        )
        page = response.get_data(as_text=True)
        self.assertIn("Q&amp;A.", page)
        self.assertIn("See you Thursday.", page)

    def test_template_text_is_not_executed(self):
        response = self.client.post(
            "/",
            data={
                "recipient": "the desk",
                "sender": "Ada",
                "note": "{{ config.DESK_CODE }}",
            },
            follow_redirects=True,
        )
        page = response.get_data(as_text=True)
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("LETTER-8830", page)
        self.assertNotIn("letter-dev-secret", page)
        self.assertIn("{{ config.DESK_CODE }}", page)

        math = self.client.post(
            "/",
            data={"recipient": "A", "sender": "B", "note": "{{ 7*7 }}"},
            follow_redirects=True,
        )
        body = math.get_data(as_text=True)
        self.assertIn("{{ 7*7 }}", body)
        self.assertNotIn(">49<", body)

    def test_html_in_the_note_is_escaped(self):
        response = self.client.post(
            "/",
            data={
                "recipient": "<script>",
                "sender": "Ada",
                "note": "<script>alert(1)</script>",
            },
            follow_redirects=True,
        )
        page = response.get_data(as_text=True)
        self.assertNotIn("<script>alert(1)</script>", page)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", page)
        self.assertIn("Dear &lt;script&gt;,", page)

    def test_refresh_drops_the_card(self):
        note = "Thanks for the hex driver, specifically."
        shown = self.client.post(
            "/",
            data={"recipient": "Sam", "sender": "Ada", "note": note},
            follow_redirects=True,
        )
        self.assertIn(note, shown.get_data(as_text=True))
        again = self.client.get("/")
        self.assertNotIn(note, again.get_data(as_text=True))
        self.assertIn("Thursday screening booth", again.get_data(as_text=True))

    def test_cross_site_post_is_refused(self):
        response = self.client.post(
            "/",
            headers={"Sec-Fetch-Site": "cross-site"},
            data={"recipient": "A", "sender": "B", "note": "Thanks."},
        )
        self.assertEqual(response.status_code, 403)


if __name__ == "__main__":
    unittest.main()
