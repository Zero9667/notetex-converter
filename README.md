# NoteTex Converter

NoteTex Converter is an application to convert handwritten PDF notes into digital documents. It uses **[Mistral OCR](https://mistral.ai/news/mistral-ocr/)** for extracting text and images from PDFs. Mistral APIs can be free (trial) or paid, depending on usage volume.

## Features

- **Handwriting Recognition (Mistral OCR)**: Extracts text from handwritten notes, supporting linear text, mathematical formulas, and bullet lists.  
- **Multi-format Export**: Generates `.tex` files for LaTeX, `.md` for Markdown, and `.docx` for Word, preserving text layout and image references.  
- **Image Extraction and Management**: Detects charts, diagrams, and figures, saves them in a dedicated folder, and links them correctly in the final document.  
- **Graphical Interface (GUI)**: Allows file selection, page range configuration, output format selection, and conversion initiation via a lightweight CustomTkinter window.  
- **Local Caching**: Stores pages already processed to avoid redundant API calls.  
- **LaTeX Validation**: Checks if generated `.tex` files compile correctly (requires local LaTeX distribution).

## Installation

### Prerequisites

1. **Python 3.8+**  
2. **LaTeX Distribution (optional)**: required only to compile `.tex` to PDF.
   - Windows: [MiKTeX](https://miktex.org/download)  
   - macOS: [MacTeX](https://www.tug.org/mactex/)  
   - Linux: `sudo apt-get install texlive-full`  
   - Overleaf (recommended): [https://www.overleaf.com](https://www.overleaf.com)


*Dependencies for Word export are installed automatically.*

### Setup Steps

1. Clone the repository:
   ```
   git clone https://github.com/yourusername/notetex-converter.git
   cd notetex-converter
   ```
2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Run the application:
   ```
   python main.py
   ```

## Configuration: Mistral API Key

To use the application, you must generate an API Key from Mistral AI:

1. Create an account on the **Mistral AI Console**  
2. Set up billing or use available trial credits  
3. Generate a new key in the **API Keys** section  
4. Paste the key in the app's **Settings** panel; it will be stored securely locally  

For details, see the [Mistral API documentation](https://mistral.ai/docs).

## Usage Guide

1. **Select Document**  
   Click Browse to select your PDF containing handwritten notes.

2. **Configure Page Range**  
   - From: starting page (default 1)  
   - To: ending page (leave empty to process to the last page)

3. **Select Output Format**  
   `.tex`, `.md`, or `.docx`.

4. **LaTeX Refinement**  
   - If `.tex` is selected: a two-step conversion runs, with a refinement pass to fix syntax errors.  
   - If `.tex` is not selected: the refinement step is skipped automatically.

5. **Start Conversion**  
   Click **Start Conversion**; processing runs in the background while keeping the GUI responsive.

## Output Structure

```
output/
└── MyNotesFilename/
    ├── document.tex          # Main LaTeX file
    ├── document.md           # Markdown content
    ├── document.docx         # Word document
    ├── images/               # Extracted charts/figures
    │   ├── page_001_img_01.png
    │   └── ...
    └── pages/                # Modular LaTeX files per page
        ├── page_001.tex
        └── ...
```

## Troubleshooting

- **ModuleNotFoundError**: ensure your virtual environment (venv) is activated before running the script.  
- **pdflatex not found**: occurs if a local LaTeX distribution is missing. `.tex` files can still be used in online editors like Overleaf.  
- **API Errors**: verify your API key and available credits in the Mistral console.

## License

MIT License. See the LICENSE file for details.
