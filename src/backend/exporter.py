"""
Exports documents to multiple formats
"""

import logging
from pathlib import Path
from typing import List, Dict
import pypandoc

logger = logging.getLogger(__name__)


class Exporter:
    """Handles export to LaTeX, Markdown, and Word"""
    
    def export_all(
        self, 
        processed_pages: List[Dict], 
        output_dir: Path, 
        formats: List[str]
    ) -> List[Path]:
        """
        Export to all requested formats
        Args:
            processed_pages: List of page dicts with markdown/latex/images
            output_dir: Base output directory
            formats: List of format strings ['tex', 'md', 'docx']
        Returns:
            List of created file paths
        """
        output_files = []
        
        if 'tex' in formats:
            tex_file = self.export_latex_master(processed_pages, output_dir)
            output_files.append(tex_file)
            logger.info(f"✓ LaTeX master document: {tex_file}")
        
        if 'md' in formats:
            md_file = self.export_markdown(processed_pages, output_dir)
            output_files.append(md_file)
            logger.info(f"✓ Markdown document: {md_file}")
        
        if 'docx' in formats:
            docx_file = self.export_word(processed_pages, output_dir)
            if docx_file:
                output_files.append(docx_file)
                logger.info(f"✓ Word document: {docx_file}")
        
        return output_files
    
    def export_latex_master(self, pages: List[Dict], output_dir: Path) -> Path:
        """Create master LaTeX document with all pages"""
        
        master_path = output_dir / "document.tex"
        
        with open(master_path, 'w', encoding='utf-8') as f:
            # Preamble
            f.write(self._get_latex_preamble())
            
            # Begin document
            f.write("\\begin{document}\n")
            f.write("\\maketitle\n")
            f.write("\\tableofcontents\n")
            f.write("\\newpage\n\n")
            
            # Include all pages
            for i, page in enumerate(pages):
                page_num = page['number']
                page_file = page['file']
                
                f.write(f"\n% ===== Page {page_num} =====\n")
                f.write(f"\\section*{{Page {page_num}}}\n")
                f.write(f"\\addcontentsline{{toc}}{{section}}{{Page {page_num}}}\n")
                # Use relative path for input assuming compilation from output dir
                f.write(f"\\input{{pages/{page_file.name}}}\n")
                
                if i < len(pages) - 1:
                    f.write("\\newpage\n")
            
            # End document
            f.write("\n\\end{document}\n")
        
        logger.info(f"Master LaTeX document created with {len(pages)} pages")
        return master_path
    
    def export_markdown(self, pages: List[Dict], output_dir: Path) -> Path:
        """Combine all pages into single Markdown file"""
        
        md_path = output_dir / "document.md"
        
        with open(md_path, 'w', encoding='utf-8') as f:
            f.write("# Statistics Notes - Micalizzi\n\n")
            f.write("---\n\n")
            
            for page in pages:
                page_num = page['number']
                markdown = page['markdown']
                
                f.write(f"## Page {page_num}\n\n")
                f.write(markdown)
                f.write("\n\n---\n\n")
        
        logger.info(f"Markdown document created with {len(pages)} pages")
        return md_path
    
    def export_word(self, pages: List[Dict], output_dir: Path) -> Path:
        """Export to Word using Pandoc"""
        
        try:
            # First create markdown
            md_path = self.export_markdown(pages, output_dir)
            
            # Convert to Word
            docx_path = output_dir / "document.docx"
            
            # Read markdown
            with open(md_path, 'r', encoding='utf-8') as f:
                markdown_content = f.read()
            
            # Convert using pypandoc
            pypandoc.convert_text(
                markdown_content,
                'docx',
                format='markdown',
                outputfile=str(docx_path),
                extra_args=[
                    '--toc',  # Table of contents
                    '--standalone'
                ]
            )
            
            logger.info(f"Word document created with {len(pages)} pages")
            return docx_path
            
        except OSError as e:
            logger.error("Pandoc not found/configured correctly.")
            logger.error("Try installing: pip install pypandoc-binary")
            logger.error(f"Details: {e}")
            return None
            
        except Exception as e:
            logger.error(f"Word export failed: {e}")
            return None
    
    def _get_latex_preamble(self) -> str:
        """Generate LaTeX document preamble"""
        return """\\documentclass[11pt,a4paper]{article}

% Encoding
\\usepackage[utf8]{inputenc}
\\usepackage[T1]{fontenc}
\\usepackage[italian]{babel} % Changed to Italian

% Math packages
\\usepackage{amsmath, amsfonts, amssymb, amsthm}

% Graphics
\\usepackage{graphicx}
\\usepackage{float}
\\usepackage{subcaption}

% Layout
\\usepackage[margin=2cm]{geometry}
\\usepackage{booktabs}
\\usepackage{enumitem}

% Hyperlinks
\\usepackage{hyperref}
\\hypersetup{
    colorlinks=true,
    linkcolor=blue,
    urlcolor=blue,
    citecolor=blue
}

% Spacing
\\setlength{\\parskip}{0.5em}
\\setlength{\\parindent}{0pt}

% Title
\\title{Statistics Notes - Micalizzi}
\\author{Converted with NoteTex}
\\date{\\today}

"""
