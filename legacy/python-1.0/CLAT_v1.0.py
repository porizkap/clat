import sys
import os
import json
import csv
import openpyxl
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTextEdit, QLabel, QComboBox, QGroupBox,
    QCheckBox, QFileDialog, QMessageBox, QRadioButton, QLineEdit,
    QAction
)
import ufal.udpipe
import ufal.morphodita

class LanguageToolGUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Czech Language Analysis Tool")
        self.create_menu()
        
        # Initialize models and config
        self.config_file = "models_config.json"
        self.models_dict = self.load_config()
        self.udpipe_model = None
        self.morphodita_model = None
        self.morphodita_tagger = None
        
        # Setup UI
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QVBoxLayout(self.central_widget)
        
        self.setup_ui()
        self.setup_parameters()
        self.update_model_list()

    def create_menu(self):
        menubar = self.menuBar()
        help_menu = menubar.addMenu('About')
        
        # Help file action
        help_file_action = QAction('Help file', self)
        help_file_action.triggered.connect(self.show_manual)
        help_menu.addAction(help_file_action)
        
        # About action
        about_action = QAction('About', self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

    def show_manual(self):
        try:
            with open('helpfile.txt', 'r', encoding='utf-8') as f:
                help_content = f.read()
                QMessageBox.information(
                    self,
                    "Help",
                    help_content,
                    QMessageBox.Ok
                )
        except FileNotFoundError:
            QMessageBox.information(
                self,
                "Help",
                "Help file (helpfile.txt) not found in the application directory.",
                QMessageBox.Ok
            )

    def show_about(self):
        about_message = """CLAT v1.0 – Czech Linguistic Annotation Tool

    (c) Petr Pořízka 2024+
    Version: 1.0 (2024-11-04)
    Licence: MIT"""
        
        QMessageBox.information(self, "About", about_message)

    def setup_ui(self):
        # Tool selection
        tool_group = QGroupBox("Analysis Tool")
        tool_layout = QHBoxLayout()
        self.udpipe_radio = QRadioButton("UDPipe")
        self.morphodita_radio = QRadioButton("MorphoDiTa")
        self.udpipe_radio.setChecked(True)
        tool_layout.addWidget(self.udpipe_radio)
        tool_layout.addWidget(self.morphodita_radio)
        tool_group.setLayout(tool_layout)
        
        # Model selection
        model_group = QGroupBox("Model Selection")
        model_layout = QHBoxLayout()
        self.model_combo = QComboBox()
        self.load_model_btn = QPushButton("Load Model")
        self.add_model_btn = QPushButton("Add Model")
        model_layout.addWidget(self.model_combo)
        model_layout.addWidget(self.load_model_btn)
        model_layout.addWidget(self.add_model_btn)
        model_group.setLayout(model_layout)
        
        # Text areas
        text_layout = QHBoxLayout()
        input_group = QGroupBox("Input Text")
        input_layout = QVBoxLayout()
        self.input_text = QTextEdit()
        input_layout.addWidget(self.input_text)
        input_group.setLayout(input_layout)
        
        output_group = QGroupBox("Analysis Results")
        output_layout = QVBoxLayout()
        self.output_text = QTextEdit()
        output_layout.addWidget(self.output_text)
        output_group.setLayout(output_layout)
        
        text_layout.addWidget(input_group)
        text_layout.addWidget(output_group)
        
        # Control buttons
        button_layout = QHBoxLayout()
        self.import_file_btn = QPushButton("Import File")
        self.import_dir_btn = QPushButton("Import Directory")
        self.process_btn = QPushButton("Process Text")
        self.export_btn = QPushButton("Export Results")
        self.export_format_combo = QComboBox()
        self.export_format_combo.addItems(["txt", "csv", "xlsx", "xml", "xml-vertical"])   

        # Make Process Text button more prominent
#        self.process_btn.setStyleSheet("""
#            QPushButton {
#                background-color: #4CAF50;
#                color: white;
#                font-weight: bold;
#                padding: 5px 10px;
#                border-radius: 3px;
#            }
#            QPushButton:hover {
#                background-color: #45a049;
#            }
#        """)   

        # Make Process Text button more prominent with dark gray
        self.process_btn.setStyleSheet("""
            QPushButton {
                background-color: #444444;
                color: white;
                font-weight: bold;
                padding: 5px 10px;
                border-radius: 3px;
            }
            QPushButton:hover {
                background-color: #333333;
            }
        """)  

        button_layout.addWidget(self.import_file_btn)
        button_layout.addWidget(self.import_dir_btn)
        button_layout.addWidget(self.process_btn)
        button_layout.addWidget(self.export_btn)
        button_layout.addWidget(self.export_format_combo)
        
        # Add all components to main layout
        self.main_layout.addWidget(tool_group)
        self.main_layout.addWidget(model_group)
        self.main_layout.addLayout(text_layout)
        self.main_layout.addLayout(button_layout)
        
        # Connect signals
        self.udpipe_radio.toggled.connect(self.update_model_list)
        self.load_model_btn.clicked.connect(self.load_model)
        self.add_model_btn.clicked.connect(self.add_model)
        self.process_btn.clicked.connect(self.process_text)
        self.import_file_btn.clicked.connect(self.import_file)
        self.import_dir_btn.clicked.connect(self.import_directory)
        self.export_btn.clicked.connect(self.export_results)

    def setup_parameters(self):
        # UDPipe parameters
        self.udpipe_params = QGroupBox("UDPipe Options")
        udpipe_layout = QVBoxLayout()
        
        # Format selection for UDPipe
        format_layout = QHBoxLayout()
        format_layout.addWidget(QLabel("Output format:"))
        self.udpipe_format_combo = QComboBox()
        self.udpipe_format_combo.addItems(["conllu", "plain", "vertical"])
        format_layout.addWidget(self.udpipe_format_combo)
        
        # CoNLL-U settings
        self.conllu_group = QGroupBox("CoNLL-U Settings")
        conllu_layout = QVBoxLayout()
        
        # Basic settings
        basic_settings = QHBoxLayout()
        self.show_comments = QCheckBox("Show Comments")
        self.show_numbering = QCheckBox("Show Numbering")
        self.show_comments.setChecked(True)
        self.show_numbering.setChecked(True)
        
        basic_settings.addWidget(self.show_comments)
        basic_settings.addWidget(self.show_numbering)
        conllu_layout.addLayout(basic_settings)
        
        # CoNLL-U Columns
        columns_layout = QHBoxLayout()
        self.show_form = QCheckBox("Form")
        self.show_lemma = QCheckBox("Lemma")
        self.show_upos = QCheckBox("UPOS")
        self.show_xpos = QCheckBox("XPOS")
        self.show_feats = QCheckBox("FEATS")
        
        for checkbox in [self.show_form, self.show_lemma, self.show_upos, 
                        self.show_xpos, self.show_feats]:
            checkbox.setChecked(True)
            columns_layout.addWidget(checkbox)
            
        conllu_layout.addLayout(columns_layout)
        self.conllu_group.setLayout(conllu_layout)

        # Vertical format settings for UDPipe
        self.vertical_group = QGroupBox("Vertical Format Settings")
        vertical_layout = QVBoxLayout()
        
        vertical_columns = QHBoxLayout()
        self.show_form_vert = QCheckBox("Form")
        self.show_lemma_vert = QCheckBox("Lemma")
        self.show_upos_vert = QCheckBox("UPOS")
        self.show_xpos_vert = QCheckBox("XPOS")
        self.show_feats_vert = QCheckBox("FEATS")
        
        for checkbox in [self.show_form_vert, self.show_lemma_vert, self.show_upos_vert,
                        self.show_xpos_vert, self.show_feats_vert]:
            checkbox.setChecked(True)
            vertical_columns.addWidget(checkbox)
            
        vertical_layout.addLayout(vertical_columns)
        self.vertical_group.setLayout(vertical_layout)

        # Plain text settings
        self.plain_group = QGroupBox("Plain Text Settings")
        plain_layout = QVBoxLayout()
        self.show_lemmas_plain = QCheckBox("Show lemmas instead of forms")
        plain_layout.addWidget(self.show_lemmas_plain)
        self.plain_group.setLayout(plain_layout)

        # Add all UDPipe components
        udpipe_layout.addLayout(format_layout)
        udpipe_layout.addWidget(self.conllu_group)
        udpipe_layout.addWidget(self.vertical_group)
        udpipe_layout.addWidget(self.plain_group)
        self.udpipe_params.setLayout(udpipe_layout)

        # MorphoDiTa parameters
        self.morphodita_params = QGroupBox("MorphoDiTa Options")
        morpho_layout = QVBoxLayout()
        
        # Format selection for MorphoDiTa
        morpho_format_layout = QHBoxLayout()
        morpho_format_layout.addWidget(QLabel("Output format:"))
        self.morpho_format_combo = QComboBox()
        self.morpho_format_combo.addItems(["vertical", "horizontal", "tabular", "xml", "xml-vertical"])
        morpho_format_layout.addWidget(self.morpho_format_combo)
        
        # Basic options
        basic_options = QHBoxLayout()
        self.raw_lemmas = QCheckBox("Raw lemmas")
        self.single_pos = QCheckBox("Single POS")
        self.use_guesser = QCheckBox("Use Guesser")
        self.show_prob = QCheckBox("Show Probability")
        
        for checkbox in [self.raw_lemmas, self.single_pos, 
                        self.use_guesser, self.show_prob]:
            basic_options.addWidget(checkbox)

        # Vertical format settings for MorphoDiTa
        self.morpho_vertical_group = QGroupBox("Vertical Format Settings")
        morpho_vertical_layout = QVBoxLayout()
        
        morpho_vertical_columns = QHBoxLayout()
        self.show_form_col = QCheckBox("Form")
        self.show_lemma_col = QCheckBox("Lemma")
        self.show_tag_col = QCheckBox("Tag")
        
        for checkbox in [self.show_form_col, self.show_lemma_col, self.show_tag_col]:
            checkbox.setChecked(True)
            morpho_vertical_columns.addWidget(checkbox)
            
        morpho_vertical_layout.addLayout(morpho_vertical_columns)
        self.morpho_vertical_group.setLayout(morpho_vertical_layout)

        # Horizontal format settings
        self.horizontal_group = QGroupBox("Horizontal Format Settings")
        horizontal_layout = QHBoxLayout()  # Changed from QVBoxLayout to QHBoxLayout
        
        self.show_forms = QCheckBox("Form")
        self.show_lemmas = QCheckBox("Lemma")
        self.show_tags = QCheckBox("Tag")
        
        for checkbox in [self.show_forms, self.show_lemmas, self.show_tags]:
            checkbox.setChecked(True)
            horizontal_layout.addWidget(checkbox)
            
        self.horizontal_group.setLayout(horizontal_layout)

        # Tabular format settings
        self.tabular_group = QGroupBox("Tabular Format Settings")
        tabular_layout = QHBoxLayout()  # Changed from QVBoxLayout to QHBoxLayout
        
        self.show_header = QCheckBox("Show Header")
        self.show_tab_form = QCheckBox("Form")
        self.show_tab_lemma = QCheckBox("Lemma")
        self.show_tab_tag = QCheckBox("Tag")
        
        for checkbox in [self.show_header, self.show_tab_form, 
                        self.show_tab_lemma, self.show_tab_tag]:
            checkbox.setChecked(True)
            tabular_layout.addWidget(checkbox)
            
        self.tabular_group.setLayout(tabular_layout)

        # XML settings
        self.xml_group = QGroupBox("XML Settings")
        xml_layout = QVBoxLayout()
        
        # Document settings and Additional options in one row
        xml_doc_layout = QHBoxLayout()
        xml_doc_layout.addWidget(QLabel("Root element:"))
        self.xml_doc_elem = QLineEdit("document")
        xml_doc_layout.addWidget(self.xml_doc_elem)
        self.use_doc_elem = QCheckBox("Use root element")
        xml_doc_layout.addWidget(self.use_doc_elem)
        xml_doc_layout.addWidget(QLabel("Additional options:"))
        self.use_ids = QCheckBox("Add IDs")
        self.escape_xml = QCheckBox("Escape XML")
        xml_doc_layout.addWidget(self.use_ids)
        xml_doc_layout.addWidget(self.escape_xml)
        
        # Sentence and Token settings
        xml_elements_layout = QHBoxLayout()
        xml_elements_layout.addWidget(QLabel("Sentence element:"))
        self.xml_sentence = QLineEdit("sentence")
        xml_elements_layout.addWidget(self.xml_sentence)
        xml_elements_layout.addWidget(QLabel("Token element:"))
        self.xml_token = QLineEdit("token")
        xml_elements_layout.addWidget(self.xml_token)
        
        # Attribute settings
        xml_attr_layout = QHBoxLayout()
        xml_attr_layout.addWidget(QLabel("Lemma attribute:"))
        self.xml_lemma = QLineEdit("lemma")
        xml_attr_layout.addWidget(self.xml_lemma)
        xml_attr_layout.addWidget(QLabel("Tag attribute:"))
        self.xml_tag = QLineEdit("tag")
        xml_attr_layout.addWidget(self.xml_tag)

        # Set fixed width for all input fields (adjust the value as needed)
        fixed_width = 100  # pixels
        
        self.xml_doc_elem.setFixedWidth(fixed_width)
        self.xml_sentence.setFixedWidth(fixed_width)
        self.xml_token.setFixedWidth(fixed_width)
        self.xml_lemma.setFixedWidth(fixed_width)
        self.xml_tag.setFixedWidth(fixed_width)
        
        # Add all layouts to XML group
        xml_layout.addLayout(xml_doc_layout)
        xml_layout.addLayout(xml_elements_layout)
        xml_layout.addLayout(xml_attr_layout)
        self.xml_group.setLayout(xml_layout)

        # Add all MorphoDiTa components
        morpho_layout.addLayout(morpho_format_layout)
        morpho_layout.addLayout(basic_options)
        morpho_layout.addWidget(self.morpho_vertical_group)
        morpho_layout.addWidget(self.horizontal_group)
        morpho_layout.addWidget(self.tabular_group)
        morpho_layout.addWidget(self.xml_group)
        self.morphodita_params.setLayout(morpho_layout)

        # Add both parameter groups to main layout
        self.main_layout.addWidget(self.udpipe_params)
        self.main_layout.addWidget(self.morphodita_params)
        
        # Initial visibility
        self.toggle_tool_options()
        self.toggle_udpipe_settings(self.udpipe_format_combo.currentText())
        self.toggle_morphodita_settings(self.morpho_format_combo.currentText())
        
        # Connect all signals
        self.udpipe_radio.toggled.connect(self.toggle_tool_options)
        self.udpipe_format_combo.currentTextChanged.connect(self.toggle_udpipe_settings)
        self.morpho_format_combo.currentTextChanged.connect(self.toggle_morphodita_settings)

    def toggle_tool_options(self):
        is_udpipe = self.udpipe_radio.isChecked()
        self.udpipe_params.setVisible(is_udpipe)
        self.morphodita_params.setVisible(not is_udpipe)

    def toggle_udpipe_settings(self, format_type):
        self.conllu_group.setVisible(format_type == "conllu")
        self.vertical_group.setVisible(format_type == "vertical")
        self.plain_group.setVisible(format_type == "plain")

    def toggle_morphodita_settings(self, format_type):
        self.morpho_vertical_group.setVisible(format_type == "vertical")
        self.horizontal_group.setVisible(format_type == "horizontal")
        self.tabular_group.setVisible(format_type == "tabular")
        self.xml_group.setVisible(format_type in ["xml", "xml-vertical"])

    def process_text(self):
        tool = "udpipe" if self.udpipe_radio.isChecked() else "morphodita"
        input_text = self.input_text.toPlainText().strip()
        
        if not input_text:
            QMessageBox.warning(self, "Warning", "Please enter some text to analyze!")
            return
            
        if tool == "udpipe" and not self.udpipe_model:
            QMessageBox.warning(self, "Warning", "Please load a UDPipe model first!")
            return
        elif tool == "morphodita" and not self.morphodita_model:
            QMessageBox.warning(self, "Warning", "Please load a MorphoDiTa model first!")
            return
            
        try:
            if tool == "udpipe":
                result = self.process_udpipe(input_text)
            else:
                result = self.process_morphodita(input_text)
            
            self.output_text.setPlainText(result)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Processing failed: {str(e)}")

    def format_morphodita_xml(self, sentence_analysis, sentence_id):
        xml_lines = []
        
        # Get values from XML settings
        doc_elem = self.xml_doc_elem.text()
        sentence_elem = self.xml_sentence.text()
        token_elem = self.xml_token.text()
        lemma_attr = self.xml_lemma.text()
        tag_attr = self.xml_tag.text()
        
        # Add document root element
        if self.use_doc_elem.isChecked():
            xml_lines.append(f'<{doc_elem}>')
        
        # Add sentence element
        if self.use_ids.isChecked():
            xml_lines.append(f'  <{sentence_elem} id="s{sentence_id}">')
        else:
            xml_lines.append(f'  <{sentence_elem}>')
            
        # Process individual tokens
        for i, analysis in enumerate(sentence_analysis, 1):
            token_text = analysis['form']
            lemma = analysis['lemma']
            tag = analysis['tag']
            
            # Escape XML characters if requested
            if self.escape_xml.isChecked():
                token_text = self.escape_xml_chars(token_text)
                lemma = self.escape_xml_chars(lemma)
                tag = self.escape_xml_chars(tag)
            
            # Build token XML element
            if self.use_ids.isChecked():
                xml_lines.append(
                    f'    <{token_elem} id="t{i}" '
                    f'{lemma_attr}="{lemma}" '
                    f'{tag_attr}="{tag}">'
                    f'{token_text}</{token_elem}>'
                )
            else:
                xml_lines.append(
                    f'    <{token_elem} '
                    f'{lemma_attr}="{lemma}" '
                    f'{tag_attr}="{tag}">'
                    f'{token_text}</{token_elem}>'
                )
        
        # Close sentence element
        xml_lines.append(f'  </{sentence_elem}>')
        
        # Close document root element
        if self.use_doc_elem.isChecked():
            xml_lines.append(f'</{doc_elem}>')
            
        return xml_lines

    def format_morphodita_xml_vertical(self, sentence_analysis, sentence_id):
        xml_lines = []
        
        # Add root element if enabled
        if self.use_doc_elem.isChecked():
            doc_elem = self.xml_doc_elem.text() or "document"
            xml_lines.append(f'<{doc_elem}>')
            
        sentence_elem = self.xml_sentence.text() or "sentence"
        token_elem = self.xml_token.text() or "token"
        
        if self.use_ids.isChecked():
            xml_lines.append(f'  <{sentence_elem} id="s{sentence_id}">')
            for analysis in sentence_analysis:
                xml_lines.append(f'    <{token_elem} id="t{analysis["token_id"]}">')
                xml_lines.append(f'      {analysis["form"]}')
                xml_lines.append(f'      <form>{analysis["form"]}</form>')
                xml_lines.append(f'      <lemma>{analysis["lemma"]}</lemma>')
                xml_lines.append(f'      <tag>{analysis["tag"]}</tag>')
                
                if self.show_prob.isChecked() and 'analyses' in analysis:
                    xml_lines.append('      <analyses>')
                    for prob_analysis in analysis['analyses']:
                        xml_lines.append(f'        <analysis>{prob_analysis}</analysis>')
                    xml_lines.append('      </analyses>')
                    
                xml_lines.append(f'    </{token_elem}>')
        else:
            xml_lines.append(f'  <{sentence_elem}>')
            for analysis in sentence_analysis:
                xml_lines.append(f'    <{token_elem}>')
                xml_lines.append(f'      {analysis["form"]}')
                xml_lines.append(f'      <form>{analysis["form"]}</form>')
                xml_lines.append(f'      <lemma>{analysis["lemma"]}</lemma>')
                xml_lines.append(f'      <tag>{analysis["tag"]}</tag>')
                
                if self.show_prob.isChecked() and 'analyses' in analysis:
                    xml_lines.append('      <analyses>')
                    for prob_analysis in analysis['analyses']:
                        xml_lines.append(f'        <analysis>{prob_analysis}</analysis>')
                    xml_lines.append('      </analyses>')
                    
                xml_lines.append(f'    </{token_elem}>')
                
        xml_lines.append(f'  </{sentence_elem}>')
        
        # Close root element if enabled
        if self.use_doc_elem.isChecked():
            doc_elem = self.xml_doc_elem.text() or "document"
            xml_lines.append(f'</{doc_elem}>')
            
        return xml_lines

    def escape_xml_chars(self, text):
        """
        Escape special XML characters in text
        """
        return (text.replace('&', '&amp;')
                    .replace('<', '&lt;')
                    .replace('>', '&gt;')
                    .replace('"', '&quot;')
                    .replace("'", '&apos;'))

    def process_udpipe(self, text):
        output_format = self.udpipe_format_combo.currentText()
        pipeline = ufal.udpipe.Pipeline(
            self.udpipe_model,
            "tokenize",
            ufal.udpipe.Pipeline.DEFAULT,
            "tag",
            "conllu"
        )
        
        error = ufal.udpipe.ProcessingError()
        processed = pipeline.process(text, error)
        
        if error.occurred():
            raise Exception(error.message)
            
        if output_format == "conllu":
            return self.format_conllu_output(processed)
        elif output_format == "plain":
            return self.format_plain_output(processed)
        elif output_format == "vertical":
            return self.format_vertical_output(processed)

    def process_morphodita(self, text):
        if not text:
            return "No input text provided."

        tokenizer = self.morphodita_model.newTokenizer()
        if not tokenizer:
            tokenizer = ufal.morphodita.Tokenizer.newVerticalTokenizer()
        
        forms = ufal.morphodita.Forms()
        lemmas = ufal.morphodita.TaggedLemmas()
        tokens = ufal.morphodita.TokenRanges()
        
        morpho = self.morphodita_model.getMorpho()
        analyses = ufal.morphodita.TaggedLemmas()
        
        tokenizer.setText(text)
        result = []
        format_type = self.morpho_format_combo.currentText()
        sentence_counter = 1
        token_counter = 1
        
        if format_type == "tabular" and self.show_header.isChecked():
            result.append("Form\tLemma\tTag")

        if format_type == "xml":
            doc_elem = self.xml_doc_elem.text() or "document"
            result.append('<?xml version="1.0" encoding="UTF-8"?>')
            if self.use_doc_elem.isChecked():
                result.append(f'<{doc_elem}>')
        
        while tokenizer.nextSentence(forms, tokens):
            if forms.size() > 0:
                sentence_analysis = []
                self.morphodita_tagger.tag(forms, lemmas)
                
                for i in range(forms.size()):
                    analysis = {
                        'form': forms[i],
                        'lemma': self.clean_lemma(lemmas[i].lemma) if self.raw_lemmas.isChecked() else lemmas[i].lemma,
                        'tag': self.simplify_tag(lemmas[i].tag) if self.single_pos.isChecked() else lemmas[i].tag,
                        'token_id': token_counter
                    }
                    
                    if self.show_prob.isChecked():
                        morpho.analyze(forms[i], self.use_guesser.isChecked(), analyses)
                        total_weight = sum(1.0 / (j + 1) for j in range(analyses.size()))
                        probs = []
                        for j in range(analyses.size()):
                            prob = (1.0 / (j + 1)) / total_weight * 100
                            probs.append(f"{analyses[j].lemma}|{analyses[j].tag} ({prob:.1f}%)")
                        analysis['analyses'] = probs
                    
                    sentence_analysis.append(analysis)
                    token_counter += 1
                    
                formatted = self.format_morphodita_output(sentence_analysis, sentence_counter)
                if formatted:
                    result.extend(formatted)
                sentence_counter += 1
        
        if format_type == "xml" and self.use_doc_elem.isChecked():
            result.append(f'</{doc_elem}>')
        
        return '\n'.join(result)

    def format_conllu_output(self, text):
        result_lines = []
        for line in text.split('\n'):
            if not line.strip():
                result_lines.append(line)
                continue
                
            if line.startswith('#'):
                if self.show_comments.isChecked():
                    result_lines.append(line)
                continue
            
            parts = line.split('\t')
            if len(parts) >= 10:
                output_parts = []
                if self.show_numbering.isChecked():
                    output_parts.append(parts[0])
                if self.show_form.isChecked():
                    output_parts.append(parts[1])
                if self.show_lemma.isChecked():
                    output_parts.append(parts[2])
                if self.show_upos.isChecked():
                    output_parts.append(parts[3])
                if self.show_xpos.isChecked():
                    output_parts.append(parts[4])
                if self.show_feats.isChecked():
                    output_parts.append(parts[5])
                
                result_lines.append('\t'.join(output_parts))
        
        return '\n'.join(result_lines)

    def format_plain_output(self, text):
        result = []
        for line in text.split('\n'):
            if line.startswith('#') or not line.strip():
                continue
            parts = line.split('\t')
            if len(parts) >= 10:
                token = parts[2] if self.show_lemmas_plain.isChecked() else parts[1]
                result.append(token)
        return ' '.join(result)

    def format_vertical_output(self, text):
        result = []
        for line in text.split('\n'):
            if not line.strip():
                result.append(line)
                continue
            if line.startswith('#'):
                continue
                
            parts = line.split('\t')
            if len(parts) >= 10:
                columns = []
                if self.show_form_vert.isChecked():
                    columns.append(parts[1])
                if self.show_lemma_vert.isChecked():
                    columns.append(parts[2])
                if self.show_upos_vert.isChecked():
                    columns.append(parts[3])
                if self.show_xpos_vert.isChecked():
                    columns.append(parts[4])
                if self.show_feats_vert.isChecked():
                    columns.append(parts[5])
                
                if columns:
                    result.append('\t'.join(columns))
        
        return '\n'.join(result)

    def format_morphodita_output(self, sentence_analysis, sentence_id):
        format_type = self.morpho_format_combo.currentText()
        
        if format_type == "vertical":
            return self.format_morphodita_vertical(sentence_analysis)
        elif format_type == "horizontal":
            return self.format_morphodita_horizontal(sentence_analysis)
        elif format_type == "tabular":
            return self.format_morphodita_tabular(sentence_analysis)
        elif format_type == "xml":
            return self.format_morphodita_xml(sentence_analysis, sentence_id)
        elif format_type == "xml-vertical":
            return self.format_morphodita_xml_vertical(sentence_analysis, sentence_id)
        return []

    def format_morphodita_vertical(self, sentence_analysis):
        result = []
        for analysis in sentence_analysis:
            columns = []
            if self.show_form_col.isChecked():
                columns.append(analysis['form'])
            if self.show_lemma_col.isChecked():
                columns.append(analysis['lemma'])
            if self.show_tag_col.isChecked():
                columns.append(analysis['tag'])
            
            result.append('\t'.join(columns))
            if self.show_prob.isChecked() and 'analyses' in analysis:
                result.append('\tPossible analyses: ' + ', '.join(analysis['analyses']))
        return result

    def format_morphodita_horizontal(self, sentence_analysis):
        result = []
        if self.show_forms.isChecked():
            forms = ' '.join(a['form'] for a in sentence_analysis)
            result.append(f"Forms: {forms}")
        if self.show_lemmas.isChecked():
            lemmas = ' '.join(a['lemma'] for a in sentence_analysis)
            result.append(f"Lemmas: {lemmas}")
        if self.show_tags.isChecked():
            tags = ' '.join(a['tag'] for a in sentence_analysis)
            result.append(f"Tags: {tags}")

        if self.show_prob.isChecked():
            for analysis in sentence_analysis:
                if 'analyses' in analysis:
                    result.append(f"Analyses for '{analysis['form']}': {', '.join(analysis['analyses'])}")
        return result

    def format_morphodita_tabular(self, sentence_analysis):
        result = []
        for analysis in sentence_analysis:
            row = []
            if self.show_tab_form.isChecked():
                row.append(analysis['form'])
            if self.show_tab_lemma.isChecked():
                row.append(analysis['lemma'])
            if self.show_tab_tag.isChecked():
                row.append(analysis['tag'])
            result.append('\t'.join(row))
            
            if self.show_prob.isChecked() and 'analyses' in analysis:
                result.append(f"\tPossible analyses: {', '.join(analysis['analyses'])}")
        return result

    def format_morphodita_xml(self, sentence_analysis, sentence_id):
        xml_lines = []
        sentence_elem = self.xml_sentence.text() or "sentence"
        token_elem = self.xml_token.text() or "token"
        lemma_attr = self.xml_lemma.text() or "lemma"
        tag_attr = self.xml_tag.text() or "tag"
        
        if self.use_ids.isChecked():
            xml_lines.append(f'  <{sentence_elem} id="s{sentence_id}">')
            for analysis in sentence_analysis:
                token_xml = [
                    f'    <{token_elem} id="t{analysis["token_id"]}" ',
                    f'{lemma_attr}="{analysis["lemma"]}" ',
                    f'{tag_attr}="{analysis["tag"]}">'
                ]
                
                if self.show_prob.isChecked() and 'analyses' in analysis:
                    token_xml.append(f'{analysis["form"]}')
                    for prob_analysis in analysis['analyses']:
                        token_xml.append(f'\n      <analysis>{prob_analysis}</analysis>')
                    token_xml.append(f'\n    </{token_elem}>')
                else:
                    token_xml.append(f'{analysis["form"]}</{token_elem}>')
                
                xml_lines.append(''.join(token_xml))
        else:
            xml_lines.append(f'  <{sentence_elem}>')
            for analysis in sentence_analysis:
                token_xml = [
                    f'    <{token_elem} ',
                    f'{lemma_attr}="{analysis["lemma"]}" ',
                    f'{tag_attr}="{analysis["tag"]}">'
                ]
                
                if self.show_prob.isChecked() and 'analyses' in analysis:
                    token_xml.append(f'{analysis["form"]}')
                    for prob_analysis in analysis['analyses']:
                        token_xml.append(f'\n      <analysis>{prob_analysis}</analysis>')
                    token_xml.append(f'\n    </{token_elem}>')
                else:
                    token_xml.append(f'{analysis["form"]}</{token_elem}>')
                
                xml_lines.append(''.join(token_xml))
        
        xml_lines.append(f'  </{sentence_elem}>')
        return xml_lines

    def load_model(self):
        if not self.model_combo.currentText():
            QMessageBox.warning(self, "Warning", "Please select a model first!")
            return
            
        tool = "udpipe" if self.udpipe_radio.isChecked() else "morphodita"
        model_path = self.models_dict[tool][self.model_combo.currentText()]
        
        try:
            if tool == "udpipe":
                self.udpipe_model = ufal.udpipe.Model.load(model_path)
                if self.udpipe_model:
                    QMessageBox.information(self, "Success", "UDPipe model loaded successfully!")
            else:
                self.morphodita_tagger = ufal.morphodita.Tagger.load(model_path)
                if self.morphodita_tagger:
                    self.morphodita_model = self.morphodita_tagger
                    QMessageBox.information(self, "Success", "MorphoDiTa model loaded successfully!")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load model: {str(e)}")

    def add_model(self):
        tool = "udpipe" if self.udpipe_radio.isChecked() else "morphodita"
        file_filter = "UDPipe models (*.udpipe)" if tool == "udpipe" else "MorphoDiTa models (*.tagger)"
        
        file_path, _ = QFileDialog.getOpenFileName(
            self, f"Select {tool.upper()} model", "", f"{file_filter};;All files (*.*)")
            
        if file_path:
            model_name = os.path.basename(file_path)
            if tool not in self.models_dict:
                self.models_dict[tool] = {}
            self.models_dict[tool][model_name] = file_path
            self.save_config()
            self.update_model_list()

    def update_model_list(self):
        self.model_combo.clear()
        tool = "udpipe" if self.udpipe_radio.isChecked() else "morphodita"
        if tool in self.models_dict:
            self.model_combo.addItems(self.models_dict[tool].keys())

    def load_config(self):
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except json.JSONDecodeError:
                return {"udpipe": {}, "morphodita": {}}
        return {"udpipe": {}, "morphodita": {}}

    def save_config(self):
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(self.models_dict, f, indent=4)

    def toggle_xml_settings(self):
        show = self.morpho_format_combo.currentText() == "xml"
        self.xml_group.setVisible(show)

    def toggle_conllu_settings(self):
        show = self.udpipe_format_combo.currentText() == "conllu"
        self.conllu_group.setVisible(show)

    def import_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Import Text File",
            "",
            "Text files (*.txt);;All files (*.*)"
        )
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    text = f.read()
                    self.input_text.setPlainText(text)
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to import file: {str(e)}")

    def import_directory(self):
        dir_path = QFileDialog.getExistingDirectory(
            self,
            "Select Directory"
        )
        if dir_path:
            try:
                all_text = []
                for file in os.listdir(dir_path):
                    if file.endswith('.txt'):
                        with open(os.path.join(dir_path, file), 'r', encoding='utf-8') as f:
                            all_text.append(f.read())
                combined_text = '\n\n'.join(all_text)
                self.input_text.setPlainText(combined_text)
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to import directory: {str(e)}")

    def export_results(self):
        output_text = self.output_text.toPlainText().strip()
        if not output_text:
            QMessageBox.warning(self, "Warning", "No results to export!")
            return
        
        format_type = self.export_format_combo.currentText()
        current_morpho_format = self.morpho_format_combo.currentText()
        
        try:
            if format_type == "txt":
                file_path, _ = QFileDialog.getSaveFileName(
                    self, "Save Text File", "", "Text Files (*.txt)")
                if file_path:
                    with open(file_path, 'w', encoding='utf-8') as f:
                        f.write(output_text)
                        
            elif format_type == "csv":
                file_path, _ = QFileDialog.getSaveFileName(
                    self, "Save CSV File", "", "CSV Files (*.csv)")
                if file_path:
                    self.export_to_csv(file_path, output_text)
                    
            elif format_type == "xlsx":
                file_path, _ = QFileDialog.getSaveFileName(
                    self, "Save Excel File", "", "Excel Files (*.xlsx)")
                if file_path:
                    self.export_to_excel(file_path, output_text)

            elif format_type == "xml" or current_morpho_format in ["xml", "xml-vertical"]:
                file_path, _ = QFileDialog.getSaveFileName(
                    self, "Save XML File", "", "XML Files (*.xml)")
                if file_path:
                    with open(file_path, 'w', encoding='utf-8') as f:
                        if not output_text.startswith('<?xml'):
                            f.write('<?xml version="1.0" encoding="UTF-8"?>\n')
                        f.write(output_text)
            
            if file_path:
                QMessageBox.information(self, "Success", "Results exported successfully!")
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Export failed: {str(e)}")

    def export_to_csv(self, file_path, text):
        with open(file_path, 'w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            for line in text.split('\n'):
                if line.strip() and not line.startswith('#'):
                    writer.writerow(line.split('\t'))

    def export_to_excel(self, file_path, text):
        wb = openpyxl.Workbook()
        ws = wb.active
        
        for line in text.split('\n'):
            if line.strip() and not line.startswith('#'):
                ws.append(line.split('\t'))
        
        wb.save(file_path)

    def clean_lemma(self, lemma):
        parts = lemma.split('_')[0].split('-')[0].split('^')[0]
        return parts.split('/')[0]

    def simplify_tag(self, tag):
        return tag[0] if tag else ''

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = LanguageToolGUI()
    window.setGeometry(100, 100, 800, 600)
    window.show()
    sys.exit(app.exec_())
