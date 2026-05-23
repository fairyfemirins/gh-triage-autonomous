#!/usr/bin/env python3
"""
Unit tests for gh_triage.py
"""

import unittest
from unittest.mock import patch
from gh_triage import (
    auto_label_issue,
    auto_assign_issue,
    auto_respond_to_issue,
)


class TestAutoLabelIssue(unittest.TestCase):
    def test_bug_label(self):
        self.assertEqual(auto_label_issue("Bug in code", "Crashes on launch"), "bug")

    def test_enhancement_label(self):
        self.assertEqual(auto_label_issue("Add feature", "Request for dark mode"), "enhancement")

    def test_question_label(self):
        self.assertEqual(auto_label_issue("How to use?", "Help needed"), "question")

    def test_no_label(self):
        self.assertIsNone(auto_label_issue("Random issue", "No keywords here"))


class TestAutoAssignIssue(unittest.TestCase):
    def test_assign_most_active(self):
        activity = {"alice": 10, "bob": 5}
        assignees = []
        self.assertEqual(auto_assign_issue(activity, assignees), "alice")

    def test_skip_assigned(self):
        activity = {"alice": 10, "bob": 5}
        assignees = [{"login": "alice"}]
        self.assertEqual(auto_assign_issue(activity, assignees), "bob")

    def test_no_activity(self):
        activity = {}
        assignees = []
        self.assertIsNone(auto_assign_issue(activity, assignees))


class TestAutoRespondToIssue(unittest.TestCase):
    def test_bug_response(self):
        self.assertEqual(auto_respond_to_issue("bug"), "Thanks for reporting this! We'll investigate as soon as possible.")

    def test_enhancement_response(self):
        self.assertEqual(auto_respond_to_issue("enhancement"), "Thanks for the suggestion! We'll review it for future updates.")

    def test_question_response(self):
        self.assertEqual(auto_respond_to_issue("question"), "Thanks for reaching out! We'll get back to you soon.")

    def test_no_response(self):
        self.assertIsNone(auto_respond_to_issue(None))


if __name__ == "__main__":
    unittest.main()