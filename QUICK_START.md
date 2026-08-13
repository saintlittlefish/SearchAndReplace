# 🚀 Quick Start Guide - Updated Search & Replace Tool

## ✅ What's New

Your Search & Replace Tool now has **TWO MODES**:
1. **📁 Code Files** - Search and replace in your application files (existing functionality)
2. **🗄️ Database Objects** - Search and replace in SQL Server database objects (NEW!)

## 🎯 Quick Setup

### 1. Install Dependencies
```powershell
pip install -r requirements.txt
```

This installs:
- Flask (web framework)
- pyodbc (database connectivity)

### 2. Start the Application
```powershell
python app.py
```

### 3. Open in Browser
Navigate to: **http://localhost:5000**

---

## 📁 Using Code Files Search

### Step 1: Set Base Directory
- Enter your Git workspace path (e.g., `C:\Workspaces\Git`)
- Click **"Update Directory"**

### Step 2: Search
- Select applications to search
- Enter search keyword
- Click **"Execute Search"**

### Step 3: Replace (optional)
- Enter replacement text
- Select matches to replace
- Click **"Execute Replacement"**

---

## 🗄️ Using Database Search (NEW!)

### Step 1: Switch to Database Tab
Click the **"🗄️ Database Objects"** tab at the top

### Step 2: Connect to Database
Enter your database details:
- **Server Name**: e.g., `localhost` or `SERVER\SQLEXPRESS`
- **Database Name**: e.g., `MyDatabase`
- **Authentication**: Choose Windows Auth or SQL Auth
- Click **"Test Connection"**

**✨ Your server and database names are automatically saved in your browser!**

### Step 3: Search Database
After successful connection:
- Enter search keyword
- Choose object types (or select "All Objects")
- Click **"Search Database"**

### Step 4: Replace in Database (⚠️ Use Carefully!)
- Enter replacement text
- Select objects to update
- Click **"⚠️ Replace in Database"**
- Confirm the warning

---

## 💾 What Gets Remembered

### Code Files Tab:
- ✅ Base directory path (in session)
- ✅ Selected applications (until page refresh)

### Database Tab:
- ✅ **Server name** (saved in browser)
- ✅ **Database name** (saved in browser)
- ✅ **Authentication type** (saved in browser)
- ❌ Password (never saved for security)

Next time you open the tool, your server and database names will be pre-filled!

---

## 🎨 Features

### Code Files Features:
- ✅ Search across multiple applications
- ✅ Case-sensitive search
- ✅ Preview before replace
- ✅ Select/deselect individual matches
- ✅ Pagination for large results
- ✅ Open files in VS Code (double-click match)

### Database Features:
- ✅ Test database connection
- ✅ Remember connection details
- ✅ Search in:
  - Stored Procedures
  - Views
  - Functions
  - Triggers
  - Table/Column names
- ✅ Replace in Stored Procedures & Views
- ✅ Case-sensitive search
- ✅ Preview before replace
- ✅ Transaction support (rollback on errors)

---

## ⚠️ Important Warnings

### For Database Operations:

1. **Always backup** before batch replacements
2. **Test on dev/staging** database first
3. **Permissions required**:
   - VIEW DEFINITION (for search)
   - ALTER (for replace)
4. **Objects are recreated** (dropped & recreated)
   - May need to reapply permissions
5. **Not supported yet**:
   - Renaming tables/columns (requires manual ALTER)
   - Functions and Triggers replacement (search only)

---

## 🔧 Troubleshooting

### Database Connection Issues

**"ODBC Driver not found"**
```
Solution: Install ODBC Driver 17 for SQL Server
Download: https://docs.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server
```

**"Login failed for user"**
```
Solutions:
1. Verify username/password
2. Check SQL Server is in Mixed Mode authentication
3. Verify user has database access
```

**"Server not found"**
```
Solutions:
1. Check server name spelling
2. Include instance name: SERVER\SQLEXPRESS
3. Verify SQL Server is running
4. Check firewall allows port 1433
5. Enable TCP/IP in SQL Server Configuration Manager
```

### Connection Details Not Saving
```
Solution: Clear browser cache or use Incognito/Private mode
The tool uses localStorage which persists across sessions
```

---

## 📊 Example Workflows

### Example 1: Rename Column in Database
1. Switch to **Database Objects** tab
2. Connect to your database
3. Search for: `OldColumnName`
4. Select: Stored Procedures, Views, Functions
5. Review results
6. Enter replacement: `NewColumnName`
7. Select objects to update
8. Click **Replace in Database**
9. **Manually** run ALTER TABLE to rename actual column

### Example 2: Fix Typo Across Applications
1. Stay on **Code Files** tab
2. Search for: `Recieve` (typo)
3. Select: All Applications
4. Review results
5. Enter replacement: `Receive`
6. Select all matches
7. Click **Execute Replacement**

### Example 3: Search Both Code and Database
1. **Code Files**: Search for keyword in application code
2. Note results
3. **Database Objects**: Switch tab and search same keyword
4. Compare where keyword appears
5. Decide which to update

---

## 🎯 Best Practices

### Code Files:
✅ Start with specific applications  
✅ Use case-sensitive for variable names  
✅ Preview results before replacing  
❌ Avoid very broad searches (single letters)  

### Database:
✅ **ALWAYS backup first**  
✅ Test on development database  
✅ Search first, review thoroughly  
✅ Replace one object at a time initially  
✅ Test dependent objects after replace  
❌ Never replace in production without testing  

---

## 📞 Need Help?

1. Check the **DATABASE_SEARCH_GUIDE.md** for detailed database documentation
2. Check console output for error details
3. Review the **Troubleshooting** section above
4. Verify your database permissions

---

## 🔐 Security Notes

### What's Stored:
- ✅ Server name (localStorage - browser only)
- ✅ Database name (localStorage - browser only)
- ✅ Auth type (localStorage - browser only)
- ✅ Connection string (session - server side, expires when you close browser)

### What's NOT Stored:
- ❌ Passwords (never saved)
- ❌ Connection after browser closes (must reconnect)

---

## 🚀 You're Ready!

1. Start the app: `python app.py`
2. Open: http://localhost:5000
3. Choose your tab (Code Files or Database)
4. Enter connection details (Database tab remembers them!)
5. Search and replace!

**Happy searching! 🔍**
