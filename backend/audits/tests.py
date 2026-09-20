from django.test import TestCase
from audits.models import Audit, CrawledPage, Link
from websites.models import Website
from accounts.models import User
from audits.crawler import parse_html

class LinkAnchorLengthRegressionTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="testuser@example.com", password="password123")
        self.website = Website.objects.create(owner=self.user, domain="https://example.com")
        self.audit = Audit.objects.create(website=self.website)
        self.page = CrawledPage.objects.create(
            audit=self.audit,
            url="https://example.com",
            status_code=200,
            title="Test Page",
            h1="Test H1",
            word_count=50,
            load_time=0.5,
            canonical_tag_check="https://example.com"
        )

    def test_link_supports_anchor_text_longer_than_255_chars(self):
        long_anchor = "A" * 500
        link = Link.objects.create(
            page=self.page,
            target_url="https://example.com/long-anchor",
            anchor_text=long_anchor,
            rel="nofollow",
            is_internal=True
        )
        link.refresh_from_db()
        self.assertEqual(link.anchor_text, long_anchor)

    def test_parse_html_handles_long_anchor_and_tags_safely(self):
        long_anchor_text = "Click this link now: " + ("word " * 100) # > 500 chars
        html = f"""
        <html>
            <head><title>{'T' * 300}</title></head>
            <body>
                <h1>{'H' * 300}</h1>
                <a href="/target" rel="{'noopener ' * 50}">{long_anchor_text}</a>
            </body>
        </html>
        """
        parsed = parse_html(html, "https://example.com", "test")
        self.assertLessEqual(len(parsed["title"]), 255)
        self.assertLessEqual(len(parsed["h1"]), 255)
        self.assertGreater(len(parsed["all_links"]), 0)
        first_link = parsed["all_links"][0]
        self.assertLessEqual(len(first_link["rel"]), 255)
        # Should be able to create link in DB without error
        link = Link.objects.create(page=self.page, **first_link)
        self.assertIsNotNone(link.id)
