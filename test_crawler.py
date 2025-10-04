import unittest
from crawler import clean_url

class TestCrawler(unittest.TestCase):

    def test_clean_url(self):
        self.assertEqual(clean_url("http://example.com/a//b/"), "http://example.com/a/b/")
        self.assertEqual(clean_url("http://example.com/a/b?param=1"), "http://example.com/a/b")
        self.assertEqual(clean_url("http://example.com/a/b#fragment"), "http://example.com/a/b")
        self.assertEqual(clean_url("https://www.example.com/path%20with%20spaces"), "https://www.example.com/path%2520with%2520spaces")
        self.assertEqual(clean_url("https://www.footer.com.tw//product-detail/T92MBLACK"), "https://www.footer.com.tw/product-detail/T92MBLACK")
        self.assertEqual(clean_url("https://www.footer.com.tw/activities1/ PPGGIFT2508/"), "https://www.footer.com.tw/activities1/%20PPGGIFT2508/")

if __name__ == '__main__':
    unittest.main()