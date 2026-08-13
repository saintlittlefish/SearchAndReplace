from flask import Flask, render_template, request, jsonify, session
import os
import re
from pathlib import Path
import mimetypes
import logging
import subprocess
from db_search import DatabaseSearcher, build_sql_server_connection_string

app = Flask(__name__)
app.secret_key = 'search_replace_tool_secret_key_2024'  # For session management

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Default base directory to search
DEFAULT_BASE_DIR = r"C:\Workspaces\Git"

# Max file size to search (10MB)
MAX_FILE_SIZE = 10 * 1024 * 1024

# Limit total results for performance
MAX_RESULTS_PER_APP = 50  # Max files with matches per app
MAX_TOTAL_FILES = 100  # Max total files to return

# File extensions to search (common code files)
SEARCHABLE_EXTENSIONS = {
    '.py', '.js', '.jsx', '.ts', '.tsx', '.java', '.cs', '.cpp', '.c', '.h', '.hpp',
    '.php', '.rb', '.go', '.rs', '.swift', '.kt', '.scala', '.html', '.css', '.scss',
    '.xml', '.json', '.yaml', '.yml', '.md', '.txt', '.sql', '.sh', '.bat', '.ps1',
    '.vue', '.svelte', '.dart', '.r', '.m', '.mm', '.f', '.f90', '.pl', '.lua'
}

def is_binary(file_path):
    """Check if file is binary"""
    try:
        with open(file_path, 'rb') as f:
            chunk = f.read(1024)
            return b'\0' in chunk
    except:
        return True

def get_applications():
    """Get list of applications (subdirectories) in BASE_DIR"""
    try:
        base_dir = session.get('base_dir', DEFAULT_BASE_DIR)
        if not os.path.exists(base_dir):
            logger.error(f"Base directory does not exist: {base_dir}")
            return []
            
        apps = []
        for item in os.listdir(base_dir):
            item_path = os.path.join(base_dir, item)
            if os.path.isdir(item_path):
                apps.append(item)
        return sorted(apps)
    except Exception as e:
        logger.error(f"Error getting applications: {str(e)}")
        return []

def search_in_file(file_path, keyword, case_sensitive=False):
    """Search for keyword in a file and return matches with line numbers"""
    matches = []
    try:
        # Check file size
        if os.path.getsize(file_path) > MAX_FILE_SIZE:
            logger.info(f"Skipping large file: {file_path}")
            return matches
            
        if is_binary(file_path):
            return matches
            
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            for line_num, line in enumerate(f, 1):
                # Limit to first 10,000 lines for performance
                if line_num > 10000:
                    break
                    
                if case_sensitive:
                    if keyword in line:
                        matches.append({
                            'line_number': line_num,
                            'line_content': line.rstrip()[:500],  # Limit line length
                            'column': line.find(keyword)
                        })
                else:
                    if keyword.lower() in line.lower():
                        matches.append({
                            'line_number': line_num,
                            'line_content': line.rstrip()[:500],  # Limit line length
                            'column': line.lower().find(keyword.lower())
                        })
                        
                # Limit matches per file for performance
                if len(matches) >= 100:
                    break
                    
    except Exception as e:
        logger.error(f"Error searching file {file_path}: {str(e)}")
    
    return matches

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/applications', methods=['GET'])
def get_apps():
    """Get list of all applications"""
    apps = get_applications()
    base_dir = session.get('base_dir', DEFAULT_BASE_DIR)
    return jsonify({
        'applications': apps,
        'base_dir': base_dir
    })

@app.route('/api/set-base-dir', methods=['POST'])
def set_base_dir():
    """Set the base directory for searching"""
    try:
        data = request.json
        base_dir = data.get('base_dir', '').strip()
        
        if not base_dir:
            return jsonify({'error': 'Base directory is required'}), 400
        
        # Normalize path
        base_dir = os.path.abspath(base_dir)
        
        # Check if directory exists
        if not os.path.exists(base_dir):
            return jsonify({'error': f'Directory does not exist: {base_dir}'}), 400
        
        if not os.path.isdir(base_dir):
            return jsonify({'error': f'Path is not a directory: {base_dir}'}), 400
        
        # Store in session
        session['base_dir'] = base_dir
        logger.info(f"Base directory set to: {base_dir}")
        
        # Get applications in new directory
        apps = get_applications()
        
        return jsonify({
            'success': True,
            'base_dir': base_dir,
            'applications': apps
        })
        
    except Exception as e:
        logger.error(f"Error setting base directory: {str(e)}", exc_info=True)
        return jsonify({'error': str(e)}), 500

@app.route('/api/search', methods=['POST'])
def search():
    """Search for keyword in specified scope"""
    try:
        data = request.json
        keyword = data.get('keyword', '')
        applications = data.get('applications', [])  # List of app names or ['all']
        case_sensitive = data.get('case_sensitive', False)
        
        # Get base directory from session
        base_dir = session.get('base_dir', DEFAULT_BASE_DIR)
        
        logger.info(f"Search request: keyword='{keyword}', apps={applications}, case_sensitive={case_sensitive}, base_dir={base_dir}")
        
        if not keyword:
            return jsonify({'error': 'Keyword is required'}), 400
        
        results = []
        files_searched = 0
        
        # Determine which directories to search
        if 'all' in applications:
            search_dirs = get_applications()
        else:
            search_dirs = applications
        
        logger.info(f"Searching in {len(search_dirs)} applications")
        
        total_files_with_matches = 0
        
        for app_name in search_dirs:
            # Check if we've hit the limit
            if total_files_with_matches >= MAX_TOTAL_FILES:
                logger.info(f"Reached maximum results limit ({MAX_TOTAL_FILES}), stopping search")
                break
                
            app_path = os.path.join(base_dir, app_name)
            if not os.path.isdir(app_path):
                logger.warning(f"Directory not found: {app_path}")
                continue
            
            logger.info(f"Searching in: {app_name}")
            
            app_results = {
                'application': app_name,
                'files': []
            }
            
            # Walk through directory
            for root, dirs, files in os.walk(app_path):
                # Check limits
                if len(app_results['files']) >= MAX_RESULTS_PER_APP:
                    logger.info(f"Reached limit for {app_name}, moving to next app")
                    break
                    
                # Skip common directories
                dirs[:] = [d for d in dirs if d not in {'.git', 'node_modules', '__pycache__', 
                                                         'bin', 'obj', 'dist', 'build', '.venv', 
                                                         'venv', 'vendor', 'target', '.vs', '.idea',
                                                         'packages', 'lib', 'libs', '.next', 'coverage'}]
                
                for file in files:
                    # Check limits
                    if len(app_results['files']) >= MAX_RESULTS_PER_APP:
                        break
                        
                    file_path = os.path.join(root, file)
                    file_ext = os.path.splitext(file)[1].lower()
                    
                    # Check if file extension is searchable
                    if file_ext in SEARCHABLE_EXTENSIONS:
                        files_searched += 1
                        
                        # Log progress every 100 files
                        if files_searched % 100 == 0:
                            logger.info(f"Searched {files_searched} files...")
                        
                        matches = search_in_file(file_path, keyword, case_sensitive)
                        
                        if matches:
                            relative_path = os.path.relpath(file_path, base_dir)
                            app_results['files'].append({
                                'file_path': relative_path,
                                'full_path': file_path,
                                'matches': matches,
                                'match_count': len(matches)
                            })
                            total_files_with_matches += 1
            
            if app_results['files']:
                results.append(app_results)
                logger.info(f"Found {len(app_results['files'])} files in {app_name}")
        
        logger.info(f"Search complete: {files_searched} files searched, {len(results)} apps with results")
        
        # Add warning if limits were reached
        warning = None
        if total_files_with_matches >= MAX_TOTAL_FILES:
            warning = f"Results limited to {MAX_TOTAL_FILES} files. Refine your search for more specific results."
        
        return jsonify({
            'results': results, 
            'files_searched': files_searched,
            'warning': warning
        })
        
    except Exception as e:
        logger.error(f"Search error: {str(e)}", exc_info=True)
        return jsonify({'error': str(e)}), 500

@app.route('/api/open-in-vscode', methods=['POST'])
def open_in_vscode():
    """Open file in Visual Studio Code at specific line"""
    try:
        data = request.json
        file_path = data.get('file_path', '')
        line_number = data.get('line_number', 1)
        column = data.get('column', 1)
        
        if not file_path:
            return jsonify({'error': 'File path is required'}), 400
        
        if not os.path.exists(file_path):
            return jsonify({'error': f'File not found: {file_path}'}), 404
        
        # VS Code command: code --goto "file:line:column"
        goto_arg = f"{file_path}:{line_number}:{column}"
        
        logger.info(f"Opening in VS Code: {goto_arg}")
        
        # Try to open with VS Code
        try:
            # Check if 'code' command is available
            subprocess.run(['code', '--goto', goto_arg], 
                          check=False,
                          stdout=subprocess.PIPE, 
                          stderr=subprocess.PIPE,
                          timeout=5)
            
            return jsonify({
                'success': True,
                'message': f'Opened {os.path.basename(file_path)} in VS Code'
            })
            
        except FileNotFoundError:
            # 'code' command not found, try alternative paths
            vscode_paths = [
                r'C:\Program Files\Microsoft VS Code\Code.exe',
                r'C:\Program Files (x86)\Microsoft VS Code\Code.exe',
                os.path.expanduser(r'~\AppData\Local\Programs\Microsoft VS Code\Code.exe')
            ]
            
            for vscode_path in vscode_paths:
                if os.path.exists(vscode_path):
                    subprocess.Popen([vscode_path, '--goto', goto_arg],
                                   stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE)
                    return jsonify({
                        'success': True,
                        'message': f'Opened {os.path.basename(file_path)} in VS Code'
                    })
            
            return jsonify({
                'error': 'VS Code not found. Please ensure VS Code is installed and "code" command is available in PATH.'
            }), 500
            
    except subprocess.TimeoutExpired:
        return jsonify({
            'error': 'VS Code launch timed out'
        }), 500
    except Exception as e:
        logger.error(f"Error opening file in VS Code: {str(e)}", exc_info=True)
        return jsonify({'error': str(e)}), 500

@app.route('/api/replace', methods=['POST'])
def replace():
    """Replace occurrences in specified files"""
    data = request.json
    replacements = data.get('replacements', [])  # List of {file_path, line_numbers, old_text, new_text}
    
    results = {
        'success': [],
        'errors': []
    }
    
    for replacement in replacements:
        file_path = replacement['file_path']
        old_keyword = replacement['old_keyword']
        new_keyword = replacement['new_keyword']
        line_numbers = set(replacement.get('line_numbers', []))  # Specific lines to replace
        case_sensitive = replacement.get('case_sensitive', False)
        
        try:
            # Read file
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
            
            # Replace in specified lines
            modified = False
            for i, line in enumerate(lines, 1):
                if not line_numbers or i in line_numbers:
                    if case_sensitive:
                        if old_keyword in line:
                            lines[i-1] = line.replace(old_keyword, new_keyword)
                            modified = True
                    else:
                        # Case insensitive replace
                        pattern = re.compile(re.escape(old_keyword), re.IGNORECASE)
                        new_line = pattern.sub(new_keyword, line)
                        if new_line != line:
                            lines[i-1] = new_line
                            modified = True
            
            # Write back if modified
            if modified:
                with open(file_path, 'w', encoding='utf-8', errors='ignore') as f:
                    f.writelines(lines)
                
                results['success'].append({
                    'file_path': file_path,
                    'message': 'Successfully replaced'
                })
            else:
                results['success'].append({
                    'file_path': file_path,
                    'message': 'No changes needed'
                })
                
        except Exception as e:
            results['errors'].append({
                'file_path': file_path,
                'error': str(e)
            })
    
    return jsonify(results)

@app.route('/api/database/test-connection', methods=['POST'])
def test_db_connection():
    """Test database connection"""
    try:
        data = request.json
        server = data.get('server', '')
        database = data.get('database', '')
        username = data.get('username', '')
        password = data.get('password', '')
        use_windows_auth = data.get('use_windows_auth', False)
        
        if not server or not database:
            return jsonify({'error': 'Server and database are required'}), 400
        
        # Build connection string
        if use_windows_auth:
            conn_str = build_sql_server_connection_string(
                server, database, trusted_connection=True
            )
        else:
            if not username:
                return jsonify({'error': 'Username is required for SQL authentication'}), 400
            conn_str = build_sql_server_connection_string(
                server, database, username, password
            )
        
        # Test connection
        db_searcher = DatabaseSearcher(conn_str)
        result = db_searcher.test_connection()
        
        if result.get('success'):
            # Store connection in session
            session['db_connection'] = {
                'server': server,
                'database': database,
                'username': username if not use_windows_auth else None,
                'password': password if not use_windows_auth else None,
                'use_windows_auth': use_windows_auth,
                'conn_str': conn_str
            }
            logger.info(f"Database connection successful: {database} on {server}")
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Database connection test error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/database/search', methods=['POST'])
def search_database():
    """Search in database objects"""
    try:
        data = request.json
        keyword = data.get('keyword', '')
        case_sensitive = data.get('case_sensitive', False)
        search_types = data.get('search_types', ['all'])  # stored_procedures, views, functions, triggers, table_columns
        
        if not keyword:
            return jsonify({'error': 'Keyword is required'}), 400
        
        # Get connection from session
        db_connection = session.get('db_connection')
        if not db_connection:
            return jsonify({'error': 'No database connection configured. Please test connection first.'}), 400
        
        conn_str = db_connection.get('conn_str')
        db_searcher = DatabaseSearcher(conn_str)
        
        logger.info(f"Searching database for keyword: '{keyword}'")
        
        # Perform search based on selected types
        if 'all' in search_types:
            results = db_searcher.search_all_objects(keyword, case_sensitive)
        else:
            results = {}
            if not db_searcher.connect():
                return jsonify({'error': 'Failed to connect to database'}), 500
            
            try:
                if 'stored_procedures' in search_types:
                    results['stored_procedures'] = db_searcher.search_in_stored_procedures(keyword, case_sensitive)
                if 'views' in search_types:
                    results['views'] = db_searcher.search_in_views(keyword, case_sensitive)
                if 'functions' in search_types:
                    results['functions'] = db_searcher.search_in_functions(keyword, case_sensitive)
                if 'triggers' in search_types:
                    results['triggers'] = db_searcher.search_in_triggers(keyword, case_sensitive)
                if 'table_columns' in search_types:
                    results['table_columns'] = db_searcher.search_in_table_column_names(keyword, case_sensitive)
            finally:
                db_searcher.disconnect()
        
        # Calculate totals
        total_matches = sum(len(v) for k, v in results.items() if k != 'error')
        
        return jsonify({
            'results': results,
            'total_matches': total_matches,
            'database': db_connection.get('database'),
            'server': db_connection.get('server')
        })
        
    except Exception as e:
        logger.error(f"Database search error: {str(e)}", exc_info=True)
        return jsonify({'error': str(e)}), 500

@app.route('/api/database/replace', methods=['POST'])
def replace_in_database():
    """Replace keyword in database objects"""
    try:
        data = request.json
        replacements = data.get('replacements', [])  # List of objects to replace
        old_keyword = data.get('old_keyword', '')
        new_keyword = data.get('new_keyword', '')
        case_sensitive = data.get('case_sensitive', False)
        
        if not old_keyword or not new_keyword:
            return jsonify({'error': 'Both old and new keywords are required'}), 400
        
        # Get connection from session
        db_connection = session.get('db_connection')
        if not db_connection:
            return jsonify({'error': 'No database connection configured'}), 400
        
        conn_str = db_connection.get('conn_str')
        db_searcher = DatabaseSearcher(conn_str)
        
        if not db_searcher.connect():
            return jsonify({'error': 'Failed to connect to database'}), 500
        
        results = {
            'success': [],
            'errors': []
        }
        
        try:
            for item in replacements:
                object_type = item.get('object_type')
                schema = item.get('schema')
                name = item.get('name')
                
                try:
                    if object_type == 'Stored Procedure':
                        result = db_searcher.replace_in_stored_procedure(
                            schema, name, old_keyword, new_keyword, case_sensitive
                        )
                    elif object_type == 'View':
                        result = db_searcher.replace_in_view(
                            schema, name, old_keyword, new_keyword, case_sensitive
                        )
                    elif object_type in ['Function', 'Trigger']:
                        result = {'success': False, 'error': f'{object_type} replacement not yet implemented'}
                    elif object_type in ['Table Name', 'Column Names']:
                        result = {'success': False, 'error': 'Table/column rename requires manual ALTER statements'}
                    else:
                        result = {'success': False, 'error': f'Unknown object type: {object_type}'}
                    
                    if result.get('success'):
                        results['success'].append({
                            'object': f"{schema}.{name}",
                            'type': object_type,
                            'message': result.get('message', 'Success')
                        })
                    else:
                        results['errors'].append({
                            'object': f"{schema}.{name}",
                            'type': object_type,
                            'error': result.get('error', 'Unknown error')
                        })
                        
                except Exception as e:
                    results['errors'].append({
                        'object': f"{schema}.{name}",
                        'type': object_type,
                        'error': str(e)
                    })
            
            return jsonify(results)
            
        finally:
            db_searcher.disconnect()
        
    except Exception as e:
        logger.error(f"Database replace error: {str(e)}", exc_info=True)
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
