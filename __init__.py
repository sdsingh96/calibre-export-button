from calibre.customize import InterfaceActionBase

class ExportSelectedPlugin(InterfaceActionBase):
    name                    = 'Export Selected Books'
    description             = 'Export a list of selected books/files (TXT/CSV/JSON) or copy the book files to a chosen directory.'
    supported_platforms     = ['windows', 'osx', 'linux']
    author                  = 'Antigravity AI'
    version                 = (1, 0, 0)
    minimum_calibre_version = (5, 0, 0)

    # Point to the class that actually implements the UI action logic.
    # Format: package.module:class
    actual_plugin           = 'calibre_plugins.calibre_export_plugin.ui:ExportInterfaceAction'

    def is_customizable(self):
        return False
