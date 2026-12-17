
# Change Log
All notable changes to this project will be documented in this file.
 
The format is based on [Keep a Changelog](http://keepachangelog.com/)
and this project adheres to [Semantic Versioning](http://semver.org/).

## [0.4.5] 2026-12-17
  
    * Internal
      * Moving transactions to DBHandlers
      * Adding test on rollback
    * Fix
      * Fix security issue on file_id (specify a uuid)
      * Fix transform=` on the File field | Silently replaced by backo's own transform
      * Fix copy File : Now a .copy() doesn't copy the file on disk. It copy
      * Fix storage delete missing in delete() for a File
      * Fix LoopPath caps at 4 children in total #38
      * Fix name collision between collection name and method name
    * Doc
      * Add doc for transactions
      * Change doc union= to enum=
      * Add link to website in README

## [0.4.4] 2026-12-03
  
    * Fix
      * Minor bugs in tmplates
    * Feature
      * Improve migration report display
  
## [0.4.3] 2026-11-30
  
    * Fix
      * Minor bugs in backo_init
    * Doc
      * Add windows installation
  
## [0.4.2] 2026-11-18
  
    * Fix
      * Fix libmagic1 dependency with puremagic or libmagic if exist
      * Fix mongo and postgress dependency

## [0.4.1] 2026-11-18
  
    * Feature :
      * Adding DBExtenderConnector

    * internal :
      * updating Ref and RefsList to get_by_selector()
      * upgrade to stricto 0.3.2


## [0.4.0] 2026-10-26
  
    * Feature :
      * Adding DBPostgresConnector
      * Adding default TimeMetaDataHandler (may be a BREAKING CHANGE. In this case, use explicitely TimeUserMetaDataHandler )

## [0.3.9] 2026-10-20
  
    * doc :
      * Full new documentation and new README.md
    * Fix
      * Fix Malformed OpenAPI JSON output #28
      * Fix OpenAPI route renaming #36 (breaking change)
    * Internal :
      * update to stricto 0.3.1
  
## [0.3.8] 2026-09-29
  
    * Internal :
      * BREAKING CHANGE : use stricto 0.3.0
        * function signature of transform=, contraint=, contraints= has change to (object, value, old_value)
        * required= field must be with a default=
    * Fix
      * fix issue #32 (load and check value)
      * fix issue #31 (StandardMetaDataHandler do set_value() rather than set())
      * fix issue #29
      * fix issue require= during init_script
      * fix issue need mongo for init_script (now with DBYmlDirConnector)
    * Feature
      * BREAKING CHANGE : add feature by default fields with set= are not saved into the DB. Must
    add view= [ "save" ] to save it.

## [0.3.7] 2026-09-23
  
    * Internal :
      * github action matrix python bug fix
      * Changing Ref hints to be compliant with older python version
      * fix test error TestRoutes and TestRestApiConnector
      * use stricto 0.2.11
  
    * Fix
      * Fix save into examples/media_library with view save for borrowed

## [0.3.6] 2026-09-17

    * Feat
      * sorting on selection
      * sorting in Sqlite3DBConnector and DBMongoConnector
      * sorting in routes with _sort= in the query string
  
    * Internal :
      * Adding FilterReport for evaluation of SFilters into the DB
      * test refacto for Ref and RefsList
      * refacto Ref and RefsList
  
    * Fix
      * import __futures__ error on validation parameters
      * fix bug on selector in Ref and RefsList

## [0.3.5] 2026-09-15

    * fix
      * DBHandler pagination bug fix
      * BREAKING CHANGE : New option migration MigrationStrategy (strategy=)
      * BREAKING CHANGE : Removing option FillStrategy (ofs=) for Ref
  
    * Internal :
      * Pagination during migration
      * test refacto for Ref and RefsList
      * refacto Ref and RefsList

## [0.3.4] 2026-09-04

    * fix : total routes bug fix
    * 
## [0.3.3] 2026-09-04

    * fix : Error on release 0.3.1 and 0.3.2

## [0.3.2] 2026-09-04
    * Doc
      * Minor documentation fix

## [0.3.1] 2026-09-04
    * Feat
      * Adding routes for Total computation in selections (/_selections_total/ path)
    * Internal
      * Cross database references
    * Fix
      * datetime was stored in DBMongoConnector as a string. -> fixed but need probably a migration
    * Doc
      * Minor documentation fix
  
## [0.3.0] 2026-09-01
    * Feat
      * BREAKING CHANGE : DBHandler refactoring (import and definition of DBConnector, use from backo.db import ...)
      * BREAKING CHANGE : In DBHandler select the field 'total' in response is actually set to 'None'
      * DBValKeyConnector (for Redis)
      * DBSqlite3Connector (for SQLite3)
      * DBRedirect() for Redirect to Backo server (like a proxy)
    * Internal
      * Select with filters in DBMongoConnector and DBSqlite3Connector
      * moving CI with uv
      * Adding tests for DBConnectors
      * use stricto 0.2.5
    * Fix
      * fix current_user anonymous bug overlap between tests
    * Doc
      * Adding DBHandlers documentation
  
## [0.2.1] 2026-06-18
    * Feat
      * openapi information
      * DBRestfullConnector() for REST API Connector
      * DBRedirect() for Redirect to Backo server (like a proxy)
    * Internal
      * Moving repo to backo-stricto organisation
    * Doc
      * Adding uv env documentation
  
## [0.2.0] 2026-06-01
    * Internal
      * Refactoring to follow stricto 0.1.x to 0.2.0
  
## [0.1.2] 2026-04-29
    * Feature
      * Files management with File() / BlobFile() objects & co, with documentations, tests.
      * stack() function into log

## [0.1.1] 2026-04-15
    * Fix
      * fix some Error in Error management (on traces)
      * fix bugs get_value() vs get_encoded() for saving.
    * Internal
      * Add transaction in all routes with rollback
      * pushing kwargs to actions (for transactions)
    * Feature
      * Add migration method
      * Add backoffice.check_syntax()
    * Doc
      * Documentation for migration

## [0.1.0] 2026-04-08
    * Fix
      * fix issue #3
    * Feature
      * Changing Error management
      * minimize Human errors
        * Moving to Kparse for **kwargs
        * add check_content_type to requests
        * Adding validation parameters
    * Doc
      * Documentation refactoring


## [0.0.4] 2026-03-17

    * Example : wget connector to DB example
    * Fix: avoid current_user in some debug message (if not set)
    * Fix: RefsList bug fix for external DB.
    * Feature: Log_level wrapper to avoid importing logging
    * Feature : rexport from stricto to avoid stricto import
    * Fix : fix os.mkdir() -> os.makedirs() in Yml BD connector
    * Internal : adding loop_path.py
    * Feature : FillStrategy.NO_FILL
    * Feature : selection with POST route


## [0.0.3] 2026-03-20

 * selections feature
  
## [0.0.2]

 * sphinx documentation
 * Adding actions routes
 * increase README.md example and documentation
 * Improving selectors with Ref and RefLists
 * Habilitation in Blueprint
 * Using stricto 0.0.8
 * current_user available
 * meta routes with documentation
 * checking routes
  
## [0.0.1]

First version

### Added

### Changed

### Fixed
