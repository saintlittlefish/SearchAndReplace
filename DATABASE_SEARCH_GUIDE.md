# Database Search & Replace Guide

## Overview
The Search & Replace Tool now supports searching and replacing keywords in **database objects** in addition to code files.

## Supported Database Objects

### 1. **Stored Procedures**
   - Search within procedure definitions
   - Replace keywords and redeploy procedures
   - ✅ Fully supported for replacement

### 2. **Views**
   - Search within view definitions
   - Replace keywords and recreate views
   - ✅ Fully supported for replacement

### 3. **Functions**
   - Scalar functions (FN)
   - Inline table-valued functions (IF)
   - Table-valued functions (TF)
   - ✅ Search supported
   - ⚠️ Replace requires manual implementation

### 4. **Triggers**
   - Search within trigger definitions
   - ⚠️ Replace requires careful testing

### 5. **Table and Column Names**
   - Search for keywords in table names
   - Search for keywords in column names
   - ⚠️ Renaming requires manual ALTER statements

## Setup Instructions

### 1. Install Dependencies
```powershell
pip install -r requirements.txt
```

This will install:
- Flask (web framework)
- pyodbc (SQL Server connectivity)

### 2. Configure ODBC Driver
Make sure you have SQL Server ODBC driver installed:
- **SQL Server Native Client** or
- **ODBC Driver 17 for SQL Server** (recommended)

Download from: https://docs.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server

### 3. Start the Application
```powershell
python app.py
```

Navigate to: `http://localhost:5000`

## Usage

### Step 1: Configure Database Connection

1. Click **"Database Settings"** button in the UI
2. Enter connection details:
   - **Server**: e.g., `localhost` or `SERVER-NAME\INSTANCE`
   - **Database**: Your database name
   - **Authentication**: Choose between:
     - ✅ Windows Authentication (Trusted Connection)
     - ✅ SQL Server Authentication (Username/Password)
3. Click **"Test Connection"**
4. If successful, connection is saved for the session

### Step 2: Search Database Objects

1. Enter your search keyword
2. Select **"Database Objects"** search type
3. Choose specific object types or select **"All Objects"**:
   - ☑️ Stored Procedures
   - ☑️ Views
   - ☑️ Functions
   - ☑️ Triggers
   - ☑️ Table/Column Names
4. Click **"Search"**

### Step 3: Review Results

Results are grouped by object type:
```
Stored Procedures (5 matches)
  ├─ dbo.usp_GetUserData
  │   └─ Line 12: SELECT UserId FROM ...
  └─ dbo.usp_UpdateUser
      └─ Line 8: WHERE UserId = @UserId

Views (2 matches)
  └─ dbo.vw_ActiveUsers
      └─ Line 5: WHERE Status = 'Active'

Triggers (1 match)
  └─ dbo.tr_AuditLog on [dbo].[Users]
      └─ Line 15: INSERT INTO AuditLog...
```

### Step 4: Replace Keywords

1. Enter replacement text
2. Select objects to update (use checkboxes)
3. Click **"Replace in Database"**
4. **Confirm** the operation (this modifies your database!)
5. Review success/error results

## Connection String Examples

### Windows Authentication (Trusted Connection)
```python
Server: localhost
Database: MyDatabase
☑️ Use Windows Authentication
```

### SQL Server Authentication
```python
Server: localhost
Database: MyDatabase
☐ Use Windows Authentication
Username: sa
Password: ********
```

### Named Instance
```python
Server: SERVER-NAME\SQLEXPRESS
Database: MyDatabase
```

### Remote Server
```python
Server: 192.168.1.100
Database: ProductionDB
Port: 1433  # Default port
```

## Safety Features

### ✅ What's Safe
- **Search operations**: Read-only, won't modify database
- **Test connection**: Just validates credentials
- **Preview results**: See all matches before replacing
- **Selective replacement**: Choose specific objects to update

### ⚠️ Important Warnings

1. **Backups**: Always backup your database before batch replacements
2. **Testing**: Test on development/staging database first
3. **Dependencies**: Replacing keywords in objects may break:
   - Dependent stored procedures
   - Application code
   - Reports and queries
4. **Permissions**: Requires appropriate database permissions:
   - `SELECT` on system tables
   - `ALTER` or `DROP/CREATE` for replacements
5. **Object Recreation**: Stored procedures and views are dropped and recreated
   - Permissions may need to be reapplied
   - Extended properties are preserved (in most cases)

## Troubleshooting

### Connection Failures

**Error: "ODBC Driver not found"**
```
Solution: Install ODBC Driver 17 for SQL Server
```

**Error: "Login failed for user"**
```
Solutions:
1. Verify credentials
2. Check SQL Server authentication mode (Mixed Mode required for SQL auth)
3. Verify user has connect permission
```

**Error: "Server does not exist or access denied"**
```
Solutions:
1. Check server name/IP
2. Verify SQL Server is running
3. Check firewall settings (port 1433)
4. Enable TCP/IP protocol in SQL Server Configuration Manager
```

### Search Issues

**No Results Found**
```
Possible causes:
1. Keyword doesn't exist in database objects
2. Case-sensitive search enabled
3. Only searching specific object types
```

**Timeout Errors**
```
Solutions:
1. Search specific object types instead of "All"
2. Use more specific keywords
3. Increase connection timeout in db_search.py
```

### Replace Failures

**Error: "Cannot drop procedure because it is being referenced"**
```
Solution: Identify and temporarily drop dependent objects
```

**Error: "Permission denied"**
```
Solution: User needs ALTER permission on schema
```

## Advanced Configuration

### Customize Timeout
Edit `db_search.py`:
```python
self.conn = pyodbc.connect(self.connection_string, timeout=30)  # Increase to 30 seconds
```

### Change Result Limits
Edit `db_search.py`, in `_find_matches_in_text`:
```python
if len(matches) >= 100:  # Increase limit
    break
```

### Support Other Databases

#### MySQL
1. Install: `pip install mysql-connector-python`
2. Modify `db_search.py` to use MySQL connector
3. Update queries for MySQL syntax

#### PostgreSQL
1. Install: `pip install psycopg2`
2. Modify `db_search.py` to use psycopg2
3. Update queries for PostgreSQL syntax

## Best Practices

### 1. **Search Strategy**
```
✅ Start with specific keywords
✅ Use case-sensitive when needed
✅ Search specific object types for faster results
❌ Avoid overly broad searches (e.g., single letters)
```

### 2. **Replacement Strategy**
```
✅ Test on development database first
✅ Replace one object at a time initially
✅ Backup database before batch operations
✅ Document all changes
✅ Test dependent objects after replacement
❌ Don't replace in production without testing
```

### 3. **Common Use Cases**

**Rename Column Reference**
```
Search: OldColumnName
Replace: NewColumnName
Objects: Stored Procedures, Views, Functions
```

**Update Table Name**
```
Search: OldTableName
Replace: NewTableName
Objects: All (careful with string literals!)
```

**Fix Typos**
```
Search: Recieve
Replace: Receive
Objects: All
```

**Standardize Naming**
```
Search: tbl_Users
Replace: Users
Objects: All
```

## Permissions Required

### For Search (Read-Only)
```sql
-- Minimum permissions
GRANT VIEW DEFINITION TO [YourUser];
GRANT SELECT ON INFORMATION_SCHEMA.TABLES TO [YourUser];
GRANT SELECT ON INFORMATION_SCHEMA.COLUMNS TO [YourUser];
```

### For Replace (Modify)
```sql
-- Additional permissions for replacement
GRANT ALTER ON SCHEMA::dbo TO [YourUser];
-- OR grant specific permissions
GRANT ALTER ON OBJECT::dbo.YourProcedure TO [YourUser];
```

## Logging

The application logs all database operations:
```
Location: Console output when running app.py
Level: INFO

Example logs:
- Database connection established
- Searching all database objects for keyword: 'UserId'
- Found 5 stored procedures with keyword 'UserId'
- Successfully replaced in stored procedure: dbo.usp_GetUser
```

## API Endpoints

### Test Connection
```http
POST /api/database/test-connection
Content-Type: application/json

{
  "server": "localhost",
  "database": "MyDB",
  "username": "sa",
  "password": "password",
  "use_windows_auth": false
}
```

### Search Database
```http
POST /api/database/search
Content-Type: application/json

{
  "keyword": "UserId",
  "case_sensitive": false,
  "search_types": ["stored_procedures", "views"]
}
```

### Replace in Database
```http
POST /api/database/replace
Content-Type: application/json

{
  "old_keyword": "OldName",
  "new_keyword": "NewName",
  "case_sensitive": false,
  "replacements": [
    {
      "object_type": "Stored Procedure",
      "schema": "dbo",
      "name": "usp_GetData"
    }
  ]
}
```

## Support

For issues or questions:
1. Check the logs in console output
2. Verify database permissions
3. Test connection separately
4. Review the Troubleshooting section above

## License
MIT License - Use at your own risk. Always backup your data!
