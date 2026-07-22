from telegram_bot.utils.validator import sanitize_input, validate_price
import unittest

class TestSecurity(unittest.TestCase):
    def test_sanitization(self):
        # SQL Injection attempt
        malicious = "Product'; DROP TABLE users; --"
        sanitized = sanitize_input(malicious)
        self.assertNotIn("'", sanitized)
        self.assertNotIn(";", sanitized)
        
        # XSS attempt
        xss = "<script>alert(1)</script>"
        sanitized = sanitize_input(xss)
        self.assertNotIn("<", sanitized)
        self.assertNotIn(">", sanitized)
        
        # Length limit
        long_str = "A" * 1000
        sanitized = sanitize_input(long_str, max_length=100)
        self.assertEqual(len(sanitized), 100)
        
        # Arabic support
        arabic = "هاتف ذكي"
        sanitized = sanitize_input(arabic)
        self.assertEqual(sanitized, arabic)

    def test_price_validation(self):
        self.assertEqual(validate_price("1200"), 1200.0)
        self.assertEqual(validate_price("1200.50"), 1200.50)
        self.assertEqual(validate_price("-100"), None)
        self.assertEqual(validate_price("abc"), None)
        self.assertEqual(validate_price(""), None)

if __name__ == "__main__":
    unittest.main()
