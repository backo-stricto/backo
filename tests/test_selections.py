"""
test for Selections()
"""

# pylint: disable=wrong-import-position, no-member, import-error, protected-access, wrong-import-order, duplicate-code

import unittest
from backo import Item, Collection
from backo.db import DBYmlDirConnector
from backo import Backoffice
from backo import current_user, Selection
from backo import (
    String,
    Bool,
    SFilter,
    Operator,
    Sort,
    SortItem,
    SRightError,
    SSyntaxError,
)

### --- For development ---
# import logging
# from backo import log_system
# log_system.setLevel(logging.DEBUG)
# log_system.add_handler(log_system.set_streamhandler())
# log = log_system.get_or_create_logger("testing")


YML_DIR = "/tmp/backo_tests_selections"


class TestSelections(unittest.TestCase):
    """
    DB with references ()
    """

    def __init__(self, *args, **kwargs):
        """
        init this tests
        """
        super().__init__(*args, **kwargs)

        self.read = True

        # --- DB for user
        self.yml_users = DBYmlDirConnector(YML_DIR)
        self.yml_users.generate_id = lambda o: f"User_{o["name"]}_{o["surname"]}"

        self.backo = Backoffice("myApp")
        self.users = Collection(
            "users",
            Item(
                {
                    "name": String(),
                    "surname": String(),
                    "male": Bool(default=True),
                }
            ),
            self.yml_users,
            can_read=self.can_read,
            can_modify=True,
        )

        self.backo.register_collection(self.users)

        self.yml_users.drop()
        current_user.standalone = True

    def tearDown(self):
        current_user.reinit()
        return super().tearDown()

    def can_read(self, _right_name, _obj):
        """
        function for can_read method used in test
        """
        return self.read

    def test_register_bad_collection(self):
        """ 
        test registration error
        """
        m = Collection(
            "migrate",
            Item(
                {
                    "name": String(),
                }
            ),
            self.yml_users,
        )

        with self.assertRaises(SSyntaxError) as e:
            self.backo.register_collection(m)
        self.assertEqual(
            e.exception.to_string(),
            'Collection "migrate" is forbidden (already used as method)',
        )

    def test_all_selection(self):
        """
        creating an backoffice with ref one to many
        and use selectors to cross
        """

        self.yml_users.drop()
        u = self.backo.users.create({"name": "paul", "surname": "bebert"})
        self.assertEqual(u._id, "User_paul_bebert")

        u = self.backo.users.create({"name": "bert1", "surname": "bert1"})
        self.assertEqual(u._id, "User_bert1_bert1")

        u = self.backo.users.create({"name": "bert2", "surname": "bert2"})
        self.assertEqual(u._id, "User_bert2_bert2")

        rep = self.users._selections["_all"].select()
        self.assertEqual(rep["total"], 3)

        count = self.users._selections["_all"].count()
        self.assertEqual(count, 3)

        rep = self.users._selections["_all"].select(
            SFilter("$.name", Operator.EQ, "bert2")
        )
        self.assertEqual(rep["total"], 1)

        rep = self.users._selections["_all"].select(
            SFilter("$.male", Operator.EQ, True)
        )
        self.assertEqual(rep["total"], 3)

        rep = self.users._selections["_all"].select(
            SFilter("$.name", Operator.REG, r"bert.*")
        )
        self.assertEqual(rep["total"], 2)

    def test_selection_cant_read_collection(self):
        """
        test cannot read the selection
        """

        self.yml_users.drop()

        self.read = False
        with self.assertRaises(SRightError) as e:
            self.users._selections["_all"].select()
        self.assertEqual(
            e.exception.to_string(),
            "Execute _all selection is forbidden",
        )
        self.read = True

    def test_multi_selection(self):
        """
        test selection with multi projections
        """

        self.yml_users.drop()
        u = self.backo.users.create({"name": "paul", "surname": "bebert"})
        self.assertEqual(u._id, "User_paul_bebert")

        u = self.backo.users.create({"name": "bert1", "surname": "bert1"})
        self.assertEqual(u._id, "User_bert1_bert1")

        u = self.backo.users.create({"name": "bert2", "surname": "bert2"})
        self.assertEqual(u._id, "User_bert2_bert2")

        my_selection = Selection(["$.name", "$.male"])
        self.users.register_selection("myselection", my_selection)

        rep = self.users._selections["myselection"].select()
        self.assertEqual(rep["total"], 3)
        rep = self.users._selections["myselection"].select(
            SFilter("$.surname", Operator.EQ, "bebert")
        )
        self.assertEqual(rep["total"], 1)
        self.assertEqual(rep["result"][0], ["User_paul_bebert", "paul", True])

    def test_selection_with_filters(self):
        """
        test selection with multi projections
        """

        self.yml_users.drop()
        u = self.backo.users.create({"name": "paul", "surname": "bebert"})
        self.assertEqual(u._id, "User_paul_bebert")

        u = self.backo.users.create({"name": "bert1", "surname": "bert1"})
        self.assertEqual(u._id, "User_bert1_bert1")

        u = self.backo.users.create({"name": "bert2", "surname": "bert2"})
        self.assertEqual(u._id, "User_bert2_bert2")

        my_selection = Selection(
            ["$.name", "$.male"], filter=SFilter("$.name", Operator.REG, r"bert")
        )

        self.users.register_selection("ms", my_selection)

        rep = self.users._selections["ms"].select()
        self.assertEqual(rep["total"], 2)
        rep = self.users._selections["ms"].select(
            SFilter("$.surname", Operator.EQ, "bert2")
        )
        self.assertEqual(rep["total"], 1)
        self.assertEqual(rep["result"][0], ["User_bert2_bert2", "bert2", True])

    def test_pagination_selection_with_filters(self):
        """
        test selection with multi projections
        """

        self.yml_users.drop()
        for i in range(0, 55):
            u = self.backo.users.create(
                {
                    "name": f"paul_{i:03d}",
                    "surname": f"bebert_{i:03d}",
                    "male": bool(i % 2),
                }
            )
            self.assertEqual(u._id, f"User_paul_{i:03d}_bebert_{i:03d}")

        my_selection = Selection(
            ["$.name", "$.male"], filter=SFilter("$.name", Operator.REG, r"paul")
        )

        self.users.register_selection("ms", my_selection)

        rep = self.users._selections["ms"].select()
        self.assertEqual(rep["total"], 55)
        count = self.users._selections["ms"].count()
        self.assertEqual(count, 55)

        rep = self.users._selections["ms"].select(None, 10, 0)
        self.assertEqual(rep["total"], None)
        self.assertEqual(len(rep["result"]), 10)

        self.assertEqual(rep["result"][0][0], "User_paul_000_bebert_000")
        self.assertEqual(rep["result"][9][0], "User_paul_009_bebert_009")

        rep = self.users._selections["ms"].select(None, 10, 10)
        self.assertEqual(rep["total"], None)
        self.assertEqual(len(rep["result"]), 10)
        self.assertEqual(rep["result"][0][0], "User_paul_010_bebert_010")
        self.assertEqual(rep["result"][9][0], "User_paul_019_bebert_019")

        rep = self.users._selections["ms"].select(None, 10, 50)
        self.assertEqual(rep["total"], None)
        self.assertEqual(len(rep["result"]), 5)
        self.assertEqual(rep["result"][0][0], "User_paul_050_bebert_050")
        self.assertEqual(rep["result"][4][0], "User_paul_054_bebert_054")

        rep = self.users._selections["ms"].select(
            SFilter("$.male", Operator.EQ, True), 10, 0
        )
        self.assertEqual(rep["total"], None)
        self.assertEqual(len(rep["result"]), 10)
        count = self.users._selections["ms"].count(SFilter("$.male", Operator.EQ, True))
        self.assertEqual(count, 27)

        self.assertEqual(rep["result"][0][0], "User_paul_001_bebert_001")
        self.assertEqual(rep["result"][9][0], "User_paul_019_bebert_019")

    def test_sort_1(self):
        """
        test sort
        """
        a = Sort("$.name,-$.age")
        self.assertEqual(repr(a), "Sort[+$.name,-$.age]")
        a.add_or_replace(SortItem("$.surname"))
        self.assertEqual(repr(a), "Sort[+$.name,-$.age,+$.surname]")
        a.add_or_replace(SortItem("$.name", False))
        self.assertEqual(repr(a), "Sort[-$.name,-$.age,+$.surname]")
