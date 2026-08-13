# Search & Replace Tool

A web-based application to search and replace keywords across multiple Git repositories.

## Features

- 🔍 **Smart Search**: Search for any keyword across all or specific applications
- 📁 **Application Scoping**: Select specific applications or search all at once
- 🎯 **Case Sensitivity**: Optional case-sensitive search
- ✏️ **Individual/Batch Replace**: Replace occurrences individually or in batch
- 🚫 **Exclude from Batch**: Deselect specific occurrences you don't want to replace
- 📊 **Results Grouping**: Results grouped by application when searching all apps
- 💾 **File Type Support**: Supports common code file types (Python, JavaScript, Java, C#, etc.)

## Installation

1. **Install Python** (if not already installed)
   - Download from [python.org](https://www.python.org/downloads/)
   - Make sure Python 3.8+ is installed

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. **Start the Application**
   ```bash
   python app.py
   ```

2. **Open Browser**
   - Navigate to: `http://localhost:5000`

3. **Search for Keywords**
   - Enter your search keyword
   - Select application(s) or choose "All Applications"
   - Optionally enable case-sensitive search
   - Click "Search"

4. **Replace Occurrences**
   - After search results appear, enter replacement text
   - Use "Select All" or manually check specific occurrences
   - Click "Replace Selected" to perform the replacement
   - Confirm the operation

## Configuration

### Change Base Directory

Edit `app.py` and modify the `BASE_DIR` variable:

```python
BASE_DIR = r"C:\Your\Custom\Path"
```

### Add More File Extensions

Edit the `SEARCHABLE_EXTENSIONS` set in `app.py`:

```python
SEARCHABLE_EXTENSIONS = {
    '.py', '.js', '.ts', '.java', '.cs',
    # Add more extensions here
    '.your_extension'
}
```

### Exclude Directories

The tool automatically excludes common directories like `.git`, `node_modules`, etc.
To exclude more directories, modify the `os.walk` section in `app.py`:

```python
dirs[:] = [d for d in dirs if d not in {'.git', 'node_modules', 'your_dir'}]
```

## Safety Features

- **Binary File Protection**: Automatically skips binary files
- **Confirmation Dialog**: Asks for confirmation before batch replace
- **Line-Specific Replace**: Only replaces in selected lines
- **Error Handling**: Reports which files succeeded or failed

## Tips

- **Use Case-Sensitive**: Enable when searching for variables with specific casing
- **Preview Before Replace**: Review all matches before performing replacement
- **Exclude Specific Matches**: Uncheck matches you want to keep unchanged
- **Search History**: The keyword remains after search, making multiple replacements easier

## Troubleshooting

### Port Already in Use
If port 5000 is busy, change it in `app.py`:
```python
app.run(debug=True, port=5001)  # Change to any available port
```

### Permission Errors
- Make sure you have write permissions to the files/directories
- Run the application with appropriate user permissions

### No Results Found
- Check if the base directory path is correct
- Verify the applications exist in the base directory
- Ensure file extensions are in the searchable list

## Technical Details

- **Backend**: Python Flask
- **Frontend**: HTML, CSS, JavaScript
- **Search Method**: Line-by-line text search with regex support
- **File Handling**: UTF-8 encoding with error handling

## License

MIT License - Feel free to modify and use as needed.
