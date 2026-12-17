"""
The transaction module
"""

# pylint: disable=no-else-raise, relative-beyond-top-level

from enum import Enum, auto
from ...log import log_system
from ...error import NotFoundError, DBError

log = log_system.get_or_create_logger("transaction")


class OperatorType(Enum):
    """
    Specifics status for this obj
    """

    CREATE = auto()
    DELETE = auto()
    UPDATE = auto()

    def __repr__(self):
        return self.name


class Transaction:  # pylint: disable=too-few-public-methods
    """
    The Transaction Object
    """

    def __init__(self, operation, _id, obj):
        """
        Create the transaction
        """
        self.operation = operation
        self._id = _id
        self.obj = obj

    def rollback(self, db_handler) -> None:
        """
        Do a rollback on this action

        """

        # delete the created obj
        if self.operation == OperatorType.CREATE:
            log.debug(f"Rollback CREATION {self._id} -> delete {self._id}")
            try:
                _current_obj_in_the_db = db_handler.get_by_id(self._id)

            except NotFoundError:
                pass
            else:
                db_handler.delete_by_id(self._id)

            return

        # re-save the deleted obj
        if self.operation == OperatorType.DELETE:
            log.debug(f"Rollback DELETE {self._id} -> re-populate it")
            try:
                _current_obj_in_the_db = db_handler.get_by_id(self._id)
            except NotFoundError as e:
                raise DBError(
                    "Rollback DELETE {0} cannot be performed (cannot re-create with same _id)",
                    self._id,
                ) from e
            else:
                db_handler.save(self._id, self.obj)
            return

        # re-save the updated obj
        if self.operation == OperatorType.UPDATE:
            log.debug(f"Rollback UPDATE {self._id} -> re-populate it")
            try:
                _current_obj_in_the_db = db_handler.get_by_id(self._id)
            except NotFoundError as e:
                raise DBError(
                    "Rollback UPDATE {0} cannot be performed (object missing in the db)",
                    self._id,
                ) from e
            else:
                db_handler.save(self._id, self.obj)

            return
