import sys
from src.CRC_VS_FEC import VentanaCRCFEC
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton
)
from PyQt5.QtGui import QPixmap, QFont
from PyQt5.QtCore import Qt


class VentanaPrincipal(QWidget):
    def __init__(self, app):
        super().__init__()
        self.app = app
        self.tema_actual = "oscuro"
        self.setWindowTitle("Comparador CRC vs FEC")
        self.setFixedSize(600, 500)
        self.init_ui()

    def init_ui(self):
        fondo = QLabel(self)
        try:
            pixmap = QPixmap("assets/fondo.png")
            if not pixmap.isNull():
                fondo.setPixmap(pixmap.scaled(self.width(), self.height(), Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation))
        except Exception:
            pass
        fondo.setGeometry(0, 0, 600, 500)

        titulo = QLabel("🔧 CRC vs FEC Benchmark", self)
        titulo.setObjectName("tituloLabel")
        titulo.setFont(QFont("Segoe UI", 20))
        titulo.move(140, 40)

        btn_crc_fec = QPushButton("📡 Comparar CRC (crcmod) vs FEC (reedsolo)", self)
        btn_crc_fec.setGeometry(140, 150, 320, 44)
        btn_crc_fec.clicked.connect(self.abrir_crc_fec)

        boton_tema = QPushButton("🎨 Cambiar Tema", self)
        boton_tema.setGeometry(200, 220, 200, 40)
        boton_tema.clicked.connect(self.cambiar_tema)

        footer = QLabel("Python + PyQt5 + crcmod + reedsolo", self)
        footer.move(180, 460)

    def abrir_crc_fec(self):
        try:
            self.ventana = VentanaCRCFEC(self)
            center = self.frameGeometry().center()
            self.ventana.move(center - self.ventana.rect().center())
            self.ventana.show()
            self.hide()   
        except Exception as e:
            from PyQt5.QtWidgets import QMessageBox
            import traceback
            QMessageBox.critical(self, "Error al abrir ventana",
                                f"{e}\n\n{traceback.format_exc()}")
    

    def cambiar_tema(self):
        if self.tema_actual == "oscuro":
            archivo = "assets/tema_claro.qss"
            self.tema_actual = "claro"
        else:
            archivo = "assets/tema_oscuro.qss"
            self.tema_actual = "oscuro"

        try:
            with open(archivo, "r", encoding="utf-8") as f:
                self.app.setStyleSheet(f.read())
        except FileNotFoundError:
            print(f"⚠️ Archivo '{archivo}' no encontrado.")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    ventana = VentanaPrincipal(app)

    try:
        with open("assets/tema_oscuro.qss", "r", encoding="utf-8") as f:
            app.setStyleSheet(f.read())
    except FileNotFoundError:
        print("⚠️ Archivo de estilo no encontrado (assets/tema_oscuro.qss).")

    ventana.show()
    sys.exit(app.exec_())