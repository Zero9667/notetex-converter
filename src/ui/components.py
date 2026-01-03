"""
Reusable UI components for CustomTkinter
"""

import customtkinter as ctk
from typing import Optional


class LogConsole(ctk.CTkFrame):
    """Scrollable log console with color-coded messages"""
    
    def __init__(self, parent):
        super().__init__(parent)
        
        # Title
        title = ctk.CTkLabel(self, text="Console Log", font=ctk.CTkFont(weight="bold"))
        title.pack(pady=5)
        
        # Scrollable text box
        self.textbox = ctk.CTkTextbox(
            self,
            height=300,
            wrap="word",
            state="disabled"
        )
        self.textbox.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Configure tags for colors
        self.textbox.tag_config("info", foreground="#FFFFFF")
        self.textbox.tag_config("success", foreground="#00FF00")
        self.textbox.tag_config("warning", foreground="#FFA500")
        self.textbox.tag_config("error", foreground="#FF0000")
    
    def add_message(self, message: str, level: str = "info"):
        """Add a message to the console"""
        self.textbox.configure(state="normal")
        
        # Add timestamp
        from datetime import datetime
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # Add message with color
        self.textbox.insert("end", f"[{timestamp}] {message}\n", level)
        
        # Auto-scroll to bottom
        self.textbox.see("end")
        
        self.textbox.configure(state="disabled")
    
    def clear(self):
        """Clear all messages"""
        self.textbox.configure(state="normal")
        self.textbox.delete("1.0", "end")
        self.textbox.configure(state="disabled")


class ProgressFrame(ctk.CTkFrame):
    """Progress bar with percentage label"""
    
    def __init__(self, parent):
        super().__init__(parent)
        
        # Progress bar
        self.progressbar = ctk.CTkProgressBar(self, width=400)
        self.progressbar.set(0)
        self.progressbar.pack(pady=10)
        
        # Percentage label
        self.label = ctk.CTkLabel(self, text="0%")
        self.label.pack()
    
    def set_progress(self, value: float):
        """
        Set progress value
        
        Args:
            value: Progress from 0.0 to 1.0
        """
        self.progressbar.set(value)
        self.label.configure(text=f"{value*100:.1f}%")
    
    def reset(self):
        """Reset progress to 0"""
        self.set_progress(0)


class SettingsFrame(ctk.CTkFrame):
    """Settings panel for API key and options"""
    
    def __init__(self, parent):
        super().__init__(parent)
        
        # Title
        title = ctk.CTkLabel(
            self, 
            text="Settings", 
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title.grid(row=0, column=0, columnspan=2, pady=10, sticky="w")
        
        # API Key
        ctk.CTkLabel(self, text="Mistral API Key:").grid(
            row=1, column=0, padx=10, pady=5, sticky="w"
        )
        self.api_key_entry = ctk.CTkEntry(self, width=300, show="*")
        self.api_key_entry.grid(row=1, column=1, padx=10, pady=5, sticky="ew")
        
        # Output formats
        ctk.CTkLabel(self, text="Output Formats:").grid(
            row=2, column=0, padx=10, pady=5, sticky="w"
        )
        
        formats_frame = ctk.CTkFrame(self)
        formats_frame.grid(row=2, column=1, padx=10, pady=5, sticky="w")
        
        self.format_latex = ctk.CTkCheckBox(formats_frame, text="LaTeX")
        self.format_latex.select()  # Default selected
        self.format_latex.pack(side="left", padx=5)
        
        self.format_md = ctk.CTkCheckBox(formats_frame, text="Markdown")
        self.format_md.pack(side="left", padx=5)
        
        self.format_docx = ctk.CTkCheckBox(formats_frame, text="Word")
        self.format_docx.pack(side="left", padx=5)
        
        # Page range
        ctk.CTkLabel(self, text="Page Range:").grid(
            row=3, column=0, padx=10, pady=5, sticky="w"
        )
        
        range_frame = ctk.CTkFrame(self)
        range_frame.grid(row=3, column=1, padx=10, pady=5, sticky="w")
        
        ctk.CTkLabel(range_frame, text="From:").pack(side="left", padx=5)
        self.start_page = ctk.CTkEntry(range_frame, width=60)
        self.start_page.insert(0, "1")
        self.start_page.pack(side="left", padx=5)
        
        ctk.CTkLabel(range_frame, text="To:").pack(side="left", padx=5)
        self.end_page = ctk.CTkEntry(range_frame, width=60)
        self.end_page.insert(0, "")  # Empty = all pages
        self.end_page.pack(side="left", padx=5)
        
        # Options
        ctk.CTkLabel(self, text="Options:").grid(
            row=4, column=0, padx=10, pady=5, sticky="w"
        )
        
        options_frame = ctk.CTkFrame(self)
        options_frame.grid(row=4, column=1, padx=10, pady=5, sticky="w")
        
        self.skip_refinement = ctk.CTkCheckBox(
            options_frame, 
            text="Skip LaTeX refinement (faster)"
        )
        self.skip_refinement.pack(side="left", padx=5)
        
        self.use_cache = ctk.CTkCheckBox(
            options_frame,
            text="Use cache"
        )
        self.use_cache.select()  # Default enabled
        self.use_cache.pack(side="left", padx=5)
        
        # Make column 1 expandable
        self.grid_columnconfigure(1, weight=1)
    
    def get_api_key(self) -> str:
        """Get API key from entry"""
        return self.api_key_entry.get().strip()
    
    def set_api_key(self, api_key: str):
        """Set API key in entry"""
        self.api_key_entry.delete(0, "end")
        self.api_key_entry.insert(0, api_key)
    
    def get_selected_formats(self) -> list:
        """Get list of selected output formats"""
        formats = []
        if self.format_latex.get():
            formats.append('tex')
        if self.format_md.get():
            formats.append('md')
        if self.format_docx.get():
            formats.append('docx')
        return formats
    
    def get_page_range(self) -> tuple:
        """Get page range (start, end)"""
        try:
            start = int(self.start_page.get())
        except ValueError:
            start = 1
        
        try:
            end_str = self.end_page.get().strip()
            end = int(end_str) if end_str else None
        except ValueError:
            end = None
        
        return start, end
