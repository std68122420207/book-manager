# 📚 Book Manager — ระบบจัดการข้อมูลหนังสือ

โปรเจค Mini Project วิชา Python Programming 2/68  
พัฒนาด้วย **PyQt6** + **SQLite**

---

## คุณสมบัติของแอพลิเคชัน

| ฟีเจอร์ | รายละเอียด |
|---------|-----------|
| ➕ เพิ่มข้อมูล | เพิ่มข้อมูลหนังสือใหม่ลงฐานข้อมูล |
| ✏️ แก้ไขข้อมูล | แก้ไขข้อมูลหนังสือที่เลือก |
| 🗑️ ลบข้อมูล | ลบข้อมูลหนังสือที่เลือก พร้อม dialog ยืนยัน |
| 🔄 เคลียร์ | ล้างข้อมูลในฟอร์มทั้งหมด |
| 🔍 ค้นหา | ค้นหาจากชื่อ / ผู้แต่ง / ประเภท / หมายเหตุ |
| 📋 ตาราง | แสดงข้อมูลทั้งหมดผ่าน QTableWidget |

## โครงสร้างโปรเจค

```
book-manager/
├── main.py               # entry point
├── pyproject.toml        # uv config
├── books.db              # SQLite database (สร้างอัตโนมัติ)
├── database/
│   ├── __init__.py
│   └── db_manager.py     # CRUD functions
└── ui/
    ├── __init__.py
    └── main_window.py    # MainWindow (PyQt6)
```

## วิธีติดตั้งและรันโปรเจค

### 1. สร้างโปรเจคด้วย uv

```bash
uv init book-manager
cd book-manager
```

### 2. ติดตั้ง dependencies

```bash
uv add pyqt6 pyqt6-tools
```

### 3. เปิด virtual environment

```bash
# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

### 4. รันแอพลิเคชัน

```bash
python main.py
```

---

## ฐานข้อมูล (SQLite)

ตาราง `books` มีโครงสร้างดังนี้:

| คอลัมน์ | ชนิดข้อมูล | คำอธิบาย |
|---------|-----------|---------|
| id | INTEGER PK | รหัสอัตโนมัติ |
| title | TEXT | ชื่อหนังสือ |
| author | TEXT | ผู้แต่ง |
| genre | TEXT | ประเภท |
| year | INTEGER | ปีพิมพ์ |
| rating | REAL | คะแนน (0-10) |
| notes | TEXT | หมายเหตุ |

---

## Screenshots

> รันโปรแกรมแล้วจะเห็น UI ดังนี้:
> - ด้านซ้าย: ฟอร์มกรอกข้อมูล + ปุ่ม CRUD
> - ด้านขวา: ช่องค้นหา + ตารางแสดงข้อมูล

---

## เทคโนโลยีที่ใช้

- Python 3.10+
- PyQt6 (GUI Framework)
- SQLite3 (Database)
- uv (Package & Project Manager)
