"""One-click launcher for Theme Studio; no manual terminal commands."""
from pathlib import Path
import sys
from PySide6.QtCore import QProcess
from PySide6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QLabel,
                               QPushButton, QPlainTextEdit, QMessageBox)

class Window(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Linux Fox Sage — Theme Studio")
        self.resize(620,440)
        layout=QVBoxLayout(self)
        layout.addWidget(QLabel("Mac Edition — экспериментальный профиль KDE"))
        layout.addWidget(QLabel("Один монитор · без root · исходные панели сохраняются"))
        self.buttons=[]
        for title, action in [("Проверить совместимость","check"),
                              ("Установить тему","apply"),
                              ("Вернуть исходное оформление","restore")]:
            button=QPushButton(title)
            button.clicked.connect(lambda checked=False,a=action:self.start(a))
            self.buttons.append(button)
            layout.addWidget(button)
        self.log=QPlainTextEdit()
        self.log.setReadOnly(True)
        layout.addWidget(self.log)
        self.process=QProcess(self)
        self.process.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        self.process.readyReadStandardOutput.connect(self.read)
        self.process.finished.connect(self.finished)
        self.process.errorOccurred.connect(self.failed)
    def start(self,action):
        if self.process.state()!=QProcess.ProcessState.NotRunning:
            return
        if action=="apply" and QMessageBox.question(self,"Установка",
                "Изменить панели и кнопки окон текущего пользователя?")!=QMessageBox.StandardButton.Yes:
            return
        self.log.clear()
        for b in self.buttons:
            b.setEnabled(False)
        self.process.start(sys.executable,[str(Path(__file__).with_name("engine.py")),action])
    def read(self):
        self.log.appendPlainText(bytes(self.process.readAllStandardOutput()).decode("utf-8","replace"))
    def finished(self,code,status):
        self.read()
        self.log.appendPlainText("Код завершения: "+str(code))
        for b in self.buttons:
            b.setEnabled(True)
    def failed(self,error):
        self.log.appendPlainText(self.process.errorString())
        if self.process.state()==QProcess.ProcessState.NotRunning:
            for b in self.buttons:
                b.setEnabled(True)
    def closeEvent(self,event):
        if self.process.state()!=QProcess.ProcessState.NotRunning:
            QMessageBox.information(self,"Операция","Дождитесь завершения операции.")
            event.ignore()
        else:
            event.accept()

if __name__=="__main__":
    app=QApplication(sys.argv)
    window=Window()
    window.show()
    sys.exit(app.exec())
