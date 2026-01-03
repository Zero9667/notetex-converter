"""
Refines and cleans up LaTeX code
"""

import re
import logging
from mistralai import Mistral

logger = logging.getLogger(__name__)


class LatexRefiner:
    """Refines LaTeX output for better quality"""
    
    def __init__(self, api_key: str):
        self.client = Mistral(api_key=api_key)
    
    def refine(self, latex_text: str, page_num: int) -> str:
        """
        Refine LaTeX code with second LLM pass
        
        Args:
            latex_text: Raw LaTeX from converter
            page_num: Page number for logging
            
        Returns:
            Refined LaTeX code
        """
        logger.info(f"Refining page {page_num} LaTeX")
        
        try:
            # Call LLM for refinement
            response = self.client.chat.complete(
                model="mistral-large-latest",
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are a LaTeX editing specialist for mathematical and statistical documents. "
                            "Your job is to improve LaTeX code quality without changing content."
                        )
                    },
                    {
                        "role": "user",
                        "content": self._build_refinement_prompt(latex_text, page_num)
                    }
                ]
            )
            
            refined = response.choices[0].message.content
            
            # Clean up LLM artifacts
            refined = self._cleanup_artifacts(refined)
            
            logger.debug(f"Page {page_num} refined")
            return refined
            
        except Exception as e:
            logger.warning(f"Refinement failed for page {page_num}: {e}")
            # Return original if refinement fails
            return latex_text
    
    def _build_refinement_prompt(self, latex: str, page_num: int) -> str:
        """Build prompt for refinement"""
        return f"""Refine the following LaTeX code for page {page_num} of statistics notes.

INSTRUCTIONS:
1. Fix any LaTeX syntax errors
2. Improve readability and formatting
3. Ensure all \\includegraphics commands are properly formatted
4. Optimize mathematical notation for statistics
5. Preserve ALL text content and image references
6. Do NOT remove or change image file paths
7. Do NOT add \\documentclass or \\begin{{document}}
8. Output ONLY the refined LaTeX code (no explanations, no comments, no markdown)

LaTeX code to refine:
{latex}

Output the refined LaTeX code only:"""
    
    def _cleanup_artifacts(self, latex: str) -> str:
        """Remove LLM-generated artifacts"""
        
        # Remove markdown code blocks
        latex = re.sub(r"```latex\s*", "", latex, flags=re.IGNORECASE)
        latex = re.sub(r"```", "", latex)
        
        # If there's a complete document, extract only the body
        match = re.search(
            r"\\begin\{document\}(.*?)\\end\{document\}", 
            latex, 
            flags=re.DOTALL
        )
        if match:
            latex = match.group(1).strip()
        
        # Remove documentclass and usepackage lines
        latex = re.sub(r"\\documentclass.*?\n", "", latex)
        latex = re.sub(r"\\usepackage.*?\n", "", latex)
        
        # Remove LLM comments
        latex = re.sub(r"^%.*\n?", "", latex, flags=re.MULTILINE)
        
        # Remove excessive blank lines
        latex = re.sub(r"\n{3,}", "\n\n", latex)
        
        return latex.strip()
