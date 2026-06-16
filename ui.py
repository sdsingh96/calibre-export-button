from calibre.gui2.actions import InterfaceAction

class ExportInterfaceAction(InterfaceAction):
    name = 'calibre-export-selected'
    
    # action_spec: (text, icon_path, tooltip, keyboard_shortcut)
    # The icon path is relative to the plugin ZIP.
    action_spec = ('Export Selected', 'images/icon.png', 'Export file list or copy ebook files for selected books', None)

    def genesis(self):
        # This method is called once during calibre startup to initialize the plugin.
        # self.qaction is automatically created by calibre based on action_spec.
        self.qaction.triggered.connect(self.show_dialog)

    def show_dialog(self):
        from calibre_plugins.calibre_export_plugin.dialog import ExportDialog
        
        # Determine the current active view
        view = self.gui.current_view()
        is_device = view is not self.gui.library_view
        
        if is_device:
            selected_items = view.selectionModel().selectedRows()
        else:
            selected_items = view.get_selected_ids()
            
        if not selected_items:
            from qt.core import QMessageBox
            msg = 'No books selected on the device. Please select one or more books to export.' if is_device else 'No books selected. Please select one or more books to export.'
            QMessageBox.warning(self.gui, 'No Selection', msg)
            return

        # Instantiate and show our custom dialog with the is_device flag
        d = ExportDialog(self.gui, selected_items, is_device=is_device)
        d.exec()
