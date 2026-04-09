from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QListWidget, QListWidgetItem, QLineEdit, QPushButton,
                             QLabel, QCheckBox, QComboBox, QDateTimeEdit, QTextEdit,
                             QSplitter, QFrame, QSystemTrayIcon)
from PyQt5.QtCore import Qt, QTimer, QDateTime
from PyQt5.QtGui import QFont, QIcon, QColor
from datetime import datetime
from puppy.services.todo_service import TodoService


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.todo_service = TodoService(user_id=1)
        self.init_ui()
        self.load_todos()
        self._setup_auto_refresh()
    
    def init_ui(self):
        self.setWindowTitle("桌面小助手")
        self.setGeometry(100, 100, 600, 500)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)
        
        title_label = QLabel("📋 待办事项")
        title_label.setFont(QFont("Microsoft YaHei", 16, QFont.Bold))
        title_label.setStyleSheet("color: #2c3e50; padding: 10px;")
        main_layout.addWidget(title_label)
        
        input_frame = QFrame()
        input_frame.setFrameStyle(QFrame.StyledPanel | QFrame.Raised)
        input_frame.setStyleSheet("background-color: #f8f9fa; padding: 10px;")
        input_layout = QVBoxLayout()
        input_frame.setLayout(input_layout)
        
        title_input_layout = QHBoxLayout()
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("添加新待办...")
        self.title_input.setFont(QFont("Microsoft YaHei", 11))
        self.title_input.returnPressed.connect(self.add_todo)
        title_input_layout.addWidget(self.title_input)
        
        self.add_btn = QPushButton("添加")
        self.add_btn.setFont(QFont("Microsoft YaHei", 10))
        self.add_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 8px 20px;
                border-radius: 4px;
            }
            QPushButton:hover { background-color: #2980b9; }
        """)
        self.add_btn.clicked.connect(self.add_todo)
        title_input_layout.addWidget(self.add_btn)
        
        input_layout.addLayout(title_input_layout)
        
        options_layout = QHBoxLayout()
        
        priority_label = QLabel("优先级:")
        self.priority_combo = QComboBox()
        self.priority_combo.addItems(["低", "中", "高"])
        self.priority_combo.setCurrentIndex(0)
        options_layout.addWidget(priority_label)
        options_layout.addWidget(self.priority_combo)
        
        due_label = QLabel("截止日期:")
        self.due_date_edit = QDateTimeEdit()
        self.due_date_edit.setCalendarPopup(True)
        self.due_date_edit.setDateTime(QDateTime.currentDateTime())
        options_layout.addWidget(due_label)
        options_layout.addWidget(self.due_date_edit)
        
        options_layout.addStretch()
        
        self.show_completed_cb = QCheckBox("显示已完成")
        self.show_completed_cb.stateChanged.connect(self.on_show_completed_changed)
        options_layout.addWidget(self.show_completed_cb)
        
        input_layout.addLayout(options_layout)
        
        main_layout.addWidget(input_frame)
        
        self.todo_list = QListWidget()
        self.todo_list.setSelectionMode(QListWidget.SingleSelection)
        self.todo_list.setFont(QFont("Microsoft YaHei", 13))
        self.todo_list.setStyleSheet("""
            QListWidget {
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                padding: 5px;
                background-color: white;
            }
            QListWidget::item {
                padding: 12px;
                border-bottom: 1px solid #ecf0f1;
            }
            QListWidget::item:selected {
                background-color: #e8f4f8;
            }
            QCheckBox {
                font-size: 14px;
            }
        """)
        main_layout.addWidget(self.todo_list)
        
        button_layout = QHBoxLayout()
        
        self.complete_btn = QPushButton("✓ 标记完成")
        self.complete_btn.setFont(QFont("Microsoft YaHei", 10))
        self.complete_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                padding: 8px 15px;
                border-radius: 4px;
            }
            QPushButton:hover { background-color: #229954; }
        """)
        self.complete_btn.clicked.connect(self.complete_selected_todo)
        button_layout.addWidget(self.complete_btn)
        
        self.delete_btn = QPushButton("🗑️ 删除")
        self.delete_btn.setFont(QFont("Microsoft YaHei", 10))
        self.delete_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                border: none;
                padding: 8px 15px;
                border-radius: 4px;
            }
            QPushButton:hover { background-color: #c0392b; }
        """)
        self.delete_btn.clicked.connect(self.delete_selected_todo)
        button_layout.addWidget(self.delete_btn)
        
        button_layout.addStretch()
        
        self.stats_label = QLabel()
        self.stats_label.setFont(QFont("Microsoft YaHei", 9))
        self.stats_label.setStyleSheet("color: #7f8c8d;")
        button_layout.addWidget(self.stats_label)
        
        main_layout.addLayout(button_layout)
    
    def _setup_auto_refresh(self):
        self.refresh_timer = QTimer()
        self.refresh_timer.timeout.connect(self.load_todos)
        self.refresh_timer.start(5000)
    
    def load_todos(self):
        self.todo_list.clear()
        
        show_completed = self.show_completed_cb.isChecked()
        todos = self.todo_service.get_all_todos(completed=show_completed)
        
        for todo in todos:
            item = QListWidgetItem()
            item.setData(Qt.UserRole, todo.id)
            
            item_widget = self.create_todo_item_widget(todo)
            self.todo_list.addItem(item)
            self.todo_list.setItemWidget(item, item_widget)
        
        self.update_stats()
    
    def create_todo_item_widget(self, todo):
        widget = QWidget()
        layout = QHBoxLayout()
        layout.setContentsMargins(5, 2, 5, 2)
        widget.setLayout(layout)
        
        checkbox = QCheckBox()
        checkbox.setStyleSheet("font-size: 14px;")
        checkbox.setChecked(todo.is_completed)
        checkbox.toggled.connect(lambda: self.toggle_todo(todo.id))
        layout.addWidget(checkbox)
        
        priority_colors = {1: "#95a5a6", 2: "#f39c12", 3: "#e74c3c"}
        priority_labels = {1: "🔵", 2: "🟡", 3: "🔴"}
        
        priority_label = QLabel(priority_labels.get(todo.priority, "🔵"))
        priority_label.setStyleSheet("font-size: 14px;")
        layout.addWidget(priority_label)
        
        title_label = QLabel(todo.title)
        title_label.setFont(QFont("Microsoft YaHei", 13))
        title_label.setStyleSheet("color: #2c3e50;")
        if todo.is_completed:
            title_label.setStyleSheet("text-decoration: line-through; color: #95a5a6; font-size: 13px;")
        layout.addWidget(title_label)
        
        layout.addStretch()
        
        if todo.due_date:
            due_label = QLabel(todo.due_date.strftime("%m-%d %H:%M"))
            due_label.setFont(QFont("Microsoft YaHei", 13))
            
            due_label.setStyleSheet("color: #888888; font-size: 13px;")
            
            layout.addWidget(due_label)
        
        delete_btn = QPushButton("🗑️")
        delete_btn.setFixedSize(28, 28)
        delete_btn.setStyleSheet("""
            QPushButton {
                border: none;
                background: transparent;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #e74c3c;
                border-radius: 14px;
            }
        """)
        delete_btn.clicked.connect(lambda: self.delete_todo_by_id(todo.id))
        layout.addWidget(delete_btn)
        
        return widget
    
    def add_todo(self):
        title = self.title_input.text().strip()
        if not title:
            return
        
        priority_map = {"低": 1, "中": 2, "高": 3}
        priority = priority_map.get(self.priority_combo.currentText(), 1)
        due_date = self.due_date_edit.dateTime().toPyDateTime()
        
        self.todo_service.add_todo(
            title=title,
            priority=priority,
            due_date=due_date
        )
        
        self.title_input.clear()
        self.load_todos()
    
    def toggle_todo(self, todo_id):
        todo = self.todo_service.get_todo_by_id(todo_id)
        if todo:
            if todo.is_completed:
                self.todo_service.uncomplete_todo(todo_id)
            else:
                self.todo_service.complete_todo(todo_id)
            self.load_todos()
    
    def complete_selected_todo(self):
        current_item = self.todo_list.currentItem()
        if current_item:
            todo_id = current_item.data(Qt.UserRole)
            self.todo_service.complete_todo(todo_id)
            self.load_todos()
    
    def delete_selected_todo(self):
        pass
    
    def delete_todo_by_id(self, todo_id):
        self.todo_service.delete_todo(todo_id)
        self.load_todos()
    
    def on_show_completed_changed(self):
        self.load_todos()
    
    def update_stats(self):
        stats = self.todo_service.get_statistics()
        self.stats_label.setText(
            f"总计: {stats['total']} | 已完成: {stats['completed']} | 未完成: {stats['incomplete']}"
        )
    
    def closeEvent(self, event):
        event.ignore()
        self.hide()
