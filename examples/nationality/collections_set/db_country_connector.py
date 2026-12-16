"""
Module using DBRestFullConnector to connect to restcountries.com API and retrieve country data.

Note: we assume that the signature of some inherited methods differ from the mother class
"""

# pylint: disable=logging-fstring-interpolation,arguments-differ
from backo import log_system, DBError, SFilter
from backo.db import DBRestFullConnector

log = log_system.get_or_create_logger("wget")


class MyDBRestfullConnector(
    DBRestFullConnector
):  # pylint: disable=too-many-instance-attributes
    """An example of a rest API connector"""

    def __init__(self, **kwargs):
        """constructor"""
        DBRestFullConnector.__init__(
            self,
            "nationality",
            host="www.apicountries.com",
            tls=True,
            prefix="countries",
            **kwargs,
        )

    def generate_id(self, o: dict) -> str:  # pylint: disable=unused-argument
        """
        The function to generate an Id.

        :param o: The object given (json format)
        :type o: dict
        :return: an Id
        :rtype: str

        """
        return o["alpha3Code"]

    def _clean_data(self, o: dict) -> dict:
        """clean data from unwanted informations

        :param o: the object
        :type o: dict
        """

        n = {}
        n["_id"] = self.generate_id(o)
        n["name"] = o["name"]
        n["flags"] = o["flags"]
        n["cca2"] = o["alpha2Code"]
        n["cca3"] = o["alpha3Code"]
        return n

    def drop(self):  # pylint: disable=unused-argument
        raise DBError("MyDBRestfullConnector doenst implement drop() method")

    def create(
        self, o: dict, session_transaction_id: int = None
    ) -> str:  # pylint: disable=unused-argument
        raise DBError("MyDBRestfullConnector doenst implement create() method")

    def save(
        self, _id: str, o: dict, session_transaction_id: int = None
    ):  # pylint: disable=unused-argument
        raise DBError("MyDBRestfullConnector doenst implement save() method")

    def delete_by_id(
        self, _id: str, session_transaction_id: int = None
    ):  # pylint: disable=unused-argument
        raise DBError("MyDBRestfullConnector doenst implement delete_by_id() method")

    def get_by_id(self, _id: str) -> dict:
        """See :func:`DBConnector.get_by_id`"""
        return self._internal_get_by_id(
            _id,
            endpoint="alpha",
            query_options={"fields": "name,flags,alpha2Code,alpha3Code"},
        )

    def select(
        self,
        select_filter: SFilter = None,
        projection=list[str],
        page_size: int = 0,
        num_of_element_to_skip: int = 0,
        sort_object: list[str] = None,
    ) -> list:
        """See :func:`DBConnector.select`

        Params ``select_filter`` and ``projection`` are not used

        """
        log.debug(
            "select(%r, %r).sort(%r).skip(%r).limit(%r)",
            select_filter,
            projection,
            sort_object,
            num_of_element_to_skip,
            page_size,
        )

        query_options = {}

        query_options["offset"] = num_of_element_to_skip
        query_options["limit"] = page_size

        return self._internal_select(
            select_filter,
            projection,
            page_size,
            num_of_element_to_skip,
            sort_object,
            query_options=query_options,
        )
