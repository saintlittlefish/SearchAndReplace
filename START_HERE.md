# 🚀 START HERE - Your Next Steps

## ✅ Implementation Complete!

Your Search & Replace Tool now includes **Database Search with Auto-Save Connection**!

---

## 🎯 What to Do Right Now

### Step 1: Install Dependencies (Required - One Time Only)
```powershell
pip install -r requirements.txt
```

**This installs:**
- Flask (already had it)
- pyodbc (NEW - for database connectivity)

---

### Step 2: Start the Application
```powershell
python app.py
```

**You should see:**
```
 * Serving Flask app 'app'
 * Debug mode: on
 * Running on http://127.0.0.1:5000
```

---

### Step 3: Open in Browser
Navigate to: **http://localhost:5000**

---

### Step 4: Test Code Files Search (Existing Feature)
1. Stay on **"📁 Code Files"** tab
2. Verify your base directory is set
3. Try a quick search to make sure existing functionality works

---

### Step 5: Test Database Search (NEW!)
1. Click **"🗄️ Database Objects"** tab at the top
2. You'll see a connection form

#### 5a. Enter Your Database Details:
```
Server Name:    localhost           (or YOUR-SERVER\INSTANCE)
Database Name:  YourDatabaseName    (your actual database)
☑ Use Windows Authentication        (or uncheck for SQL Auth)
```

#### 5b. Click "Test Connection"
- ✅ **Success?** You'll see: "● Connected to YourDatabase"
- ❌ **Failed?** See troubleshooting below

#### 5c. If Connected - Try a Search:
```
Search Keyword:  SELECT
☑ All Objects
```
Click "Search Database"

#### 5d. View Results:
- You'll see all stored procedures, views, etc. containing "SELECT"
- Each result is expandable
- Shows line numbers where keyword appears

---

## 🎉 The Magic - Connection Auto-Save

### Try This:
1. Enter server and database name
2. Test connection
3. **Close your browser**
4. **Reopen** http://localhost:5000
5. Click "Database Objects" tab
6. **Your server and database names are still there!** ✨

This works because the tool saves to browser's localStorage.

---

## ⚠️ Troubleshooting

### Issue: "ODBC Driver not found"
**Solution:**
1. Download: [ODBC Driver 17 for SQL Server](https://docs.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server)
2. Install it
3. Restart the app
4. Try again

### Issue: "pyodbc not found"
**Solution:**
```powershell
pip install pyodbc
```

### Issue: "Login failed for user"
**Solutions:**
- Verify SQL Server is running
- Check username/password
- Ensure SQL Server is in "Mixed Mode" authentication
- Verify user has database access permissions

### Issue: "Server not found"
**Solutions:**
- Check server name (include instance: `SERVER\SQLEXPRESS`)
- Verify SQL Server is running
- Check firewall allows port 1433
- Enable TCP/IP in SQL Server Configuration Manager

### Issue: Connection settings not saving
**Solutions:**
- Check browser allows localStorage
- Try different browser
- Check browser isn't in Private/Incognito mode

---

## 📋 Quick Checklist

Before you start:
- [ ] Python installed
- [ ] SQL Server accessible
- [ ] Know your server name
- [ ] Know your database name
- [ ] Have database permissions

After installation:
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] App starts without errors (`python app.py`)
- [ ] Browser opens to http://localhost:5000
- [ ] See two tabs: Code Files and Database Objects

Test Code Files:
- [ ] Can update base directory
- [ ] Can see applications list
- [ ] Can search for keyword
- [ ] Results appear correctly

Test Database:
- [ ] Can enter server/database name
- [ ] Connection test succeeds
- [ ] Search form appears
- [ ] Can search for keyword
- [ ] Results appear correctly
- [ ] Server/database remembered on refresh

---

## 🎓 Learning Resources

### Quick Start:
👉 **QUICK_START.md** - Read this first!

### Detailed Guide:
👉 **DATABASE_SEARCH_GUIDE.md** - Everything about database search

### Visual Reference:
👉 **VISUAL_GUIDE.md** - See what the UI looks like

### Implementation Details:
👉 **IMPLEMENTATION_COMPLETE.md** - Technical details

---

## 💡 Example Usage

### Example 1: Find where "UserID" is used in database
```
1. Database Objects tab
2. Connect to database
3. Search: UserID
4. Select: All Objects
5. Click Search
6. Review which stored procedures use it
```

### Example 2: Rename "OldName" to "NewName" in procedures
```
1. Database Objects tab
2. Search: OldName
3. Select: Stored Procedures
4. Review results
5. Enter replacement: NewName
6. Select procedures to update
7. Click "Replace in Database"
8. Confirm warning
9. Done! ✅
```

### Example 3: Search both code and database
```
1. Code Files tab → Search for keyword in code
2. Database Objects tab → Search same keyword in DB
3. Compare where it's used
4. Update both if needed
```

---

## 🎯 Key Features You Got

### Code Files Tab:
✅ Search across multiple applications  
✅ Case-sensitive option  
✅ Pagination for large results  
✅ Open in VS Code (double-click)  
✅ Selective replacement  

### Database Objects Tab (NEW!):
✅ **Auto-save connection settings**  
✅ Test connection  
✅ Search stored procedures  
✅ Search views  
✅ Search functions  
✅ Search triggers  
✅ Search table/column names  
✅ Replace in procedures & views  
✅ Safety warnings  

---

## 🔐 Security Notes

### What's Saved:
- ✅ Server name (in browser only)
- ✅ Database name (in browser only)
- ✅ Authentication type (in browser only)

### What's NOT Saved:
- ❌ Passwords (security!)
- ❌ Connection string (session only)
- ❌ Search results (cleared on refresh)

---

## 🆘 Need Help?

### Error Messages:
1. Check Python console output
2. Check browser console (F12)
3. Look for detailed error messages

### Connection Issues:
- Review Troubleshooting section above
- Check DATABASE_SEARCH_GUIDE.md
- Verify SQL Server is running
- Test connection with another tool first

### Feature Questions:
- Check QUICK_START.md
- Check DATABASE_SEARCH_GUIDE.md
- Check code comments in app.py

---

## 🎊 You're Ready!

### Start Command:
```powershell
python app.py
```

### URL:
```
http://localhost:5000
```

### First Thing to Do:
1. Open the app
2. Click "Database Objects" tab
3. Enter your database details
4. Test connection
5. Start searching!

**Your connection details will be remembered next time!** 🎉

---

## 📞 Quick Reference

| Task | Location | File |
|------|----------|------|
| Start app | Terminal | `python app.py` |
| Search code | Code Files tab | Browser |
| Search DB | Database tab | Browser |
| Connection details | Database tab | Auto-saved in browser |
| Read docs | Root folder | *.md files |
| Backend code | Root folder | app.py, db_search.py |
| Frontend code | templates/ | index.html |

---

## ✨ Final Tips

1. **Always backup** before database replace operations
2. **Test on dev** database first
3. **Start simple** - search before replacing
4. **Review results** - check all matches before replace
5. **Use case-sensitive** when needed for precision

---

## 🎉 Have Fun Searching!

You now have a powerful tool that:
- 🔍 Searches code repositories
- 🗄️ Searches database objects
- 💾 Remembers your settings
- 🔄 Replaces safely
- 📊 Shows clear results

**Go forth and search!** 🚀

---

**Questions? Check the documentation files or review the code comments!**
