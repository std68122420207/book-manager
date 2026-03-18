from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QComboBox, QDoubleSpinBox, QSpinBox,
    QTextEdit, QPushButton, QTableWidget, QTableWidgetItem,
    QHeaderView, QMessageBox, QGroupBox, QFormLayout,
    QStatusBar, QSplitter, QSizePolicy,
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QFont, QColor, QIcon

from database.db_manager import (
    initialize_db, insert_book, update_book,
    delete_book, fetch_all_books, search_books,
)


COLUMNS = ["ID", "Title", "Author", "Genre", "Year", "Rating", "Notes"]
GENRES = ["", "Fiction", "Science", "History", "Philosophy",
          "Self-Help", "Computer", "Comics", "Other"]


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        initialize_db()
        self._selected_id = None
        self._setup_ui()
        self._load_table()

    def _setup_ui(self):
        self.setWindowTitle("Book Manager")
        self.setMinimumSize(QSize(980, 660))

        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setSpacing(10)
        root.setContentsMargins(14, 14, 14, 10)

        title_lbl = QLabel("Book Manager")
        title_lbl.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_lbl.setStyleSheet("color: #2c3e50; padding: 6px 0;")
        root.addWidget(title_lbl)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        root.addWidget(splitter)

        form_box = QGroupBox("Book Information")
        form_box.setMinimumWidth(310)
        form_box.setMaximumWidth(370)
        form_box.setStyleSheet(self._group_style())
        form_layout = QFormLayout(form_box)
        form_layout.setSpacing(10)
        form_layout.setContentsMargins(16, 20, 16, 16)

        self.txt_title = QLineEdit()
        self.txt_title.setPlaceholderText("Book title...")
        self.txt_author = QLineEdit()
        self.txt_author.setPlaceholderText("Author name...")
        self.cmb_genre = QComboBox()
        self.cmb_genre.addItems(GENRES)
        self.spn_year = QSpinBox()
        self.spn_year.setRange(1000, 2100)
        self.spn_year.setValue(2024)
        self.spn_rating = QDoubleSpinBox()
        self.spn_rating.setRange(0, 10)
        self.spn_rating.setSingleStep(0.5)
        self.spn_rating.setDecimals(1)
        self.spn_rating.setValue(8.0)
        self.txt_notes = QTextEdit()
        self.txt_notes.setPlaceholderText("Notes / remarks...")
        self.txt_notes.setMaximumHeight(90)

        for widget in (self.txt_title, self.txt_author, self.cmb_genre,
                       self.spn_year, self.spn_rating):
            widget.setFixedHeight(34)

        form_layout.addRow("Title *", self.txt_title)
        form_layout.addRow("Author *", self.txt_author)
        form_layout.addRow("Genre", self.cmb_genre)
        form_layout.addRow("Year", self.spn_year)
        form_layout.addRow("Rating (0-10)", self.spn_rating)
        form_layout.addRow("Notes", self.txt_notes)

        btn_layout = QVBoxLayout()
        btn_layout.setSpacing(8)

        self.btn_add    = self._make_btn("+ Add",    "#27ae60", "#1e8449")
        self.btn_edit   = self._make_btn("/ Edit",   "#2980b9", "#1a6a9a")
        self.btn_delete = self._make_btn("x Delete", "#c0392b", "#a93226")
        self.btn_clear  = self._make_btn("o Clear",  "#7f8c8d", "#6c7a7d")

        self.btn_add.clicked.connect(self._on_add)
        self.btn_edit.clicked.connect(self._on_edit)
        self.btn_delete.clicked.connect(self._on_delete)
        self.btn_clear.clicked.connect(self._on_clear)

        for btn in (self.btn_add, self.btn_edit, self.btn_delete, self.btn_clear):
            btn_layout.addWidget(btn)

        form_box_outer = QWidget()
        outer_v = QVBoxLayout(form_box_outer)
        outer_v.setContentsMargins(0, 0, 0, 0)
        outer_v.addWidget(form_box)
        outer_v.addLayout(btn_layout)
        outer_v.addStretch()
        splitter.addWidget(form_box_outer)

        right = QWidget()
        right_v = QVBoxLayout(right)
        right_v.setContentsMargins(4, 0, 0, 0)
        right_v.setSpacing(10)

        search_box = QGroupBox("Search")
        search_box.setStyleSheet(self._group_style())
        search_h = QHBoxLayout(search_box)
        search_h.setContentsMargins(12, 10, 12, 10)
        self.txt_search = QLineEdit()
        self.txt_search.setPlaceholderText("Search by title / author / genre / notes...")
        self.txt_search.setFixedHeight(34)
        self.txt_search.returnPressed.connect(self._on_search)
        self.btn_search   = self._make_btn("Search",   "#8e44ad", "#7d3c98", width=100)
        self.btn_show_all = self._make_btn("Show All", "#e67e22", "#ca6f1e", width=110)
        self.btn_search.clicked.connect(self._on_search)
        self.btn_show_all.clicked.connect(lambda: self._load_table())
        search_h.addWidget(self.txt_search)
        search_h.addWidget(self.btn_search)
        search_h.addWidget(self.btn_show_all)
        right_v.addWidget(search_box)

        self.table = QTableWidget()
        self.table.setColumnCount(len(COLUMNS))
        self.table.setHorizontalHeaderLabels(COLUMNS)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(6, QHeaderView.ResizeMode.Stretch)
        self.table.setColumnWidth(0, 50)
        self.table.setColumnWidth(3, 100)
        self.table.setColumnWidth(4, 70)
        self.table.setColumnWidth(5, 70)
        self.table.setStyleSheet(self._table_style())
        self.table.cellClicked.connect(self._on_row_click)
        right_v.addWidget(self.table)

        splitter.addWidget(right)
        splitter.setSizes([340, 640])

        self.status = QStatusBar()
        self.setStatusBar(self.status)
        self.status.showMessage("Ready")
        self.setStyleSheet("QMainWindow { background: #f5f6fa; }")

    def _make_btn(self, text, color, hover, width=None):
        btn = QPushButton(text)
        btn.setFixedHeight(38)
        if width:
            btn.setFixedWidth(width)
        btn.setFont(QFont("Segoe UI", 10))
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setStyleSheet(f"""
            QPushButton {{
                background: {color}; color: white;
                border: none; border-radius: 6px; padding: 0 14px;
            }}
            QPushButton:hover {{ background: {hover}; }}
            QPushButton:pressed {{ background: {hover}; padding-top: 2px; }}
        """)
        return btn

    def _group_style(self):
        return """
            QGroupBox {
                font-size: 13px; font-weight: bold; color: #2c3e50;
                border: 1.5px solid #bdc3c7; border-radius: 8px; margin-top: 10px;
            }
            QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 6px; }
            QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QTextEdit {
                border: 1.5px solid #bdc3c7; border-radius: 5px;
                padding: 4px 8px; font-size: 13px; background: white;
            }
            QLineEdit:focus, QComboBox:focus, QSpinBox:focus,
            QDoubleSpinBox:focus, QTextEdit:focus { border-color: #3498db; }
        """

    def _table_style(self):
        return """
            QTableWidget {
                border: 1.5px solid #bdc3c7; border-radius: 6px;
                gridline-color: #ecf0f1; font-size: 13px;
                alternate-background-color: #f9f9fb;
            }
            QTableWidget::item:selected { background: #d6eaf8; color: #2c3e50; }
            QHeaderView::section {
                background: #2c3e50; color: white; font-weight: bold;
                font-size: 13px; padding: 6px; border: none;
            }
        """

    def _load_table(self, rows=None):
        self.txt_search.clear()
        if rows is None:
            rows = fetch_all_books()
        self.table.setRowCount(0)
        for row_data in rows:
            r = self.table.rowCount()
            self.table.insertRow(r)
            for c, val in enumerate(row_data):
                item = QTableWidgetItem("" if val is None else str(val))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                if c == 1:
                    item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
                self.table.setItem(r, c, item)
        self.status.showMessage(f"Showing {self.table.rowCount()} record(s)")

    def _populate_form(self, row):
        self.txt_title.setText(self.table.item(row, 1).text())
        self.txt_author.setText(self.table.item(row, 2).text())
        idx = self.cmb_genre.findText(self.table.item(row, 3).text())
        self.cmb_genre.setCurrentIndex(max(idx, 0))
        self.spn_year.setValue(int(self.table.item(row, 4).text() or 2024))
        self.spn_rating.setValue(float(self.table.item(row, 5).text() or 0))
        self.txt_notes.setPlainText(self.table.item(row, 6).text())
        self._selected_id = int(self.table.item(row, 0).text())

    def _collect_form(self):
        return (
            self.txt_title.text().strip(),
            self.txt_author.text().strip(),
            self.cmb_genre.currentText(),
            self.spn_year.value(),
            self.spn_rating.value(),
            self.txt_notes.toPlainText().strip(),
        )

    def _validate(self, title, author):
        if not title:
            QMessageBox.warning(self, "Warning", "Please enter the book title.")
            return False
        if not author:
            QMessageBox.warning(self, "Warning", "Please enter the author name.")
            return False
        return True

    def _on_row_click(self, row, _col):
        self._populate_form(row)
        self.status.showMessage(f"Selected row {row + 1} — ID: {self._selected_id}")

    def _on_add(self):
        title, author, genre, year, rating, notes = self._collect_form()
        if not self._validate(title, author):
            return
        insert_book(title, author, genre, year, rating, notes)
        self._on_clear()
        self._load_table()
        self.status.showMessage("Record added successfully.")

    def _on_edit(self):
        if self._selected_id is None:
            QMessageBox.information(self, "Info", "Please select a row to edit first.")
            return
        title, author, genre, year, rating, notes = self._collect_form()
        if not self._validate(title, author):
            return
        update_book(self._selected_id, title, author, genre, year, rating, notes)
        self._load_table()
        self.status.showMessage("Record updated successfully.")

    def _on_delete(self):
        if self._selected_id is None:
            QMessageBox.information(self, "Info", "Please select a row to delete first.")
            return
        reply = QMessageBox.question(
            self, "Confirm Delete",
            f"Delete record ID: {self._selected_id}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            delete_book(self._selected_id)
            self._on_clear()
            self._load_table()
            self.status.showMessage("Record deleted.")

    def _on_clear(self):
        self.txt_title.clear()
        self.txt_author.clear()
        self.cmb_genre.setCurrentIndex(0)
        self.spn_year.setValue(2024)
        self.spn_rating.setValue(8.0)
        self.txt_notes.clear()
        self._selected_id = None
        self.table.clearSelection()
        self.status.showMessage("Form cleared.")

    def _on_search(self):
        kw = self.txt_search.text().strip()
        if not kw:
            self._load_table()
            return
        rows = search_books(kw)
        self._load_table(rows)
        self.status.showMessage(f"Search '{kw}' — {self.table.rowCount()} result(s) found.")
