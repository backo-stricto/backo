"""
The Backoffice module
"""

import json
import sys
from typing import Any, Callable

from flask import Flask

# used for developpement
sys.path.insert(1, "../../stricto")

from stricto import Kparse, SSyntaxError, validation_parameters

from .collection import Collection
from .migration import MigrationReport, MigrationStrategy
from .log import log_system
from .openapi import BACKO_FILTER_SCHEMA, BACKO_META_SCHEMA, JSON_PATCH_SCHEMA
from .request_decorators import error_to_http_handler
from .db import DBHandler

log = log_system.get_or_create_logger("backoffice")

KPARSE_MIGRATION_MODEL = {
    "_id": str | None,
    "_ids": {"type": list[str] | None, "default": None},
    "dry_run": {"type": bool, "default": True},
    "strategy": {"type": MigrationStrategy, "default": MigrationStrategy.DRY_RUN},
}


class Backoffice:  # pylint: disable=too-many-instance-attributes
    """
    Backoffice is tha application itself.

    :param name: A name for the application
    :type name: str

    .. code-block:: python


       from backo import Backoffice

       # example
       my_app = Backoffice("customer_app")

    """

    name: str = None
    """The name of the backoffice"""
    collections: dict = {}
    """The list of collections, per name"""

    @validation_parameters
    def __init__(self, name: str, version: str = None):
        """

        :param name: The name of this backoffice
        :type name: str
        :param version: a version string for this backoffice, defaults to None
        :type version: str, optional
        """
        self.name = name
        self.version = version
        self.collections: dict[str, Collection] = {}
        self._transaction_id_reference = 1

    @validation_parameters
    def register_collection(self, coll: Collection) -> None:
        """Register a collection into this backoffice

        :param coll: The collection to add.
        :type coll: Collection

        See :py:class:`Collection`

        """
        if coll.name in self.collections:
            raise SSyntaxError(
                'Backoffice register_collection : collection "{0}" already registered',
                coll.name,
            )

        # Check if the collection name doesn't collide a method name
        if coll.name in Backoffice.__dict__:
            raise SSyntaxError(
                'Collection "{0}" is forbidden (already used as method)', coll.name
            )

        self.collections[coll.name] = coll
        coll.backoffice = self
        setattr(self, coll.name, coll)

    def start_transaction(self) -> int:
        """Chose an id for the transaction and start the transaction structure

        See :py:class:`Transaction`

        :meta private:

        """
        self._transaction_id_reference += 1
        my_id = self._transaction_id_reference

        # start a session and a transaction in each collection
        for collection in self.collections.values():
            db_handler: DBHandler = collection.db_handler
            db_handler.start_session(my_id)
            db_handler.start_transaction(my_id)

        return my_id

    def commit_transaction(self, transaction_id: int) -> None:
        """Close the transaction structure

        See :py:class:`Transaction`

        :meta private:

        """
        # finish a session and a transaction in each collection
        for collection in self.collections.values():
            db_handler: DBHandler = collection.db_handler
            db_handler.commit(transaction_id)
        for collection in self.collections.values():
            db_handler: DBHandler = collection.db_handler
            db_handler.end_session(transaction_id)

    def rollback_transaction(self, transaction_id: int) -> None:
        """An error occure, rollback objects

        See :py:class:`Transaction`

        :meta private:

        """
        log.info("Rollback transactions %d", transaction_id)

        # rollback a transaction and close a session
        for collection in self.collections.values():
            db_handler: DBHandler = collection.db_handler
            db_handler.rollback(transaction_id)
        for collection in self.collections.values():
            db_handler: DBHandler = collection.db_handler
            db_handler.end_session(transaction_id)

    @validation_parameters
    def migrate(
        self, collection_name: str, migration_function: Callable | None = None, **kwargs
    ) -> MigrationReport:
        """_summary_

        :param collection_name: _description_
        :type collection_name: str | list[str] | None
        :param _id: _description_
        :type _id: _type_
        :return: _description_
        :rtype: _type_
        """
        options = Kparse(kwargs, KPARSE_MIGRATION_MODEL)

        if collection_name not in self.collections:
            raise SSyntaxError(
                'Backoffice migration : collection "{0}" not registered',
                collection_name,
            )

        _ids = options.get("_ids")
        if _ids is None and options.get("_id") is not None:
            _ids = [options.get("_id")]

        strategy: MigrationStrategy = options.get("strategy")
        if strategy not in MigrationStrategy:
            raise SSyntaxError(
                'Migration Strategy "{0}" not found',
                strategy,
            )

        coll = self.collections.get(collection_name)
        return coll.migrate(migration_function, _ids, strategy)

    @validation_parameters
    def build_routes(
        self, flask_app: Flask, prefix: str = "", jwt_auth: Callable | None = None
    ) -> None:
        """Build all routes to flask application

        :param flask_app: The Flask object
        :type flask_app: Flask
        :param prefix: an optional prefix to the path
        :type prefix: str
        :param jwt_auth: The token function
        :type jwt_auth: Callable
        """

        my_path = f"/{self.name}/{self.version}/" if self.version else f"/{self.name}"
        my_path = f"/{prefix}{my_path}" if prefix else my_path
        log.debug("Adding routes under %s", my_path)

        for collection in self.collections.values():
            blue_print = collection.create_routes()

            # Adding the jwt authentication for each route
            if jwt_auth is not None:
                blue_print.before_request(jwt_auth)

            flask_app.register_blueprint(
                blue_print, url_prefix=f"{my_path}/{collection.name}"
            )

        flask_app.add_url_rule(
            f"{my_path}/_meta",
            f"_meta_{self.name}",
            methods=["GET"],
        )
        flask_app.view_functions[f"_meta_{self.name}"] = self._meta_http

        flask_app.add_url_rule(
            f"{my_path}/_openapi", f"_openapi_{self.name}", methods=["GET"]
        )
        flask_app.view_functions[f"_openapi_{self.name}"] = self._export_openapi

    def get_meta(self):
        """
        Get all meta information for all collections, view, actions

        :meta private:


        """
        d = {"name": self.name, "collections": []}
        for collection in self.collections.values():
            d["collections"].append(collection.get_meta())
        return d

    @error_to_http_handler
    def _meta_http(self):
        """GET meta information :func:`get_meta` via https"""
        log.debug(f"get meta information for {self.name}")
        return (json.dumps(self.get_meta()), 200)

    def get_openapi(self) -> dict:
        """
        Get the OpenAPI specification for this backoffice

        :meta private:
        """

        spec: dict[str, Any] = {
            "openapi": "3.1.0",
            "info": {
                "title": f"{self.name}",
                "description": f"{self.name} backoffice powered by Backo",
                "version": self.version if self.version is not None else "",
            },
            "paths": {
                path: spec
                for collection in self.collections.values()
                for path, spec in collection.get_openapi_routes().items()
            },
            "components": {
                "schemas": {
                    schema: spec
                    for collection in self.collections.values()
                    for schema, spec in collection.get_openapi_schemas().items()
                }
            },
        }
        spec["components"]["schemas"]["json-patch"] = JSON_PATCH_SCHEMA
        spec["components"]["schemas"]["backo-meta"] = BACKO_META_SCHEMA
        spec["components"]["schemas"]["backo-filter"] = BACKO_FILTER_SCHEMA
        return spec

    @error_to_http_handler
    def _export_openapi(self):
        return (
            json.dumps(self.get_openapi()),
            200,
            {"Content-Type": "application/json"},
        )

    def check_syntax(self) -> None:
        """
        Check the syntax by trigging a "check_syntax" event to all Items
        this event is catch by Ref and RefsList wich display warning if needed
        """
        log.debug("Check syntax start")

        # Check Structure
        for collection in self.collections.values():
            db_compliant, alter_db_message = collection.db_handler.check_structure()
            if db_compliant is False:
                log.warning(f"Inconsistent database structure for {collection.name}")
                log.warning("To change, you must do something like :")
                log.warning(alter_db_message)

        # Check syntax mistakes
        for collection in self.collections.values():
            collection.model.trigg("check_syntax")

        log.debug("Check syntax end")
