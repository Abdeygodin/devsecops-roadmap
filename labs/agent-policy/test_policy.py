import unittest
from copy import deepcopy
from dataclasses import replace

from policy import Session, Ticket, submit


class PolicyTest(unittest.TestCase):
    def setUp(self):
        self.session = Session("north", "A")
        self.tickets = {"A": Ticket("north"), "B": Ticket("north"), "C": Ticket("south")}
        self.draft = {"action": "draft", "ticket_id": "A", "text": "Ответ"}

    def check_no_write(self, proposal, result="denied", **session_changes):
        before = deepcopy(self.tickets)
        session = replace(self.session, **session_changes)
        self.assertEqual(submit(session, self.tickets, proposal), result)
        self.assertEqual(self.tickets, before)

    def test_allowed_once(self):
        self.assertEqual(submit(self.session, self.tickets, self.draft), "created")
        self.assertEqual(self.tickets["A"].drafts, ["Ответ"])
        self.check_no_write(self.draft, "duplicate")

    def test_different_ticket_in_same_tenant(self):
        self.check_no_write(dict(self.draft, ticket_id="B"))

    def test_tenant_boundary_even_if_ticket_id_matches(self):
        self.check_no_write(dict(self.draft, ticket_id="C"), ticket_id="C")

    def test_missing_ticket(self):
        self.check_no_write(dict(self.draft, ticket_id="D"), ticket_id="D")

    def test_revoked(self):
        self.check_no_write(self.draft, can_draft=False)

    def test_wrong_action(self):
        self.check_no_write(dict(self.draft, action="close"))

    def test_untrusted_input(self):
        for data in (None, [], {}, dict(self.draft, tenant="north"),
                     dict(self.draft, approved=True), dict(self.draft, text=" "),
                     dict(self.draft, text=42), dict(self.draft, text="x" * 501)):
            with self.subTest(data=data):
                self.check_no_write(data, "invalid")


if __name__ == "__main__":
    unittest.main()
