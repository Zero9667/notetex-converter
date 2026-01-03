"""
Main application window using CustomTkinter
"""

import customtkinter as ctk
import threading
import logging
from pathlib import Path
from tkinter import filedialog, messagebox

# Relative imports
from ..backend.conversion_manager import ConversionManager, ConversionConfig
from ..utils.config_manager import ConfigManager
from .components import LogConsole, ProgressFrame, SettingsFrame

logger = logging.getLogger(__name__)

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class NoteTezApp(ctk.CTk):
    """Main application window"""
    
    def __init__(self):
        super().__init__()
        
        # Window setup
        self.title("NoteTex Converter")
        self.geometry("1100x800")
        
        # Minimum size to ensure UI remains usable
        self.minsize(800, 600)
        
        # Configure grid layout (1x2)
        # Column 0: Sidebar (fixed width)
        # Column 1: Main content area (expandable)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Config
        self.config_mgr = ConfigManager()
        self.conversion_thread = None
        self.pdf_path = None
        
        # Build UI
        self._create_widgets()
        
        # Load saved settings
        self._load_settings()
        
        logger.info("Application initialized")
    
    def _create_widgets(self):
        """Build the UI layout using a sidebar, scrollable content, and fixed footer"""
        
        # ============================================================
        # 1. SIDEBAR (Column 0, fixed)
        # ============================================================
        self.sidebar_frame = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(4, weight=1) # Spacer pushes content up/down

        # Logo / Title
        self.logo_label = ctk.CTkLabel(
            self.sidebar_frame, 
            text="NoteTex\nConverter", 
            font=ctk.CTkFont(size=20, weight="bold")
        )
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))

        # Sidebar Buttons
        self.sidebar_btn_home = ctk.CTkButton(
            self.sidebar_frame, 
            text="Home (Reset)", 
            fg_color="transparent", 
            border_width=2, 
            text_color=("gray10", "#DCE4EE"),
            command=self._reset_ui
        )
        self.sidebar_btn_home.grid(row=1, column=0, padx=20, pady=10)
        
        self.sidebar_btn_help = ctk.CTkButton(
            self.sidebar_frame, 
            text="Help & Guide", 
            fg_color="transparent", 
            border_width=2, 
            text_color=("gray10", "#DCE4EE"),
            command=self._show_help
        )
        self.sidebar_btn_help.grid(row=2, column=0, padx=20, pady=10)

        # Appearance Mode
        self.appearance_mode_label = ctk.CTkLabel(
            self.sidebar_frame, 
            text="Appearance Mode:", 
            anchor="w"
        )
        self.appearance_mode_label.grid(row=5, column=0, padx=20, pady=(10, 0))
        
        self.appearance_mode_optionemenu = ctk.CTkOptionMenu(
            self.sidebar_frame, 
            values=["Light", "Dark", "System"],
            command=self._change_appearance_mode
        )
        self.appearance_mode_optionemenu.grid(row=6, column=0, padx=20, pady=(10, 20))

        # ============================================================
        # 2. RIGHT PANEL CONTAINER (Column 1)
        # Contains: Scrollable Area (Top) + Fixed Footer (Bottom)
        # ============================================================
        self.right_panel = ctk.CTkFrame(self, fg_color="transparent")
        self.right_panel.grid(row=0, column=1, sticky="nsew", padx=0, pady=0)
        
        # Right Panel Layout:
        # Row 0: Scrollable content (Header, Settings, Log) -> weight=1 (expands)
        # Row 1: Fixed Footer (Action Buttons) -> weight=0 (fixed height)
        self.right_panel.grid_rowconfigure(0, weight=1)
        self.right_panel.grid_columnconfigure(0, weight=1)

        # --- A. SCROLLABLE CONTENT AREA (Row 0) ---
        self.scrollable_frame = ctk.CTkScrollableFrame(self.right_panel, label_text="")
        self.scrollable_frame.grid(row=0, column=0, sticky="nsew", padx=20, pady=(20, 0))
        
        # -- Content inside the scrollable area --
        
        # Header
        header_frame = ctk.CTkFrame(self.scrollable_frame, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 15))
        
        title = ctk.CTkLabel(
            header_frame,
            text="📝 Dashboard",
            font=ctk.CTkFont(size=24, weight="bold"),
            anchor="w"
        )
        title.pack(side="left")

        # Settings frame
        self.settings_frame = SettingsFrame(self.scrollable_frame)
        self.settings_frame.pack(fill="x", pady=10)
        
        # PDF Selection Frame
        pdf_frame = ctk.CTkFrame(self.scrollable_frame)
        pdf_frame.pack(fill="x", pady=10)
        
        # Inner layout for PDF frame
        pdf_inner = ctk.CTkFrame(pdf_frame, fg_color="transparent")
        pdf_inner.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(
            pdf_inner,
            text="📄 PDF Document:",
            font=ctk.CTkFont(weight="bold")
        ).pack(side="left", padx=(5, 10))
        
        self.pdf_label = ctk.CTkLabel(
            pdf_inner,
            text="No PDF selected",
            text_color="gray",
            anchor="w"
        )
        self.pdf_label.pack(side="left", padx=5, fill="x", expand=True)
        
        self.btn_select = ctk.CTkButton(
            pdf_inner,
            text="Browse",
            command=self._select_pdf,
            width=100
        )
        self.btn_select.pack(side="right", padx=5)
        
        # Progress frame
        progress_container = ctk.CTkFrame(self.scrollable_frame)
        progress_container.pack(fill="x", pady=10)
        
        self.progress_frame = ProgressFrame(progress_container)
        self.progress_frame.pack(fill="x", padx=10, pady=10)
        
        # Log Console
        log_container = ctk.CTkFrame(self.scrollable_frame)
        log_container.pack(fill="both", expand=True, pady=10)
        
        self.log_console = LogConsole(log_container)
        self.log_console.pack(fill="both", expand=True, padx=10, pady=10)

        # --- B. FIXED FOOTER (Row 1) ---
        # This frame is outside the scrollable area, so it is always visible at the bottom
        self.footer_frame = ctk.CTkFrame(self.right_panel, fg_color="transparent", height=60)
        self.footer_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=20)
        
        self.btn_clear = ctk.CTkButton(
            self.footer_frame,
            text="Clear Log",
            command=self._clear_log,
            width=100,
            fg_color="gray",
            hover_color="darkgray"
        )
        self.btn_clear.pack(side="left")
        
        self.btn_convert = ctk.CTkButton(
            self.footer_frame,
            text="🚀 Start Conversion",
            command=self._start_conversion,
            height=45,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color="#2CC985",
            hover_color="#25A66A"
        )
        self.btn_convert.pack(side="right", fill="x", expand=True, padx=(20, 0))

    def _load_settings(self):
        """Load saved settings from config"""
        api_key = self.config_mgr.get_api_key()
        if api_key:
            self.settings_frame.set_api_key(api_key)
            logger.info("Loaded saved API key")
            
    def _change_appearance_mode(self, new_appearance_mode: str):
        """Change the application theme"""
        ctk.set_appearance_mode(new_appearance_mode)
        
    def _show_help(self):
        """Show a simple help dialog"""
        messagebox.showinfo(
            "Help", 
            "Select a PDF, choose output formats, and click Start.\n\nMake sure your Mistral API Key is set."
        )

    def _reset_ui(self):
        """Reset the UI to initial state (Home button action)"""
        # Clear file selection
        self.pdf_path = None
        self.pdf_label.configure(text="No PDF selected", text_color="gray")
        
        # Clear log and progress
        self._clear_log()
        
        self.log_console.add_message("ℹ️ Application reset to initial state")

    def _select_pdf(self):
        """Open file dialog to select PDF"""
        filetypes = [
            ("PDF files", "*.pdf"),
            ("All files", "*.*")
        ]
        
        filename = filedialog.askopenfilename(
            title="Select PDF Document",
            filetypes=filetypes
        )
        
        if filename:
            self.pdf_path = Path(filename)
            self.pdf_label.configure(
                text=self.pdf_path.name,
                text_color=("gray10", "#DCE4EE")
            )
            self.log_console.add_message(
                f"✓ Selected: {self.pdf_path.name}",
                "success"
            )
            logger.info(f"PDF selected: {self.pdf_path}")
    
    def _clear_log(self):
        """Clear the log console"""
        self.log_console.clear()
        self.progress_frame.reset()
    
    def _start_conversion(self):
        """Start conversion in background thread"""
        
        # Validate inputs
        if not self.pdf_path:
            messagebox.showwarning(
                "No PDF Selected",
                "Please select a PDF document first."
            )
            self.log_console.add_message("❌ No PDF selected", "error")
            return
        
        if not self.pdf_path.exists():
            messagebox.showerror(
                "File Not Found",
                f"The file '{self.pdf_path}' does not exist."
            )
            self.log_console.add_message("❌ PDF file not found", "error")
            return
        
        api_key = self.settings_frame.get_api_key()
        if not api_key:
            messagebox.showwarning(
                "API Key Required",
                "Please enter your Mistral API key in the settings."
            )
            self.log_console.add_message("❌ API key missing", "error")
            return
        
        # Save API key for future use
        self.config_mgr.set_api_key(api_key)
        
        formats = self.settings_frame.get_selected_formats()
        if not formats:
            messagebox.showwarning(
                "No Format Selected",
                "Please select at least one output format."
            )
            self.log_console.add_message("❌ No output format selected", "error")
            return
        
        # Clear previous logs
        self.log_console.clear()
        self.progress_frame.reset()
        
        # Disable UI
        self._disable_ui()
        
        # Start conversion thread
        self.conversion_thread = threading.Thread(
            target=self._run_conversion,
            daemon=True
        )
        self.conversion_thread.start()
        
        logger.info("Conversion started")
    
    def _run_conversion(self):
        """Conversion logic (runs in background thread)"""
        try:
            # Get settings
            api_key = self.settings_frame.get_api_key()
            formats = self.settings_frame.get_selected_formats()
            start_page, end_page = self.settings_frame.get_page_range()
            skip_refinement = self.settings_frame.skip_refinement.get()
            use_cache = self.settings_frame.use_cache.get()
            
            # Log configuration
            self._update_progress_safe("🔧 Configuring conversion...", 0)
            logger.info(f"Formats: {formats}")
            logger.info(f"Page range: {start_page}-{end_page or 'end'}")
            logger.info(f"Skip refinement: {skip_refinement}")
            logger.info(f"Use cache: {use_cache}")
            
            # Create manager with callback
            manager = ConversionManager(
                api_key=api_key,
                progress_callback=self._update_progress_safe
            )
            
            # Configure conversion
            output_dir = Path("output") / self.pdf_path.stem
            config = ConversionConfig(
                pdf_path=self.pdf_path,
                output_dir=output_dir,
                formats=formats,
                start_page=start_page,
                end_page=end_page,
                skip_refinement=skip_refinement,
                use_cache=use_cache
            )
            
            # Run conversion
            self._update_progress_safe("🚀 Starting conversion...", 0.05)
            results = manager.convert(config)
            
            # Show results
            self._show_results_safe(results)
            
        except Exception as e:
            logger.error(f"Conversion failed: {e}", exc_info=True)
            self._update_progress_safe(f"❌ Error: {str(e)}", 0)
            self._show_error_safe(str(e))
        
        finally:
            # Re-enable UI
            self.after(0, self._enable_ui)
    
    def _update_progress_safe(self, message: str, progress: float):
        """Thread-safe progress update"""
        self.after(0, lambda: self._update_progress(message, progress))
    
    def _update_progress(self, message: str, progress: float):
        """Update UI with progress (must run in main thread)"""
        # Determine message type
        if message.startswith("✓") or "complete" in message.lower():
            msg_type = "success"
        elif message.startswith("❌") or "error" in message.lower():
            msg_type = "error"
        elif message.startswith("⚠") or "warning" in message.lower():
            msg_type = "warning"
        else:
            msg_type = "info"
        
        self.log_console.add_message(message, msg_type)
        self.progress_frame.set_progress(progress)
    
    def _show_results_safe(self, results: dict):
        """Thread-safe results display"""
        self.after(0, lambda: self._show_results(results))
    
    def _show_results(self, results: dict):
        """Show conversion results"""
        if results['success']:
            # Success message
            msg = (
                f"✅ Conversion Complete!\n\n"
                f"Pages processed: {results['pages_processed']}\n"
                f"Images extracted: {results['images_extracted']}\n"
                f"Output files: {len(results['output_files'])}\n\n"
                f"Files created:\n"
            )
            
            for file_path in results['output_files']:
                msg += f"  • {file_path}\n"
            
            if results['errors']:
                msg += f"\n⚠️ Warnings: {len(results['errors'])} page(s) had issues"
            
            messagebox.showinfo("Conversion Complete", msg)
            self.log_console.add_message("✅ Conversion completed successfully!", "success")
        else:
            messagebox.showerror(
                "Conversion Failed",
                "Conversion failed. Check the log for details."
            )
    
    def _show_error_safe(self, error: str):
        """Thread-safe error display"""
        self.after(0, lambda: messagebox.showerror("Conversion Error", error))
    
    def _disable_ui(self):
        """Disable UI during conversion"""
        self.btn_convert.configure(
            state="disabled",
            text="⏳ Converting..."
        )
        self.btn_select.configure(state="disabled")
        self.settings_frame.api_key_entry.configure(state="disabled")
    
    def _enable_ui(self):
        """Re-enable UI after conversion"""
        self.btn_convert.configure(
            state="normal",
            text="🚀 Start Conversion"
        )
        self.btn_select.configure(state="normal")
        self.settings_frame.api_key_entry.configure(state="normal")


if __name__ == "__main__":
    app = NoteTezApp()
    app.mainloop()
