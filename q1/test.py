import unittest
from solution import validate_tool_call

class TestValidateToolCall(unittest.TestCase):
    """Test case class."""

    # valid cases
    def test_valid_search_minimal(self):
        clean, errors = validate_tool_call({"action": "search", "q": "hello"})
        self.assertEqual(clean, {"action": "search", "q": "hello", "k": 3})
        self.assertEqual(errors, [])

    def test_valid_search_with_int_k(self):
        clean, errors = validate_tool_call({"action": "search", "q": "topic", "k": 5})
        self.assertEqual(clean, {"action": "search", "q": "topic", "k": 5})
        self.assertEqual(errors, [])

    def test_valid_search_with_k_as_string(self):
        clean, errors = validate_tool_call({"action": "search", "q": "topic", "k": "2"})
        self.assertEqual(clean, {"action": "search", "q": "topic", "k": 2})
        self.assertEqual(errors, [])

    def test_valid_answer_removes_q(self):
        clean, errors = validate_tool_call({"action": "answer", "q": "ignoreme", "k": 3})
        self.assertEqual(clean, {"action": "answer", "k": 3})
        self.assertEqual(errors, [])

    def test_trims_action_and_q(self):
        clean, errors = validate_tool_call({"action": "  search  ", "q": "  spaced "})
        self.assertEqual(clean["action"], "search")
        self.assertEqual(clean["q"], "spaced")
        self.assertEqual(clean["k"], 3)
        self.assertEqual(errors, [])

    # invalid cases
    def test_missing_action(self):
        clean, errors = validate_tool_call({"q": "query"})
        self.assertEqual(clean, {})
        self.assertIn("Missing 'action' parameter!", errors)

    def test_non_string_action(self):
        clean, errors = validate_tool_call({"action": 123})
        self.assertEqual(clean, {})
        self.assertIn("'action' parameter must be a string!", errors)

    def test_invalid_action_value(self):
        clean, errors = validate_tool_call({"action": "foo", "q": "bar"})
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

    def test_k_out_of_range_low(self):
        clean, errors = validate_tool_call({"action": "search", "q": "x", "k": 0})
        self.assertEqual(clean, {})
        self.assertIn("'k' must be between 1 and 5 inclusive!", errors)

    def test_k_out_of_range_high(self):
        clean, errors = validate_tool_call({"action": "search", "q": "x", "k": 6})
        self.assertEqual(clean, {})
        self.assertIn("'k' must be between 1 and 5 inclusive!", errors)

    def test_k_invalid_type_float(self):
        clean, errors = validate_tool_call({"action": "search", "q": "x", "k": 2.5})
        self.assertEqual(clean, {})
        self.assertIn("'k' must be an integer value between 1 and 5 inclusive!", errors)

    def test_k_invalid_string(self):
        clean, errors = validate_tool_call({"action": "search", "q": "x", "k": "abc"})
        self.assertEqual(clean, {})
        self.assertIn("'k' must be an integer value between 1 and 5 inclusive!", errors)

    def test_unknown_keys_are_removed(self):
        clean, errors = validate_tool_call({"action": "search", "q": "term", "k": 3, "extra": "ignore"})
        self.assertNotIn("extra", clean)
        self.assertEqual(errors, [])

if __name__ == "__main__":
    unittest.main()
