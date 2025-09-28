import timeit
import binascii
import crcmod
import reedsolo
from PyQt5.QtWidgets import (
    QWidget, QLabel, QPushButton, QLineEdit, QSpinBox,
    QVBoxLayout, QHBoxLayout, QGridLayout, QMessageBox
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt

class VentanaCRCFEC(QWidget):
    def __init__(self, anterior):
        super().__init__()
        self.anterior = anterior
        self.setWindowTitle("CRC vs FEC (Reed-Solomon)")
        self.setFixedSize(640, 420)
        self.init_ui()

    def init_ui(self):
        root = QVBoxLayout(self)

        titulo = QLabel("⚙️ Comparación CRC vs FEC")
        titulo.setFont(QFont("Segoe UI", 16, QFont.Bold))
        titulo.setAlignment(Qt.AlignCenter)
        root.addWidget(titulo)

        # Entrada de datos
        fila_in = QHBoxLayout()
        fila_in.addWidget(QLabel("🔤 Texto a procesar:"))
        self.txt = QLineEdit()
        self.txt.setPlaceholderText("Ej.: Hola mundo")
        fila_in.addWidget(self.txt)
        root.addLayout(fila_in)

        # Repeticiones para timeit
        grid = QGridLayout()
        self.rep_crc = QSpinBox()
        self.rep_crc.setRange(1, 1_000_000)
        self.rep_crc.setValue(1000)

        self.rep_fec = QSpinBox()
        self.rep_fec.setRange(1, 1_000_000)
        self.rep_fec.setValue(200)  

        grid.addWidget(QLabel("🔁 Repeticiones CRC:"), 0, 0)
        grid.addWidget(self.rep_crc, 0, 1)
        grid.addWidget(QLabel("🔁 Repeticiones FEC:"), 0, 2)
        grid.addWidget(self.rep_fec, 0, 3)
        root.addLayout(grid)

        fila_btn = QHBoxLayout()
        self.btn_ejecutar = QPushButton("▶️ Ejecutar pruebas")
        self.btn_ejecutar.clicked.connect(self.ejecutar)

        self.btn_volver = QPushButton("⬅ Volver")
        self.btn_volver.clicked.connect(self.volver)

        fila_btn.addStretch(1)
        fila_btn.addWidget(self.btn_volver)
        fila_btn.addWidget(self.btn_ejecutar)
        root.addLayout(fila_btn)

        self.lbl_crc = QLabel("CRC32: —")
        self.lbl_crc.setWordWrap(True)
        self.lbl_fec = QLabel("FEC (RS): —")
        self.lbl_fec.setWordWrap(True)
        self.lbl_resumen = QLabel("Resumen: —")
        self.lbl_resumen.setWordWrap(True)

        root.addSpacing(8)
        root.addWidget(self.lbl_crc)
        root.addWidget(self.lbl_fec)
        root.addWidget(self.lbl_resumen)


    @staticmethod
    def _crc_crcmod(data: bytes) -> int:
        c = crcmod.predefined.Crc('crc-32')
        c.update(data)
        return c.crcValue

    @staticmethod
    def _fec_roundtrip(data: bytes, parity_bytes: int = 10) -> bytes:
        rs = reedsolo.RSCodec(parity_bytes)
        enc = rs.encode(data)
        res = rs.decode(bytearray(enc))
        dec = res[0] if isinstance(res, tuple) else res  
        return dec

    def ejecutar(self):
        try:
            text = self.txt.text().encode("utf-8") or b"Hola mundo"

            # CRC
            crc_hex = hex(self._crc_crcmod(text))
            crc_reps = self.rep_crc.value()
            t_crc = timeit.timeit(lambda: self._crc_crcmod(text), number=crc_reps) / crc_reps
            std_crc_hex = hex(binascii.crc32(text) & 0xffffffff)

            # FEC
            fec_reps = self.rep_fec.value()
            rs = reedsolo.RSCodec(10)
            enc = rs.encode(text)

            t_fec_enc = timeit.timeit(lambda: rs.encode(text), number=fec_reps) / fec_reps
            bb = bytearray(enc)
            t_fec_dec = timeit.timeit(lambda: rs.decode(bytearray(bb)), number=fec_reps) / fec_reps

            res = rs.decode(bytearray(enc))
            dec = res[0] if isinstance(res, tuple) else res

            # Mostrar
            self.lbl_crc.setTextFormat(Qt.RichText)
            self.lbl_crc.setText(
                f"<b>🔹 Resultados CRC32</b><br>"
                f"- CRC32 (crcmod): <code>{crc_hex}</code><br>"
                f"- CRC32 (stdlib): <code>{std_crc_hex}</code><br>"
                f"- Tiempo medio CRC (n={crc_reps}): {t_crc*1e6:.2f} µs"
            )

            self.lbl_fec.setTextFormat(Qt.RichText)
            self.lbl_fec.setText(
                f"<b>🔹 Resultados Reed-Solomon (FEC)</b><br>"
                f"- Tamaño entrada: {len(text)} B<br>"
                f"- Tamaño codificado: {len(enc)} B<br>"
                f"- Decode OK: {'✅' if dec == text else '❌'}<br>"
                f"- Tiempo medio encode (n={fec_reps}): {t_fec_enc*1e6:.2f} µs<br>"
                f"- Tiempo medio decode (n={fec_reps}): {t_fec_dec*1e6:.2f} µs"
            )

            ratio_overhead = (len(enc) - len(text)) / max(1, len(text))
            self.lbl_resumen.setTextFormat(Qt.RichText)
            self.lbl_resumen.setText(
                f"<b>📊 Resumen</b><br>"
                f"- Overhead FEC: {ratio_overhead:.2%}<br>"
                f"- Comparación de velocidad (CRC vs FEC encode): "
                f"{t_crc*1e6:.2f} µs vs {t_fec_enc*1e6:.2f} µs"
            )


        except Exception as e:
            QMessageBox.critical(self, "Error", f"Ocurrió un error al ejecutar las pruebas:\n{e}")

    def volver(self):
        if self.anterior is not None:
            self.anterior.show()
        self.close()

    def closeEvent(self, event):
        if self.anterior is not None:
            self.anterior.show()
        super().closeEvent(event)
