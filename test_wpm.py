import os
import tempfile
import unittest
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

from settings import SettingsManager
from typing_engine import TypingWorker
from ui import MainWindow


class WpmInputTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_high_wpm_input_is_saved_restored_and_used(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "settings.json")
            with patch.object(SettingsManager, "_get_settings_file_path", return_value=path), \
                    patch.object(SettingsManager, "_load_legacy_qsettings", return_value={}):
                window = MainWindow()
                for value in (201, 1000):
                    with self.subTest(wpm=value):
                        window.wpm_spin.lineEdit().selectAll()
                        QTest.keyClicks(window.wpm_spin.lineEdit(), str(value))
                        window.wpm_spin.interpretText()
                        self.assertEqual(window.wpm_spin.value(), value)
                window.wpm_spin.setValue(1001)
                self.assertEqual(window.wpm_spin.value(), 1000)
                window.wpm_spin.lineEdit().selectAll()
                QTest.keyClicks(window.wpm_spin.lineEdit(), "1001")
                window.wpm_spin.interpretText()
                self.assertLessEqual(window.wpm_spin.value(), 1000)
                window.wpm_spin.setValue(1000)
                window.save_settings()
                window.close()

                restored = MainWindow()
                self.assertEqual(restored.wpm_spin.value(), 1000)
                with patch("ui.TypingWorker") as worker:
                    worker.return_value.actions = []
                    worker.return_value.isRunning.return_value = False
                    restored.start_normal_typing("test")
                    self.assertEqual(worker.call_args[1]["wpm"], 1000)
                    worker.return_value.start.assert_called_once()
                    restored.close()

        self.assertAlmostEqual(TypingWorker._base_delay(1000), 0.012)


if __name__ == "__main__":
    unittest.main()
