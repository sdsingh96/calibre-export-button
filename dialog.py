import os
import json
import csv
import re
from datetime import datetime

from qt.core import (
    QDialog, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QProgressBar,
    QTabWidget, QWidget, QCheckBox, QRadioButton, QButtonGroup, QLineEdit,
    QFileDialog, QMessageBox, QComboBox, Qt, QGroupBox, QGridLayout, QCoreApplication
)

class ExportDialog(QDialog):
    def __init__(self, gui, book_ids, is_device=False):
        super().__init__(gui)
        self.gui = gui
        self.book_ids = book_ids
        self.is_device = is_device
        if not is_device:
            self.db = gui.current_db.new_api
        else:
            self.device_model = gui.current_view().model()
        
        self.setWindowTitle('Export Selected Books/Files')
        self.resize(600, 500)
        
        self.setup_ui()
        
    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(15, 15, 15, 15)
        
        # Header
        header_layout = QHBoxLayout()
        loc_str = "on your connected device" if self.is_device else ""
        header_label = QLabel(f"<b>Export Selected Books</b><br/>Configure export settings for the {len(self.book_ids)} selected books {loc_str}.")
        header_label.setStyleSheet("font-size: 13px;")
        header_layout.addWidget(header_label)
        main_layout.addLayout(header_layout)
        
        # Tabs
        self.tabs = QTabWidget()
        
        # Tab 1: Export List (Metadata & Paths)
        self.tab_list = QWidget()
        self.setup_list_tab()
        self.tabs.addTab(self.tab_list, 'Export List (Metadata & Paths)')
        
        # Tab 2: Export Files (Copy Ebooks)
        self.tab_files = QWidget()
        self.setup_files_tab()
        self.tabs.addTab(self.tab_files, 'Export Book Files (Copy Ebooks)')
        
        main_layout.addWidget(self.tabs)
        
        # Bottom area (Progress bar and Close button)
        bottom_layout = QHBoxLayout()
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setRange(0, len(self.book_ids))
        bottom_layout.addWidget(self.progress_bar)
        
        bottom_layout.addStretch()
        
        self.status_label = QLabel("")
        self.status_label.setStyleSheet("color: #666;")
        bottom_layout.addWidget(self.status_label)
        
        self.btn_close = QPushButton('Close')
        self.btn_close.clicked.connect(self.accept)
        bottom_layout.addWidget(self.btn_close)
        
        main_layout.addLayout(bottom_layout)

    def setup_list_tab(self):
        layout = QVBoxLayout(self.tab_list)
        layout.setSpacing(10)
        
        # Output Format Group
        fmt_group = QGroupBox("Output Format")
        fmt_layout = QHBoxLayout(fmt_group)
        self.btn_grp_format = QButtonGroup(self)
        
        self.radio_json = QRadioButton("JSON")
        self.radio_json.setChecked(True)
        self.radio_json.toggled.connect(self.on_format_changed)
        self.btn_grp_format.addButton(self.radio_json)
        fmt_layout.addWidget(self.radio_json)
        
        self.radio_csv = QRadioButton("CSV (Excel compatible)")
        self.radio_csv.toggled.connect(self.on_format_changed)
        self.btn_grp_format.addButton(self.radio_csv)
        fmt_layout.addWidget(self.radio_csv)
        
        self.radio_txt = QRadioButton("Plain Text (TXT)")
        self.radio_txt.toggled.connect(self.on_format_changed)
        self.btn_grp_format.addButton(self.radio_txt)
        fmt_layout.addWidget(self.radio_txt)
        layout.addWidget(fmt_group)
        
        # Fields Group
        fields_group = QGroupBox("Fields to Include")
        fields_layout = QGridLayout(fields_group)
        
        self.chk_id = QCheckBox("Book ID")
        self.chk_id.setChecked(True)
        fields_layout.addWidget(self.chk_id, 0, 0)
        
        self.chk_title = QCheckBox("Title")
        self.chk_title.setChecked(True)
        fields_layout.addWidget(self.chk_title, 0, 1)
        
        self.chk_authors = QCheckBox("Authors")
        self.chk_authors.setChecked(True)
        fields_layout.addWidget(self.chk_authors, 0, 2)
        
        self.chk_formats = QCheckBox("Formats List")
        self.chk_formats.setChecked(True)
        fields_layout.addWidget(self.chk_formats, 1, 0)
        
        self.chk_paths = QCheckBox("File Paths on Disk")
        self.chk_paths.setChecked(True)
        fields_layout.addWidget(self.chk_paths, 1, 1)
        
        self.chk_tags = QCheckBox("Tags")
        self.chk_tags.setChecked(True)
        fields_layout.addWidget(self.chk_tags, 1, 2)
        
        self.chk_series = QCheckBox("Series")
        fields_layout.addWidget(self.chk_series, 2, 0)
        
        self.chk_publisher = QCheckBox("Publisher")
        fields_layout.addWidget(self.chk_publisher, 2, 1)
        
        self.chk_isbn = QCheckBox("ISBN")
        fields_layout.addWidget(self.chk_isbn, 2, 2)
        layout.addWidget(fields_group)
        
        # CSV options group (hidden by default)
        self.csv_options_group = QGroupBox("CSV Options")
        self.csv_options_group.setEnabled(False)
        csv_options_layout = QHBoxLayout(self.csv_options_group)
        csv_options_layout.addWidget(QLabel("Delimiter:"))
        
        self.combo_delimiter = QComboBox()
        self.combo_delimiter.addItem("Comma (,)", ",")
        self.combo_delimiter.addItem("Semicolon (;)", ";")
        self.combo_delimiter.addItem("Tab (\\t)", "\t")
        csv_options_layout.addWidget(self.combo_delimiter)
        csv_options_layout.addStretch()
        layout.addWidget(self.csv_options_group)
        
        # Destination Path
        dest_group = QGroupBox("Destination")
        dest_layout = QHBoxLayout(dest_group)
        self.txt_list_dest = QLineEdit()
        self.txt_list_dest.setReadOnly(True)
        self.txt_list_dest.setPlaceholderText("Select where to save the exported list...")
        dest_layout.addWidget(self.txt_list_dest)
        
        btn_browse = QPushButton("Browse...")
        btn_browse.clicked.connect(self.browse_list_dest)
        dest_layout.addWidget(btn_browse)
        layout.addWidget(dest_group)
        
        layout.addStretch()
        
        # Export Button
        self.btn_export_list = QPushButton("Export List")
        self.btn_export_list.setStyleSheet("font-weight: bold; padding: 6px;")
        self.btn_export_list.clicked.connect(self.export_list)
        layout.addWidget(self.btn_export_list)

    def setup_files_tab(self):
        layout = QVBoxLayout(self.tab_files)
        layout.setSpacing(10)
        
        # Format Options Group
        fmt_group = QGroupBox("Formats to Export")
        fmt_layout = QGridLayout(fmt_group)
        self.btn_grp_file_fmt = QButtonGroup(self)
        
        self.radio_all_fmts = QRadioButton("Export All Formats (EPUB, PDF, MOBI, etc.)")
        self.radio_all_fmts.setChecked(True)
        self.radio_all_fmts.toggled.connect(self.on_file_format_changed)
        self.btn_grp_file_fmt.addButton(self.radio_all_fmts)
        fmt_layout.addWidget(self.radio_all_fmts, 0, 0, 1, 2)
        
        self.radio_spec_fmt = QRadioButton("Export Specific Format:")
        self.radio_spec_fmt.toggled.connect(self.on_file_format_changed)
        self.btn_grp_file_fmt.addButton(self.radio_spec_fmt)
        fmt_layout.addWidget(self.radio_spec_fmt, 1, 0)
        
        self.combo_spec_fmt = QComboBox()
        self.combo_spec_fmt.addItems(["EPUB", "PDF", "MOBI", "AZW3", "TXT"])
        self.combo_spec_fmt.setEnabled(False)
        fmt_layout.addWidget(self.combo_spec_fmt, 1, 1)
        layout.addWidget(fmt_group)
        
        # Organization Options Group
        org_group = QGroupBox("Directory Organization & Naming")
        org_layout = QVBoxLayout(org_group)
        
        org_layout.addWidget(QLabel("Folder Structure:"))
        self.btn_grp_structure = QButtonGroup(self)
        
        self.radio_struct_flat = QRadioButton("Flat folder (all files in one destination directory)")
        self.radio_struct_flat.setChecked(True)
        self.btn_grp_structure.addButton(self.radio_struct_flat)
        org_layout.addWidget(self.radio_struct_flat)
        
        self.radio_struct_author = QRadioButton("Organize by Author folder (Target/Author/Title - Format)")
        self.btn_grp_structure.addButton(self.radio_struct_author)
        org_layout.addWidget(self.radio_struct_author)
        
        self.radio_struct_calibre = QRadioButton("Replicate Calibre hierarchy (Target/Author/Title (ID)/File)")
        self.btn_grp_structure.addButton(self.radio_struct_calibre)
        org_layout.addWidget(self.radio_struct_calibre)
        
        org_layout.addWidget(QLabel("Filename Template:"))
        self.btn_grp_naming = QButtonGroup(self)
        
        self.radio_name_title_author = QRadioButton("Title - Author")
        self.radio_name_title_author.setChecked(True)
        self.btn_grp_naming.addButton(self.radio_name_title_author)
        org_layout.addWidget(self.radio_name_title_author)
        
        self.radio_name_author_title = QRadioButton("Author - Title")
        self.btn_grp_naming.addButton(self.radio_name_author_title)
        org_layout.addWidget(self.radio_name_author_title)
        
        self.radio_name_title_only = QRadioButton("Title Only")
        self.btn_grp_naming.addButton(self.radio_name_title_only)
        org_layout.addWidget(self.radio_name_title_only)
        
        layout.addWidget(org_group)
        
        # File Handling options
        handling_group = QGroupBox("Options")
        handling_layout = QHBoxLayout(handling_group)
        self.chk_overwrite = QCheckBox("Overwrite existing files")
        self.chk_overwrite.setChecked(True)
        handling_layout.addWidget(self.chk_overwrite)
        layout.addWidget(handling_group)
        
        # Target Directory
        dest_group = QGroupBox("Destination Directory")
        dest_layout = QHBoxLayout(dest_group)
        self.txt_files_dest = QLineEdit()
        self.txt_files_dest.setReadOnly(True)
        self.txt_files_dest.setPlaceholderText("Select target folder where files should be copied...")
        dest_layout.addWidget(self.txt_files_dest)
        
        btn_browse = QPushButton("Browse...")
        btn_browse.clicked.connect(self.browse_files_dest)
        dest_layout.addWidget(btn_browse)
        layout.addWidget(dest_group)
        
        layout.addStretch()
        
        # Export Button
        self.btn_export_files = QPushButton("Export Files")
        self.btn_export_files.setStyleSheet("font-weight: bold; padding: 6px;")
        self.btn_export_files.clicked.connect(self.export_files)
        layout.addWidget(self.btn_export_files)

    def on_format_changed(self):
        is_csv = self.radio_csv.isChecked()
        self.csv_options_group.setEnabled(is_csv)
        
    def on_file_format_changed(self):
        is_specific = self.radio_spec_fmt.isChecked()
        self.combo_spec_fmt.setEnabled(is_specific)

    def browse_list_dest(self):
        if self.radio_json.isChecked():
            filter_str = "JSON Files (*.json)"
            default_ext = "json"
        elif self.radio_csv.isChecked():
            filter_str = "CSV Files (*.csv)"
            default_ext = "csv"
        else:
            filter_str = "Text Files (*.txt)"
            default_ext = "txt"
            
        path, _ = QFileDialog.getSaveFileName(self, "Save Exported List", "", filter_str)
        if path:
            if not path.lower().endswith(f".{default_ext}"):
                path += f".{default_ext}"
            self.txt_list_dest.setText(path)

    def browse_files_dest(self):
        directory = QFileDialog.getExistingDirectory(self, "Select Export Destination Folder")
        if directory:
            self.txt_files_dest.setText(directory)

    def get_selected_metadata_fields(self):
        fields = []
        if self.chk_id.isChecked(): fields.append('id')
        if self.chk_title.isChecked(): fields.append('title')
        if self.chk_authors.isChecked(): fields.append('authors')
        if self.chk_formats.isChecked(): fields.append('formats')
        if self.chk_paths.isChecked(): fields.append('paths')
        if self.chk_tags.isChecked(): fields.append('tags')
        if self.chk_series.isChecked(): fields.append('series')
        if self.chk_publisher.isChecked(): fields.append('publisher')
        if self.chk_isbn.isChecked(): fields.append('isbn')
        return fields

    def clean_filename(self, val):
        if not val:
            return "Unknown"
        # Strip invalid OS characters
        return re.sub(r'[\\/*?:"<>|]', '_', val).strip()

    def get_book_data(self, item, fields):
        data = {}
        if self.is_device:
            # item is a QModelIndex
            row_idx = item.row()
            mi = self.device_model.get_book_display_info(row_idx)
            
            if 'id' in fields:
                data['id'] = getattr(mi, 'id', row_idx)
            if 'title' in fields:
                data['title'] = getattr(mi, 'title', 'Unknown')
            if 'authors' in fields:
                data['authors'] = list(mi.authors) if getattr(mi, 'authors', None) else []
            
            # File paths and format for device
            path = getattr(mi, 'path', '')
            fmts = []
            paths = []
            if path:
                paths.append(path)
                ext = os.path.splitext(path)[1].lstrip('.').upper()
                if ext:
                    fmts.append(ext)
            
            if 'formats' in fields:
                data['formats'] = fmts
            if 'paths' in fields:
                data['paths'] = paths
            if 'tags' in fields:
                data['tags'] = list(mi.tags) if getattr(mi, 'tags', None) else []
            if 'series' in fields:
                data['series'] = getattr(mi, 'series', '')
                if getattr(mi, 'series', None) and getattr(mi, 'series_index', None):
                    data['series_index'] = mi.series_index
            if 'publisher' in fields:
                data['publisher'] = getattr(mi, 'publisher', '')
            if 'isbn' in fields:
                data['isbn'] = getattr(mi, 'isbn', '')
        else:
            # item is a book_id
            book_id = item
            mi = self.db.get_metadata(book_id)
            
            if 'id' in fields:
                data['id'] = book_id
            if 'title' in fields:
                data['title'] = mi.title
            if 'authors' in fields:
                data['authors'] = list(mi.authors) if mi.authors else []
            if 'formats' in fields:
                data['formats'] = list(self.db.formats(book_id)) if self.db.formats(book_id) else []
            if 'paths' in fields:
                paths = []
                fmts = self.db.formats(book_id)
                if fmts:
                    for fmt in fmts:
                        try:
                            path = self.db.format_abspath(book_id, fmt)
                            if path and os.path.exists(path):
                                paths.append(path)
                        except Exception:
                            pass
                data['paths'] = paths
            if 'tags' in fields:
                data['tags'] = list(mi.tags) if mi.tags else []
            if 'series' in fields:
                data['series'] = mi.series if mi.series else ""
                if mi.series and mi.series_index:
                    data['series_index'] = mi.series_index
            if 'publisher' in fields:
                data['publisher'] = mi.publisher if mi.publisher else ""
            if 'isbn' in fields:
                data['isbn'] = mi.isbn if mi.isbn else ""
                
        return data

    def export_list(self):
        dest_path = self.txt_list_dest.text()
        if not dest_path:
            QMessageBox.critical(self, "Error", "Please select a destination file path.")
            return
            
        fields = self.get_selected_metadata_fields()
        if not fields:
            QMessageBox.critical(self, "Error", "Please select at least one field to export.")
            return

        self.btn_export_list.setEnabled(False)
        self.btn_close.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        
        books_data = []
        
        try:
            for i, item in enumerate(self.book_ids):
                self.progress_bar.setValue(i)
                self.status_label.setText(f"Processing book {i+1} of {len(self.book_ids)}...")
                QCoreApplication.processEvents()
                
                book_info = self.get_book_data(item, fields)
                books_data.append(book_info)
                
            self.status_label.setText("Writing file...")
            QCoreApplication.processEvents()
            
            # Format outputs
            if self.radio_json.isChecked():
                with open(dest_path, 'w', encoding='utf-8') as f:
                    json.dump(books_data, f, indent=2, ensure_ascii=False)
                    
            elif self.radio_csv.isChecked():
                delim = self.combo_delimiter.currentData()
                with open(dest_path, 'w', newline='', encoding='utf-8-sig') as f:
                    writer = csv.writer(f, delimiter=delim)
                    # Write header
                    writer.writerow(fields)
                    for data in books_data:
                        row = []
                        for field in fields:
                            val = data.get(field, "")
                            if isinstance(val, list):
                                row.append(" | ".join(map(str, val)))
                            else:
                                row.append(str(val))
                        writer.writerow(row)
                        
            else: # TXT format
                with open(dest_path, 'w', encoding='utf-8') as f:
                    for i, data in enumerate(books_data):
                        f.write(f"Book {i+1}:\n")
                        for field in fields:
                            val = data.get(field, "")
                            if isinstance(val, list):
                                val_str = ", ".join(map(str, val))
                            else:
                                val_str = str(val)
                            f.write(f"  {field.capitalize()}: {val_str}\n")
                        f.write("-" * 50 + "\n")
                        
            QMessageBox.information(self, "Success", f"List successfully exported to:\n{dest_path}")
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to export list: {str(e)}")
        finally:
            self.progress_bar.setVisible(False)
            self.status_label.setText("")
            self.btn_export_list.setEnabled(True)
            self.btn_close.setEnabled(True)

    def export_files(self):
        dest_dir = self.txt_files_dest.text()
        if not dest_dir:
            QMessageBox.critical(self, "Error", "Please select a destination folder.")
            return
            
        if not os.path.exists(dest_dir):
            QMessageBox.critical(self, "Error", "Selected destination folder does not exist.")
            return

        self.btn_export_files.setEnabled(False)
        self.btn_close.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        
        copied_count = 0
        skipped_count = 0
        error_count = 0
        
        try:
            import shutil
            for i, item in enumerate(self.book_ids):
                self.progress_bar.setValue(i)
                
                if self.is_device:
                    row_idx = item.row()
                    mi = self.device_model.get_book_display_info(row_idx)
                    title = getattr(mi, 'title', 'Unknown')
                    authors = getattr(mi, 'authors', None)
                    if isinstance(authors, list):
                        author_name = authors[0] if authors else "Unknown"
                    elif isinstance(authors, str):
                        author_name = authors
                    else:
                        author_name = "Unknown"
                else:
                    book_id = item
                    mi = self.db.get_metadata(book_id)
                    title = mi.title
                    author_name = mi.authors[0] if mi.authors else "Unknown"
                
                title_clean = self.clean_filename(title)
                author_clean = self.clean_filename(author_name)
                
                self.status_label.setText(f"Exporting: {title_clean}...")
                QCoreApplication.processEvents()
                
                # Formats list
                if self.is_device:
                    path = getattr(mi, 'path', '')
                    if not path:
                        skipped_count += 1
                        continue
                    ext = os.path.splitext(path)[1].lstrip('.').upper()
                    fmts = [ext] if ext else []
                else:
                    fmts = self.db.formats(book_id)
                    
                if not fmts:
                    skipped_count += 1
                    continue
                    
                # Format filtering
                if self.radio_spec_fmt.isChecked():
                    target_fmt = self.combo_spec_fmt.currentText().upper()
                    fmts = [f for f in fmts if f.upper() == target_fmt]
                    if not fmts:
                        skipped_count += 1
                        continue
                
                for fmt in fmts:
                    try:
                        # Find original file path if replicate calibre hierarchy or structure needs it
                        if self.is_device:
                            orig_path = getattr(mi, 'path', '')
                            if not orig_path:
                                error_count += 1
                                continue
                        else:
                            orig_path = self.db.format_abspath(book_id, fmt)
                            if not orig_path or not os.path.exists(orig_path):
                                error_count += 1
                                continue
                            
                        # Naming Template
                        ext = fmt.lower()
                        if self.radio_name_title_author.isChecked():
                            filename = f"{title_clean} - {author_clean}.{ext}"
                        elif self.radio_name_author_title.isChecked():
                            filename = f"{author_clean} - {title_clean}.{ext}"
                        else:
                            filename = f"{title_clean}.{ext}"
                            
                        # Folder Structure Layout
                        if self.radio_struct_flat.isChecked():
                            target_sub_dir = dest_dir
                        elif self.radio_struct_author.isChecked():
                            target_sub_dir = os.path.join(dest_dir, author_clean)
                        else: # Replicate Calibre hierarchy Author/Title (ID)
                            if self.is_device:
                                target_sub_dir = os.path.join(dest_dir, author_clean, title_clean)
                                filename = f"{title_clean}.{ext}"
                            else:
                                parent_dir = os.path.dirname(orig_path)
                                title_dir_name = os.path.basename(parent_dir)
                                author_dir_name = os.path.basename(os.path.dirname(parent_dir))
                                target_sub_dir = os.path.join(dest_dir, author_dir_name, title_dir_name)
                                filename = os.path.basename(orig_path)
                            
                        if not os.path.exists(target_sub_dir):
                            os.makedirs(target_sub_dir, exist_ok=True)
                            
                        final_dest_path = os.path.join(target_sub_dir, filename)
                        
                        # Handle collision
                        if os.path.exists(final_dest_path) and not self.chk_overwrite.isChecked():
                            skipped_count += 1
                            continue
                            
                        # Copy format thread-safely or driver-safely
                        if self.is_device:
                            if os.path.exists(orig_path):
                                shutil.copy2(orig_path, final_dest_path)
                            else:
                                # Copy via device manager / device driver
                                device = self.gui.device_manager.device
                                with open(final_dest_path, 'wb') as outfile:
                                    device.get_file(orig_path, outfile)
                        else:
                            self.db.copy_format_to(book_id, fmt, final_dest_path)
                        copied_count += 1
                        
                    except Exception:
                        error_count += 1
                        
            # Final report
            msg = f"Export completed successfully!\n\nCopied: {copied_count} file(s)"
            if skipped_count > 0:
                msg += f"\nSkipped: {skipped_count} file(s) (no matching format or file already exists)"
            if error_count > 0:
                msg += f"\nErrors: {error_count} file(s) failed to copy"
                
            QMessageBox.information(self, "Export Complete", msg)
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"An error occurred during file export: {str(e)}")
        finally:
            self.progress_bar.setVisible(False)
            self.status_label.setText("")
            self.btn_export_files.setEnabled(True)
            self.btn_close.setEnabled(True)
