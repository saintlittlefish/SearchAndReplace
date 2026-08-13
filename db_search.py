"""
Database Search and Replace Module
Supports searching and replacing keywords in database objects
"""
import pyodbc
import logging
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)


class DatabaseSearcher:
    """Handle database search and replace operations"""
    
    def __init__(self, connection_string: str):
        """
        Initialize database connection
        
        Args:
            connection_string: ODBC connection string
            Example: "DRIVER={SQL Server};SERVER=localhost;DATABASE=mydb;UID=user;PWD=pass"
        """
        self.connection_string = connection_string
        self.conn = None
    
    def connect(self) -> bool:
        """Establish database connection"""
        try:
            self.conn = pyodbc.connect(self.connection_string, timeout=10)
            logger.info("Database connection established")
            return True
        except Exception as e:
            logger.error(f"Database connection failed: {str(e)}")
            return False
    
    def disconnect(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
            logger.info("Database connection closed")
    
    def test_connection(self) -> Dict[str, Any]:
        """Test database connection and return database info"""
        try:
            if not self.connect():
                return {'success': False, 'error': 'Connection failed'}
            
            cursor = self.conn.cursor()
            cursor.execute("SELECT @@VERSION as version, DB_NAME() as database_name")
            row = cursor.fetchone()
            
            return {
                'success': True,
                'database': row.database_name,
                'version': row.version.split('\n')[0]  # First line only
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}
        finally:
            self.disconnect()
    
    def search_in_stored_procedures(self, keyword: str, case_sensitive: bool = False) -> List[Dict]:
        """Search for keyword in stored procedures"""
        results = []
        try:
            cursor = self.conn.cursor()
            
            # Query to get all stored procedures
            query = """
                SELECT 
                    OBJECT_SCHEMA_NAME(object_id) as schema_name,
                    name as procedure_name,
                    object_id
                FROM sys.procedures
                ORDER BY schema_name, name
            """
            cursor.execute(query)
            procedures = cursor.fetchall()
            
            for proc in procedures:
                try:
                    # Get procedure definition
                    def_query = "EXEC sp_helptext @objname = ?"
                    full_name = f"{proc.schema_name}.{proc.procedure_name}"
                    cursor.execute(def_query, full_name)
                    
                    definition_lines = [row[0] for row in cursor.fetchall()]
                    definition = ''.join(definition_lines)
                    
                    # Search for keyword
                    matches = self._find_matches_in_text(
                        definition, 
                        keyword, 
                        case_sensitive
                    )
                    
                    if matches:
                        results.append({
                            'object_type': 'Stored Procedure',
                            'schema': proc.schema_name,
                            'name': proc.procedure_name,
                            'full_name': full_name,
                            'matches': matches,
                            'match_count': len(matches)
                        })
                        
                except Exception as e:
                    logger.warning(f"Error processing procedure {proc.procedure_name}: {str(e)}")
                    continue
            
            logger.info(f"Found {len(results)} stored procedures with keyword '{keyword}'")
            return results
            
        except Exception as e:
            logger.error(f"Error searching stored procedures: {str(e)}")
            return []
    
    def search_in_views(self, keyword: str, case_sensitive: bool = False) -> List[Dict]:
        """Search for keyword in views"""
        results = []
        try:
            cursor = self.conn.cursor()
            
            query = """
                SELECT 
                    OBJECT_SCHEMA_NAME(object_id) as schema_name,
                    name as view_name,
                    object_id
                FROM sys.views
                ORDER BY schema_name, name
            """
            cursor.execute(query)
            views = cursor.fetchall()
            
            for view in views:
                try:
                    def_query = "EXEC sp_helptext @objname = ?"
                    full_name = f"{view.schema_name}.{view.view_name}"
                    cursor.execute(def_query, full_name)
                    
                    definition_lines = [row[0] for row in cursor.fetchall()]
                    definition = ''.join(definition_lines)
                    
                    matches = self._find_matches_in_text(
                        definition, 
                        keyword, 
                        case_sensitive
                    )
                    
                    if matches:
                        results.append({
                            'object_type': 'View',
                            'schema': view.schema_name,
                            'name': view.view_name,
                            'full_name': full_name,
                            'matches': matches,
                            'match_count': len(matches)
                        })
                        
                except Exception as e:
                    logger.warning(f"Error processing view {view.view_name}: {str(e)}")
                    continue
            
            logger.info(f"Found {len(results)} views with keyword '{keyword}'")
            return results
            
        except Exception as e:
            logger.error(f"Error searching views: {str(e)}")
            return []
    
    def search_in_functions(self, keyword: str, case_sensitive: bool = False) -> List[Dict]:
        """Search for keyword in functions"""
        results = []
        try:
            cursor = self.conn.cursor()
            
            query = """
                SELECT 
                    OBJECT_SCHEMA_NAME(object_id) as schema_name,
                    name as function_name,
                    object_id,
                    type_desc
                FROM sys.objects
                WHERE type IN ('FN', 'IF', 'TF')  -- Scalar, Inline, Table functions
                ORDER BY schema_name, name
            """
            cursor.execute(query)
            functions = cursor.fetchall()
            
            for func in functions:
                try:
                    def_query = "EXEC sp_helptext @objname = ?"
                    full_name = f"{func.schema_name}.{func.function_name}"
                    cursor.execute(def_query, full_name)
                    
                    definition_lines = [row[0] for row in cursor.fetchall()]
                    definition = ''.join(definition_lines)
                    
                    matches = self._find_matches_in_text(
                        definition, 
                        keyword, 
                        case_sensitive
                    )
                    
                    if matches:
                        results.append({
                            'object_type': 'Function',
                            'schema': func.schema_name,
                            'name': func.function_name,
                            'full_name': full_name,
                            'type': func.type_desc,
                            'matches': matches,
                            'match_count': len(matches)
                        })
                        
                except Exception as e:
                    logger.warning(f"Error processing function {func.function_name}: {str(e)}")
                    continue
            
            logger.info(f"Found {len(results)} functions with keyword '{keyword}'")
            return results
            
        except Exception as e:
            logger.error(f"Error searching functions: {str(e)}")
            return []
    
    def search_in_triggers(self, keyword: str, case_sensitive: bool = False) -> List[Dict]:
        """Search for keyword in triggers"""
        results = []
        try:
            cursor = self.conn.cursor()
            
            query = """
                SELECT 
                    OBJECT_SCHEMA_NAME(parent_object_id) as schema_name,
                    OBJECT_NAME(parent_object_id) as table_name,
                    name as trigger_name,
                    object_id
                FROM sys.triggers
                WHERE parent_class = 1  -- Object triggers only
                ORDER BY schema_name, table_name, name
            """
            cursor.execute(query)
            triggers = cursor.fetchall()
            
            for trig in triggers:
                try:
                    def_query = "EXEC sp_helptext @objname = ?"
                    full_name = f"{trig.schema_name}.{trig.trigger_name}"
                    cursor.execute(def_query, full_name)
                    
                    definition_lines = [row[0] for row in cursor.fetchall()]
                    definition = ''.join(definition_lines)
                    
                    matches = self._find_matches_in_text(
                        definition, 
                        keyword, 
                        case_sensitive
                    )
                    
                    if matches:
                        results.append({
                            'object_type': 'Trigger',
                            'schema': trig.schema_name,
                            'table': trig.table_name,
                            'name': trig.trigger_name,
                            'full_name': full_name,
                            'matches': matches,
                            'match_count': len(matches)
                        })
                        
                except Exception as e:
                    logger.warning(f"Error processing trigger {trig.trigger_name}: {str(e)}")
                    continue
            
            logger.info(f"Found {len(results)} triggers with keyword '{keyword}'")
            return results
            
        except Exception as e:
            logger.error(f"Error searching triggers: {str(e)}")
            return []
    
    def search_in_table_column_names(self, keyword: str, case_sensitive: bool = False) -> List[Dict]:
        """Search for keyword in table and column names"""
        results = []
        try:
            cursor = self.conn.cursor()
            
            # Search in table names
            table_query = """
                SELECT 
                    TABLE_SCHEMA,
                    TABLE_NAME
                FROM INFORMATION_SCHEMA.TABLES
                WHERE TABLE_TYPE = 'BASE TABLE'
            """
            cursor.execute(table_query)
            
            for table in cursor.fetchall():
                table_name = table.TABLE_NAME
                schema = table.TABLE_SCHEMA
                
                # Check if table name contains keyword
                if case_sensitive:
                    table_match = keyword in table_name
                else:
                    table_match = keyword.lower() in table_name.lower()
                
                if table_match:
                    results.append({
                        'object_type': 'Table Name',
                        'schema': schema,
                        'table': table_name,
                        'name': table_name,
                        'full_name': f"{schema}.{table_name}",
                        'match_type': 'Table Name',
                        'match_count': 1
                    })
                
                # Search in column names for this table
                column_query = """
                    SELECT COLUMN_NAME, DATA_TYPE
                    FROM INFORMATION_SCHEMA.COLUMNS
                    WHERE TABLE_SCHEMA = ? AND TABLE_NAME = ?
                """
                cursor.execute(column_query, schema, table_name)
                
                matching_columns = []
                for col in cursor.fetchall():
                    col_name = col.COLUMN_NAME
                    if case_sensitive:
                        col_match = keyword in col_name
                    else:
                        col_match = keyword.lower() in col_name.lower()
                    
                    if col_match:
                        matching_columns.append({
                            'column_name': col_name,
                            'data_type': col.DATA_TYPE
                        })
                
                if matching_columns:
                    results.append({
                        'object_type': 'Column Names',
                        'schema': schema,
                        'table': table_name,
                        'full_name': f"{schema}.{table_name}",
                        'columns': matching_columns,
                        'match_count': len(matching_columns)
                    })
            
            logger.info(f"Found {len(results)} table/column matches for '{keyword}'")
            return results
            
        except Exception as e:
            logger.error(f"Error searching table/column names: {str(e)}")
            return []
    
    def search_all_objects(self, keyword: str, case_sensitive: bool = False) -> Dict[str, List]:
        """Search keyword across all database objects"""
        logger.info(f"Searching all database objects for keyword: '{keyword}'")
        
        if not self.connect():
            return {
                'error': 'Failed to connect to database',
                'stored_procedures': [],
                'views': [],
                'functions': [],
                'triggers': [],
                'table_columns': []
            }
        
        try:
            results = {
                'stored_procedures': self.search_in_stored_procedures(keyword, case_sensitive),
                'views': self.search_in_views(keyword, case_sensitive),
                'functions': self.search_in_functions(keyword, case_sensitive),
                'triggers': self.search_in_triggers(keyword, case_sensitive),
                'table_columns': self.search_in_table_column_names(keyword, case_sensitive)
            }
            
            total_matches = sum(len(v) for v in results.values())
            logger.info(f"Total database objects with matches: {total_matches}")
            
            return results
            
        except Exception as e:
            logger.error(f"Error in search_all_objects: {str(e)}")
            return {
                'error': str(e),
                'stored_procedures': [],
                'views': [],
                'functions': [],
                'triggers': [],
                'table_columns': []
            }
        finally:
            self.disconnect()
    
    def replace_in_stored_procedure(self, schema: str, name: str, old_keyword: str, 
                                    new_keyword: str, case_sensitive: bool = False) -> Dict:
        """Replace keyword in a stored procedure"""
        try:
            cursor = self.conn.cursor()
            full_name = f"{schema}.{name}"
            
            # Get current definition
            cursor.execute("EXEC sp_helptext @objname = ?", full_name)
            definition_lines = [row[0] for row in cursor.fetchall()]
            definition = ''.join(definition_lines)
            
            # Perform replacement
            if case_sensitive:
                new_definition = definition.replace(old_keyword, new_keyword)
            else:
                import re
                pattern = re.compile(re.escape(old_keyword), re.IGNORECASE)
                new_definition = pattern.sub(new_keyword, definition)
            
            if definition == new_definition:
                return {'success': True, 'message': 'No changes needed', 'modified': False}
            
            # Drop and recreate procedure
            cursor.execute(f"DROP PROCEDURE {full_name}")
            cursor.execute(new_definition)
            self.conn.commit()
            
            logger.info(f"Successfully replaced in stored procedure: {full_name}")
            return {'success': True, 'message': 'Replaced successfully', 'modified': True}
            
        except Exception as e:
            self.conn.rollback()
            logger.error(f"Error replacing in stored procedure {schema}.{name}: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def replace_in_view(self, schema: str, name: str, old_keyword: str, 
                       new_keyword: str, case_sensitive: bool = False) -> Dict:
        """Replace keyword in a view"""
        try:
            cursor = self.conn.cursor()
            full_name = f"{schema}.{name}"
            
            # Get current definition
            cursor.execute("EXEC sp_helptext @objname = ?", full_name)
            definition_lines = [row[0] for row in cursor.fetchall()]
            definition = ''.join(definition_lines)
            
            # Perform replacement
            if case_sensitive:
                new_definition = definition.replace(old_keyword, new_keyword)
            else:
                import re
                pattern = re.compile(re.escape(old_keyword), re.IGNORECASE)
                new_definition = pattern.sub(new_keyword, definition)
            
            if definition == new_definition:
                return {'success': True, 'message': 'No changes needed', 'modified': False}
            
            # Drop and recreate view
            cursor.execute(f"DROP VIEW {full_name}")
            cursor.execute(new_definition)
            self.conn.commit()
            
            logger.info(f"Successfully replaced in view: {full_name}")
            return {'success': True, 'message': 'Replaced successfully', 'modified': True}
            
        except Exception as e:
            self.conn.rollback()
            logger.error(f"Error replacing in view {schema}.{name}: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def _find_matches_in_text(self, text: str, keyword: str, 
                             case_sensitive: bool = False) -> List[Dict]:
        """Find all matches of keyword in text with line numbers"""
        matches = []
        lines = text.split('\n')
        
        for line_num, line in enumerate(lines, 1):
            if case_sensitive:
                if keyword in line:
                    matches.append({
                        'line_number': line_num,
                        'line_content': line.strip()[:500],
                        'column': line.find(keyword)
                    })
            else:
                if keyword.lower() in line.lower():
                    matches.append({
                        'line_number': line_num,
                        'line_content': line.strip()[:500],
                        'column': line.lower().find(keyword.lower())
                    })
            
            # Limit matches for performance
            if len(matches) >= 50:
                break
        
        return matches


# Connection string builders for different scenarios
def build_sql_server_connection_string(server: str, database: str, 
                                       username: str = None, password: str = None,
                                       trusted_connection: bool = False) -> str:
    """Build SQL Server connection string"""
    if trusted_connection:
        return f"DRIVER={{SQL Server}};SERVER={server};DATABASE={database};Trusted_Connection=yes;"
    else:
        return f"DRIVER={{SQL Server}};SERVER={server};DATABASE={database};UID={username};PWD={password};"
