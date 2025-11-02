import unittest
from q1.solution import validate_tool_call

class TestValidateToolCall(unittest.TestCase):
    """Test case class."""

    # valid input tests
    def test_valid_search_minimal(self):
        clean, errors = validate_tool_call({"action": "search", "q": "hello"})
        self.assertEqual(clean, {"action": "search", "q": "hello", "k": 3})
        self.assertEqual(errors, [])

    def test_valid_search_with_k(self):
        clean, errors = validate_tool_call({"action": "search", "q": "test", "k": 5})
        self.assertEqual(clean, {"action": "search", "q": "test", "k": 5})
        self.assertEqual(errors, [])

    def test_valid_answer_ignores_q(self):
        clean, errors = validate_tool_call({"action": "answer", "q": "ignoreme", "k": 2})
        self.assertEqual(clean, {"action": "answer", "q": "ignoreme", "k": 2})
        self.assertEqual(errors, [])

    # --- Input coercion tests ---
    def test_numeric_k_as_string(self):
        clean, errors = validate_tool_call({"action": "search", "q": "topic", "k": "4"})
        self.assertEqual(clean["k"], 4)
        self.assertEqual(errors, [])

    def test_float_k_as_string(self):
        clean, errors = validate_tool_call({"action": "search", "q": "topic", "k": "3.0"})
        self.assertEqual(clean["k"], 3)
        self.assertEqual(errors, [])

    def test_trimming_action_and_q(self):
        clean, errors = validate_tool_call({"action": "  search  ", "q": "  spaced "})
        self.assertEqual(clean["action"], "search")
        self.assertEqual(clean["q"], "spaced")
        self.assertEqual(clean["k"], 3)
        self.assertEqual(errors, [])

    # error tests
    def test_missing_action(self):
        clean, errors = validate_tool_call({"q": "query"})
        self.assertEqual(clean, {})
        self.assertIn("Missing 'action' parameter!", errors)

    def test_invalid_action_type(self):
        clean, errors = validate_tool_call({"action": 123})
        self.assertEqual(clean, {})
        self.assertIn("'action' parameter must be a string!", errors)

    def test_invalid_action_value(self):
        clean, errors = validate_tool_call({"action": "unknown", "q": "test"})
        self.assertEqual(clean, {})
        self.assertIn("Action must be either 'search' or 'answer'!", errors)

    def test_missing_q_for_search(self):
        clean, errors = validate_tool_call({"action": "search"})
        self.assertEqual(clean, {})
        self.assertIn("'q' parameter must be provided when 'action' is 'search'!", errors)

    def test_empty_q_for_search(self):
        clean, errors = validate_tool_call({"action": "search", "q": ""})
        self.assertEqual(clean, {})
        self.assertIn("'q' parameter cannot be empty!", errors)

    def test_non_string_q(self):
        clean, errors = validate_tool_call({"action": "search", "q": 123})
        self.assertEqual(clean, {})
        self.assertIn("'q' parameter must be a string!", errors)

    def test_non_numeric_k(self):
        clean, errors = validate_tool_call({"action": "search", "q": "x", "k": "abc"})
        self.assertEqual(clean["k"], 3)
        self.assertIn("'k' must be a numeric value! Default (3) assumed.", errors)

    def test_out_of_range_k(self):
        clean, errors = validate_tool_call({"action": "search", "q": "x", "k": 10})
        self.assertEqual(clean["k"], 3)
        self.assertIn("'k' must be between 1 and 5 inclusive! Default (3) assumed.", errors)

    # unknown key removal test
    def test_removes_unknown_keys(self):
        clean, errors = validate_tool_call({"action": "search", "q": "hi", "foo": "bar", "k": 2})
        self.assertNotIn("foo", clean)
        self.assertEqual(errors, [])

if __name__ == "__main__":
    unittest.main()
