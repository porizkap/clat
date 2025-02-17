# clat
CLAT: Czech Linguistic Annotation Tool (v1.0)

1. BASIC FUNCTIONS
- Linguistic Analysis (lemmatization and tagging) of Czech text using UDPipe (https://github.com/ufal/udpipe) or MorphoDiTa (https://github.com/ufal/morphodita) tools
- Text import from file or entire directory
- Export results in various formats (TXT, CSV, XLSX, XML)

2. ANALYSIS TOOLS

UDPipe:
- Output formats: CoNLL-U, plain text, vertical (for tools like (No) SketchEngine, KonText, CWB, etc.)
- CoNLL-U options: display comments, numbering, column selection
- Vertical format: custom display settings

MorphoDiTa:
- Output formats: vertical (for tools like (No) SketchEngine, KonText, CWB, etc.), horizontal, tabular (vertical format with header added), XML
- Analysis options: raw lemmas, single POS, guesser
- XML output: customizable elements and attributes

3. WORKING WITH MODELS
- Loading existing model
- Adding new model to configuration
- Automatic model configuration saving

4. EXPORTING RESULTS
- TXT: plain text
- CSV: tabular data
- XLSX: Excel file
- XML: standard format
- XML-vertical: XML format implemented in the corpus vertical (for tools like (No) SketchEngine, KonText, CWB, etc.)

5. USAGE TIPS
- Use current models for best results
- Text can be pasted directly or imported from file
- Always load required model before analysis
- Results can be saved in various formats during processing
