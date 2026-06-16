import os
import zipfile

def make_plugin():
    # Base directory where this script resides
    plugin_dir = os.path.dirname(os.path.abspath(__file__))
    zip_path = os.path.join(plugin_dir, 'calibre-export-plugin.zip')
    
    # List of files to package in the root and subdirectories of the zip
    include_files = [
        '__init__.py',
        'ui.py',
        'dialog.py',
        'plugin-import-name-calibre_export_plugin.txt',
        os.path.join('images', 'icon.png')
    ]
    
    print(f"Packaging plugin files into: {zip_path}")
    
    # Write files to ZIP
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for rel_path in include_files:
            abs_path = os.path.join(plugin_dir, rel_path)
            if os.path.exists(abs_path):
                print(f"  Adding file: {rel_path}")
                # Keep original layout inside the archive
                zipf.write(abs_path, rel_path)
            else:
                print(f"  Warning: Target file not found: {rel_path}")
                
    print("Plugin package calibre-export-plugin.zip created successfully!")

if __name__ == '__main__':
    make_plugin()
