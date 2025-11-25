from django.test import TestCase
from .services import score_tasks, detect_circular_dependencies
from datetime import date, timedelta

class ServiceTests(TestCase):
    def test_scoring_smart_balance(self):
        today = date.today()
        tasks = [
            {'id': 1, 'title': 'Urgent & Important', 'due_date': str(today + timedelta(days=1)), 'estimated_hours': 2, 'importance': 10, 'dependencies': []},
            {'id': 2, 'title': 'Low Priority', 'due_date': str(today + timedelta(days=30)), 'estimated_hours': 10, 'importance': 1, 'dependencies': []},
        ]
        scored = score_tasks(tasks, 'smart_balance')
        self.assertEqual(scored[0]['id'], 1)

    def test_fastest_wins(self):
        tasks = [
            {'id': 1, 'title': 'Quick', 'estimated_hours': 1, 'importance': 1, 'dependencies': []},
            {'id': 2, 'title': 'Slow', 'estimated_hours': 10, 'importance': 10, 'dependencies': []},
        ]
        scored = score_tasks(tasks, 'fastest_wins')
        self.assertEqual(scored[0]['id'], 1)

    def test_circular_dependency(self):
        tasks = [
            {'id': 1, 'dependencies': [2]},
            {'id': 2, 'dependencies': [1]},
            {'id': 3, 'dependencies': []}
        ]
        cycles = detect_circular_dependencies(tasks)
        # Cycle is 1->2->1. Either 1 or 2 should be detected.
        self.assertTrue(1 in cycles or 2 in cycles)
        self.assertFalse(3 in cycles)
