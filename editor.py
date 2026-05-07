import os
import sys
from PIL import Image, ImageEnhance
from PyQt5.QtGui import QPixmap
from PyQt5.QtWidgets import (
    QApplication, QWidget, QListWidget, QPushButton,
    QVBoxLayout, QHBoxLayout, QLabel, QFileDialog, QGroupBox
)
from PyQt5.QtCore import Qt, QSize

app = QApplication(sys.argv)
win = QWidget()
win.setWindowTitle("Photo Editor")

# --- მარცხენა მხარე (ფაილების სია) ---
btn_dir = QPushButton("Open Folder")
btn_dir.setFixedHeight(40)
list_files = QListWidget()
list_files.setStyleSheet("""
    QListWidget {
        border: 1px solid #ccc;
        border-radius: 5px;
        padding: 5px;
    }
""")

left_layout = QVBoxLayout()
left_layout.addWidget(btn_dir)
left_layout.addWidget(list_files)

# --- მარჯვენა მხარე (ფოტო და ღილაკები) ---
lbl_image = QLabel("No Image")
lbl_image.setAlignment(Qt.AlignCenter)
lbl_image.setMinimumSize(QSize(600, 450))  # ფოტოსთვის დიდი ადგილი
lbl_image.setMaximumSize(QSize(800, 600))
lbl_image.setStyleSheet("""
    QLabel {
        border: 2px dashed #aaa;
        background-color: #f9f9f9;
        border-radius: 10px;
        color: #555;
        font-size: 14px;
    }
""")

# ღილაკების პანელი
btn_left = QPushButton("Left")
btn_right = QPushButton("Right")
btn_mirror = QPushButton("Mirror")
btn_sharp = QPushButton("Sharp")
btn_bw = QPushButton("B/W")

style_btn = """
    QPushButton {
        background-color: #e0e0e0;
        border: none;
        padding: 10px;
        border-radius: 5px;
        font-weight: bold;
    }
    QPushButton:hover {
        background-color: #d0d0d0;
    }
"""
for btn in [btn_left, btn_right, btn_mirror, btn_sharp, btn_bw]:
    btn.setStyleSheet(style_btn)
    btn.setFixedHeight(40)

row_buttons = QHBoxLayout()
row_buttons.addWidget(btn_left)
row_buttons.addWidget(btn_right)
row_buttons.addWidget(btn_mirror)
row_buttons.addWidget(btn_sharp)
row_buttons.addWidget(btn_bw)

right_layout = QVBoxLayout()
right_layout.addWidget(lbl_image, stretch=1)  # ფოტოს მეტი ადგილი
right_layout.addLayout(row_buttons)

# --- მთავარი ლეიაუტი ---
main_row = QHBoxLayout()
main_row.addLayout(left_layout, stretch=1)  # მარცხენა მხარე ვიწრო
main_row.addLayout(right_layout, stretch=3)  # მარჯვენა მხარე განიერი (ფოტოსთვის)
win.setLayout(main_row)

win.resize(900, 600)

workdir = ""


def chooseWorkDir():
    global workdir
    directory = QFileDialog.getExistingDirectory(None, "Select Folder")
    if directory:
        workdir = directory
        return True
    return False


def filter_files(filenames, extensions):
    result = []
    for filename in filenames:
        if filename.lower().endswith(tuple(extensions)):
            result.append(filename)
    return sorted(result)


def showFilenamesList():
    if not chooseWorkDir():
        return
    extensions = [".jpg", ".png", ".jpeg", ".gif", ".bmp"]
    try:
        filenames = os.listdir(workdir)
        filenames = filter_files(filenames, extensions)
        list_files.clear()
        list_files.addItems(filenames)
    except Exception as e:
        print(f"Error: {e}")


class ImageProcessor:
    def __init__(self):
        self.image = None
        self.filename = ''
        self.save_dir = "Modified"

    def loadImage(self, filename):
        self.filename = filename
        image_path = os.path.join(workdir, filename)
        try:
            self.image = Image.open(image_path).convert("RGB")
            return True
        except Exception as e:
            print(f"Error: {e}")
            return False

    def updateDisplay(self):
        if self.image is None:
            return
        temp_path = os.path.join(workdir, self.save_dir, f"_temp_{self.filename}")
        os.makedirs(os.path.join(workdir, self.save_dir), exist_ok=True)
        self.image.save(temp_path)

        pixmap = QPixmap(temp_path)
        w, h = lbl_image.width(), lbl_image.height()
        pixmap = pixmap.scaled(w, h, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        lbl_image.setPixmap(pixmap)
        lbl_image.setText("")  # ტექსტის წაშლა ფოტოს გამოჩენისას

    def saveImage(self):
        path = os.path.join(workdir, self.save_dir)
        os.makedirs(path, exist_ok=True)
        self.image.save(os.path.join(path, self.filename))

    def do_bw(self):
        if self.image is None: return
        self.image = self.image.convert('L').convert("RGB")
        self.saveImage()
        self.updateDisplay()

    def do_left(self):
        if self.image is None: return
        self.image = self.image.transpose(Image.ROTATE_90)
        self.saveImage()
        self.updateDisplay()

    def do_right(self):
        if self.image is None: return
        self.image = self.image.transpose(Image.ROTATE_270)
        self.saveImage()
        self.updateDisplay()

    def do_flip(self):
        if self.image is None: return
        self.image = self.image.transpose(Image.FLIP_LEFT_RIGHT)
        self.saveImage()
        self.updateDisplay()

    def do_sharp(self):
        if self.image is None: return
        enhancer = ImageEnhance.Sharpness(self.image)
        self.image = enhancer.enhance(2.0)
        self.saveImage()
        self.updateDisplay()


workImage = ImageProcessor()


def showChosenImage():
    if list_files.currentItem():
        filename = list_files.currentItem().text()
        if workImage.loadImage(filename):
            workImage.updateDisplay()


btn_left.clicked.connect(workImage.do_left)
btn_right.clicked.connect(workImage.do_right)
btn_mirror.clicked.connect(workImage.do_flip)
btn_sharp.clicked.connect(workImage.do_sharp)
btn_bw.clicked.connect(workImage.do_bw)
list_files.itemClicked.connect(showChosenImage)
list_files.currentItemChanged.connect(showChosenImage)
btn_dir.clicked.connect(showFilenamesList)

win.show()
sys.exit(app.exec_())