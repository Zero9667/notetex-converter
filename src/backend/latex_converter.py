"""
Converts Markdown to LaTeX using Mistral LLM
"""

import logging
from typing import List
from pathlib import Path
from mistralai import Mistral

logger = logging.getLogger(__name__)


class LatexConverter:
    """Converts markdown content to LaTeX format"""
    
    def __init__(self, api_key: str):
        self.client = Mistral(api_key=api_key)
    
    def convert(self, markdown_text: str, image_paths: List[Path], page_num: int) -> str:
        """
        Convert markdown to LaTeX with image references
        
        Args:
            markdown_text: Markdown content from OCR
            image_paths: List of image file paths for this page
            page_num: Page number for context
            
        Returns:
            LaTeX code (content only, no document structure)
        """
        logger.info(f"Converting page {page_num} to LaTeX ({len(image_paths)} images)")
        
        try:
            # Build prompt with image context
            prompt = self._build_conversion_prompt(markdown_text, image_paths, page_num)
            
            # Call LLM
            response = self.client.chat.complete(
                model="mistral-large-latest",
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are a LaTeX specialist for mathematical documents. "
                            "Generate LaTeX fragments (content only, no \\documentclass or \\begin{document}). "
                            "Focus on proper mathematical notation for statistics and formulas. "
                            "Use figure environments with \\includegraphics for all images."
                        )
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )
            
            latex_code = response.choices[0].message.content
            logger.debug(f"Page {page_num} converted ({len(latex_code)} chars)")
            
            return latex_code
            
        except Exception as e:
            logger.error(f"Conversion failed for page {page_num}: {e}")
            raise
    
    def _build_conversion_prompt(
        self, 
        markdown: str, 
        image_paths: List[Path], 
        page_num: int
    ) -> str:
        """Build detailed prompt for LLM"""
        
        if image_paths:
            # Convert paths to LaTeX-friendly relative paths
            latex_paths = [f"images/{p.name}" for p in image_paths]
            image_list = "\n".join([f"- {path}" for path in latex_paths])
            
            prompt = f"""Convert the following markdown to LaTeX format.

CRITICAL INSTRUCTIONS:
1. This is page {page_num} of handwritten statistics notes with graphs and formulas
2. You MUST include ALL {len(image_paths)} images found in this page
3. Use these EXACT image paths:
{image_list}

4. Place each image in a figure environment like this:
\\begin{{figure}}[H]
    \\centering
    \\includegraphics[width=0.8\\textwidth]{{images/page_001_img_01.png}}
    \\caption{{Description of the graph/diagram}}
    \\label{{fig:page{page_num}_img1}}
\\end{{figure}}

5. Preserve ALL mathematical formulas with proper LaTeX notation
6. Use \\textbf for emphasis, \\textit for italics
7. Use equation/align environments for numbered equations
8. DO NOT use placeholder text - reference the actual images provided
9. Output ONLY LaTeX content (no \\documentclass, no \\begin{{document}})

Markdown content:
{markdown}

Generate clean LaTeX code that properly references all {len(image_paths)} images with descriptive captions."""
        
        else:
            prompt = f"""Convert the following markdown to LaTeX format.

This is page {page_num} of handwritten statistics notes.

INSTRUCTIONS:
1. Preserve all mathematical formulas with proper LaTeX notation
2. Use equation/align environments for numbered equations
3. Use \\textbf for emphasis, \\textit for italics
4. Output ONLY LaTeX content (no \\documentclass, no \\begin{{document}})

Markdown content:
{markdown}"""
        
        return prompt
