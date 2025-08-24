# Python 3.13.3
# Standard libraries
import tkinter as tk
from tkinter import filedialog, ttk
import sys
import os  

# Third-party libraries
import sv_ttk
from pypdf import PdfWriter
import pywinstyles


class PDFCombinerApp:
    def __init__(self, root):
        self.root = root
        self.filepaths = []
        self.setup_ui()
        
    
    def setup_ui(self):
        """Setup the UI components."""
        self.root.title("PDF Combiner")
        self.root.minsize(540, 135)
        self.root.grid_columnconfigure(0, weight=1)
        
        # Get the screen width and height
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()

        # Set the maximum size of the window
        self.root.maxsize(screen_width, screen_height)
        
        # Create label with instructions to input files
        self.directory_instruction_label = ttk.Label(self.root, text="Choose the Files to Combine", font=("Arial", 16, "bold"))
        self.directory_instruction_label.grid(row=2, column=0, pady=10)

        # Create a button to pick the files to combine
        self.directory_button = ttk.Button(self.root, text="Select Files", command=self.select_files, style="Accent.TButton")
        self.directory_button.grid(row=3, column=0, pady=10)

        # Treeview for drag-and-drop ordering
        self.tree = ttk.Treeview(self.root, columns=("filename",), show="headings", selectmode="browse")
        self.tree.heading("filename", text=f"0 files selected")
        self.tree.grid(row=5, column=0, pady=10, sticky="nsew")
        self.root.grid_rowconfigure(5, weight=1)

        # Bind drag-and-drop events
        self.tree.bind("<ButtonPress-1>", self.on_tree_click)
        self.tree.bind("<B1-Motion>", self.on_tree_drag)

        self._dragging_item = None

        # Create a button to combine the selected files
        self.directory_button = ttk.Button(self.root, text="Combine Files", command=self.combine_pdfs, style="Accent.TButton")
        self.directory_button.grid(row=6, column=0, pady=10)

        sv_ttk.set_theme("dark")
        self.apply_theme_to_titlebar(self.root)


    def select_files(self):
        """Opens file dialog enabling user to select files."""
        selected_file_paths = filedialog.askopenfilenames(
            title="Select Files",
            filetypes=[("PDF Files", "*.pdf")],
        )
        if selected_file_paths:
            self.filepaths = selected_file_paths

            # Clear any existing items in the Treeview
            for item in self.tree.get_children():
                self.tree.delete(item)

            # Add selected files to the Treeview
            for f in selected_file_paths:
                filename = f.split("/")[-1]  # Extract just the filename
                self.tree.insert("", "end", values=(filename,))

            # Update the tree heading with the count
            self.update_tree_heading()


    def update_tree_heading(self):
        """Update the tree heading with the number of selected files."""
        count = len(self.filepaths)
        if count == 1:
            self.tree.heading("filename", text=f"{count} file selected")
        else:
            self.tree.heading("filename", text=f"{count} files selected")


    def on_tree_click(self, event):
        """Store the item being clicked for drag-and-drop."""
        item = self.tree.identify_row(event.y)
        if item:
            self._dragging_item = item

        # Add a new attribute to track last highlighted item
        self._last_highlight = None


    def on_tree_drag(self, event):
        if not self._dragging_item:
            return

        y = event.y
        target_item = self.tree.identify_row(y)

        # Remove previous highlight
        if self._last_highlight and self._last_highlight != self._dragging_item:
            self.tree.item(self._last_highlight, tags=())
        self._last_highlight = None

        if target_item and target_item != self._dragging_item:
            # Highlight the target row
            self.tree.item(target_item, tags=("highlight",))
            self._last_highlight = target_item

            # Move the item in the Treeview
            index_target = self.tree.index(target_item)
            self.tree.move(self._dragging_item, "", index_target)

        # Bind a tag style for highlighting
        self.tree.tag_configure("highlight", background="#444444")  # Dark gray highlight
        

    def combine_pdfs(self):
        """Combine the selected PDF files into a single PDF."""
        merger = PdfWriter()
        filename_paths = []

        for item in self.tree.get_children():
            filename = self.tree.item(item, "values")[0]

            for path in self.filepaths:
                if path.endswith(filename):
                    filename_paths.append(path)
                    merger.append(path)
                    break

        # Get the Downloads folder path
        downloads_folder = os.path.join(os.path.expanduser("~"), "Downloads")
        output_path = os.path.join(downloads_folder, "combined.pdf")

        # Write the combined PDF to the Downloads folder
        merger.write(output_path)
        merger.close()

        # Notify the user
        print(f"PDF successfully saved to {output_path}")


    def apply_theme_to_titlebar(self, root):
        """Sets tkinter titlebar to black on Windows 10 (https://github.com/rdbende/Sun-Valley-ttk-theme).
        
        Arguments:
        root -- tkinter window object
        """
        version = sys.getwindowsversion()

        if version.major == 10 and version.build >= 22000:
            # Set the title bar color to the background color on Windows 11 for better appearance
            pywinstyles.change_header_color(root, "#1c1c1c" if sv_ttk.get_theme() == "dark" else "#fafafa")
        elif version.major == 10:
            pywinstyles.apply_style(root, "dark" if sv_ttk.get_theme() == "dark" else "normal")

            # A hacky way to update the title bar's color on Windows 10 (it doesn't update instantly like on Windows 11)
            root.wm_attributes("-alpha", 0.99)
            root.wm_attributes("-alpha", 1)
            
            
if __name__ == "__main__":
    root = tk.Tk()
    app = PDFCombinerApp(root)
    root.mainloop()
