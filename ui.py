from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QTextEdit, QLineEdit, QComboBox,
    QCheckBox, QSpinBox, QDoubleSpinBox, QGroupBox,
    QMessageBox, QProgressBar, QFileDialog, QDialog
)
from PySide6.QtCore import Qt, QTimer, QByteArray
from PySide6.QtGui import QFont
import time
import json
from typing_engine import TypingWorker
from settings import SettingsManager, PRESETS
from special_keys import INSERTABLE_COMMANDS

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AutoTyper")
        self.setGeometry(100, 100, 760, 560)
        self.setMinimumSize(700, 450)

        self.settings = SettingsManager()
        self.worker = None
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_elapsed_time)
        self.elapsed_time = 0
        self.start_time = None
        self.confirmation_timer = QTimer()
        self.confirmation_timer.timeout.connect(self.update_countdown)
        self.remaining_confirmation_time = 0

        self.current_language = "English"
        self.translations = {
            "English": {
                "window_title": "AutoTyper",
                "text_group_title": "Text to Type",
                "text_placeholder": "Enter the text you want to type automatically...",
                "settings_group_title": "Typing Settings",
                "wpm_label": "Words Per Minute (WPM):",
                "random_delay_label": "Random Delay (± ms):",
                "human_like_checkbox": "Human-like typing (random variations)",
                "delay_label": "Delay before start (seconds):",
                "show_progress_checkbox": "Show progress bar",
                "protected_mode_checkbox": "Protected mode (confirmation before typing)",
                "punctuation_label": "Punctuation pause multiplier:",
                "newline_label": "Newline/paragraph pause multiplier:",
                "start_button": "Start Typing",
                "stop_button": "Stop",
                "export_button": "Export Settings",
                "import_button": "Import Settings",
                "preset_label": "Preset:",
                "apply_preset_button": "Apply Preset",
                "preset_applied": "Preset '{}' applied.",
                "preset_failed": "Preset '{}' could not be applied.",
                "status_ready": "Ready",
                "status_starting": "Starting in {} seconds...",
                "status_typing": "Typing...",
                "status_finished": "Finished typing!",
                "status_error": "Error: {}",
                "status_finished_short": "Finished",
                "status_stopped": "Stopped",
                "elapsed_label": "Elapsed time: {}s",
                "language_label": "Language:",
                "confirm_window_title": "Confirm Typing Start",
                "confirm_message": "Type '{token}' to start typing in {seconds} seconds:",
                "confirm_token": "CONFIRM",
                "confirm_input_placeholder": "Type CONFIRM here",
                "confirm_button_text": "Confirm",
                "confirm_cancel_button": "Cancel",
                "import_dialog_title": "Import Settings",
                "import_dialog_label": "Select a settings file to import:",
                "import_success": "Settings imported successfully!",
                "import_error": "Failed to import settings: {}",
                "invalid_settings": "Invalid settings file format.",
                "export_success": "Settings exported successfully!",
                "export_error": "Failed to export settings: {}",
                "empty_text_warning": "Please enter some text to type.",
                "max_label": "MAX",
                "confirm_message_simple": "Click CONFIRM to start typing",
                "special_key_label": "Insert special key:",
                "repeat_label": "Repeat:",
                "wait_seconds_label": "Seconds:",
                "insert_button": "Insert",
                "special_key_hint": "Special keys go in braces, e.g. {DOWN}, {DOWN 3}, {CTRL+A}, {WAIT 2}. Unrecognized {text} is typed as-is.",
            },
            "中文": {
                "window_title": "自动打字器",
                "text_group_title": "要输入的文本",
                "text_placeholder": "输入您想要自动输入的文本...",
                "settings_group_title": "打字设置",
                "wpm_label": "每分钟字数 (WPM)：",
                "random_delay_label": "随机延迟 (± 毫秒)：",
                "human_like_checkbox": "类人打字（随机变化）",
                "delay_label": "开始前延迟（秒）：",
                "show_progress_checkbox": "显示进度条",
                "protected_mode_checkbox": "受保护模式（输入前确认）",
                "punctuation_label": "标点停顿倍数：",
                "newline_label": "换行/段落停顿倍数：",
                "start_button": "开始输入",
                "stop_button": "停止",
                "export_button": "导出设置",
                "import_button": "导入设置",
                "preset_label": "预设：",
                "apply_preset_button": "应用预设",
                "preset_applied": "已应用预设“{}”。",
                "preset_failed": "无法应用预设“{}”。",
                "status_ready": "就绪",
                "status_starting": "{} 秒后开始...",
                "status_typing": "正在输入...",
                "status_finished": "输入完成！",
                "status_error": "错误：{}",
                "status_finished_short": "完成",
                "status_stopped": "已停止",
                "elapsed_label": "已用时间：{} 秒",
                "language_label": "语言：",
                "confirm_window_title": "确认开始输入",
                "confirm_message": "输入“{token}”，将在 {seconds} 秒后开始输入：",
                "confirm_token": "CONFIRM",
                "confirm_input_placeholder": "在此处输入 CONFIRM",
                "confirm_button_text": "确认",
                "confirm_cancel_button": "取消",
                "import_dialog_title": "导入设置",
                "import_dialog_label": "选择一个要导入的设置文件：",
                "import_success": "设置导入成功！",
                "import_error": "导入设置失败：{}",
                "invalid_settings": "无效的设置文件格式。",
                "export_success": "设置导出成功！",
                "export_error": "导出设置失败：{}",
                "empty_text_warning": "请输入要自动输入的文本。",
                "max_label": "最大值",
                "confirm_message_simple": "点击确认开始输入",
                "special_key_label": "插入特殊按键：",
                "repeat_label": "重复：",
                "wait_seconds_label": "秒数：",
                "insert_button": "插入",
                "special_key_hint": "特殊按键写在花括号中，例如 {DOWN}、{DOWN 3}、{CTRL+A}、{WAIT 2}。无法识别的 {文本} 将按原样输入。",
            },
            "Español": {
                "window_title": "AutoEscribir",
                "text_group_title": "Texto para Escribir",
                "text_placeholder": "Ingrese el texto que desea escribir automáticamente...",
                "settings_group_title": "Configuración de Escritura",
                "wpm_label": "Palabras por minuto (WPM):",
                "random_delay_label": "Retardo aleatorio (± ms):",
                "human_like_checkbox": "Escritura humana (variaciones aleatorias)",
                "delay_label": "Retardo antes de iniciar (segundos):",
                "show_progress_checkbox": "Mostrar barra de progreso",
                "protected_mode_checkbox": "Modo protegido (confirmación antes de escribir)",
                "punctuation_label": "Multiplicador de pausa de puntuación:",
                "newline_label": "Multiplicador de pausa de salto de línea/párrafo:",
                "start_button": "Iniciar Escritura",
                "stop_button": "Detener",
                "export_button": "Exportar Configuración",
                "import_button": "Importar Configuración",
                "preset_label": "Preajuste:",
                "apply_preset_button": "Aplicar Preajuste",
                "preset_applied": "Preajuste '{}' aplicado.",
                "preset_failed": "No se pudo aplicar el preajuste '{}'.",
                "status_ready": "Listo",
                "status_starting": "Iniciando en {} segundos...",
                "status_typing": "Escribiendo...",
                "status_finished": "¡Escritura finalizada!",
                "status_error": "Error: {}",
                "status_finished_short": "Finalizado",
                "status_stopped": "Detenido",
                "elapsed_label": "Tiempo transcurrido: {} s",
                "language_label": "Idioma:",
                "confirm_window_title": "Confirmar inicio de escritura",
                "confirm_message": "Escriba '{token}' para iniciar la escritura en {seconds} segundos:",
                "confirm_token": "CONFIRM",
                "confirm_input_placeholder": "Escriba CONFIRM aquí",
                "confirm_button_text": "Confirmar",
                "confirm_cancel_button": "Cancelar",
                "import_dialog_title": "Importar Configuración",
                "import_dialog_label": "Seleccione un archivo de configuración para importar:",
                "import_success": "¡Configuración importada exitosamente!",
                "import_error": "Error al importar la configuración: {}",
                "invalid_settings": "Formato de archivo de configuración no válido.",
                "export_success": "¡Configuración exportada exitosamente!",
                "export_error": "Error al exportar la configuración: {}",
                "empty_text_warning": "Ingrese texto para escribir.",
                "max_label": "MÁX",
                "confirm_message_simple": "Haga clic en CONFIRMAR para comenzar a escribir",
                "special_key_label": "Insertar tecla especial:",
                "repeat_label": "Repetir:",
                "wait_seconds_label": "Segundos:",
                "insert_button": "Insertar",
                "special_key_hint": "Las teclas especiales van entre llaves, p. ej. {DOWN}, {DOWN 3}, {CTRL+A}, {WAIT 2}. Un {texto} no reconocido se escribe tal cual.",
            },
            "Português": {
                "window_title": "AutoDigitação",
                "text_group_title": "Texto para Digitar",
                "text_placeholder": "Digite o texto que deseja digitar automaticamente...",
                "settings_group_title": "Configurações de Digitação",
                "wpm_label": "Palavras por minuto (WPM):",
                "random_delay_label": "Atraso aleatório (± ms):",
                "human_like_checkbox": "Digitação humana (variações aleatórias)",
                "delay_label": "Atraso antes de iniciar (segundos):",
                "show_progress_checkbox": "Mostrar barra de progresso",
                "protected_mode_checkbox": "Modo protegido (confirmação antes de digitar)",
                "punctuation_label": "Multiplicador de pausa de pontuação:",
                "newline_label": "Multiplicador de pausa de nova linha/parágrafo:",
                "start_button": "Iniciar Digitação",
                "stop_button": "Parar",
                "export_button": "Exportar Configurações",
                "import_button": "Importar Configurações",
                "preset_label": "Predefinição:",
                "apply_preset_button": "Aplicar Predefinição",
                "preset_applied": "Predefinição '{}' aplicada.",
                "preset_failed": "Não foi possível aplicar a predefinição '{}'.",
                "status_ready": "Pronto",
                "status_starting": "Iniciando em {} segundos...",
                "status_typing": "Digitando...",
                "status_finished": "Digitação concluída!",
                "status_error": "Erro: {}",
                "status_finished_short": "Concluído",
                "status_stopped": "Parado",
                "elapsed_label": "Tempo decorrido: {} s",
                "language_label": "Idioma:",
                "confirm_window_title": "Confirmar início da digitação",
                "confirm_message": "Digite '{token}' para iniciar a digitação em {seconds} segundos:",
                "confirm_token": "CONFIRM",
                "confirm_input_placeholder": "Digite CONFIRM aqui",
                "confirm_button_text": "Confirmar",
                "confirm_cancel_button": "Cancelar",
                "import_dialog_title": "Importar Configuração",
                "import_dialog_label": "Selecione um arquivo de configuração para importar:",
                "import_success": "Configuração importada com sucesso!",
                "import_error": "Erro ao importar a configuração: {}",
                "invalid_settings": "Formato de arquivo de configuração inválido.",
                "export_success": "Configuração exportada com sucesso!",
                "export_error": "Erro ao exportar a configuração: {}",
                "empty_text_warning": "Digite algum texto para iniciar.",
                "max_label": "MÁX",
                "confirm_message_simple": "Clique em CONFIRMAR para começar a digitar",
                "special_key_label": "Inserir tecla especial:",
                "repeat_label": "Repetir:",
                "wait_seconds_label": "Segundos:",
                "insert_button": "Inserir",
                "special_key_hint": "Teclas especiais vão entre chaves, ex.: {DOWN}, {DOWN 3}, {CTRL+A}, {WAIT 2}. Um {texto} não reconhecido é digitado como está.",
            },
            "Русский": {
                "window_title": "Автопечатание",
                "text_group_title": "Текст для ввода",
                "text_placeholder": "Введите текст, который хотите вводить автоматически...",
                "settings_group_title": "Настройки печати",
                "wpm_label": "Слова в минуту (WPM):",
                "random_delay_label": "Случайная задержка (± мс):",
                "human_like_checkbox": "Человекоподобный ввод (случайные вариации)",
                "delay_label": "Задержка перед стартом (секунды):",
                "show_progress_checkbox": "Показать индикатор выполнения",
                "protected_mode_checkbox": "Защищенный режим (подтверждение перед вводом)",
                "punctuation_label": "Множитель пауз для пунктуации:",
                "newline_label": "Множитель пауз для новой строки/параграфа:",
                "start_button": "Начать ввод",
                "stop_button": "Стоп",
                "export_button": "Экспорт настроек",
                "import_button": "Импорт настроек",
                "preset_label": "Профиль:",
                "apply_preset_button": "Применить",
                "preset_applied": "Профиль '{}' применен.",
                "preset_failed": "Не удалось применить профиль '{}'.",
                "status_ready": "Готов",
                "status_starting": "Запуск через {} секунд...",
                "status_typing": "Печать...",
                "status_finished": "Печать завершена!",
                "status_error": "Ошибка: {}",
                "status_finished_short": "Готово",
                "status_stopped": "Остановлен",
                "elapsed_label": "Прошло времени: {} с",
                "language_label": "Язык:",
                "confirm_window_title": "Подтверждение начала ввода",
                "confirm_message": "Введите '{token}' для начала ввода через {seconds} секунд:",
                "confirm_token": "CONFIRM",
                "confirm_input_placeholder": "Введите CONFIRM здесь",
                "confirm_button_text": "Подтвердить",
                "confirm_cancel_button": "Отменить",
                "import_dialog_title": "Импорт настроек",
                "import_dialog_label": "Выберите файл настроек для импорта:",
                "import_success": "Настройки успешно импортированы!",
                "import_error": "Ошибка импорта настроек: {}",
                "invalid_settings": "Недопустимый формат файла настроек.",
                "export_success": "Настройки успешно экспортированы!",
                "export_error": "Ошибка экспорта настроек: {}",
                "empty_text_warning": "Введите текст для автопечати.",
                "max_label": "МАКС",
                "confirm_message_simple": "Нажмите ПОДТВЕРДИТЬ, чтобы начать ввод",
                "special_key_label": "Вставить спецклавишу:",
                "repeat_label": "Повтор:",
                "wait_seconds_label": "Секунды:",
                "insert_button": "Вставить",
                "special_key_hint": "Спецклавиши пишутся в фигурных скобках, например {DOWN}, {DOWN 3}, {CTRL+A}, {WAIT 2}. Нераспознанный {текст} вводится как есть.",
            },
            "Français": {
                "window_title": "AutoSaisie",
                "text_group_title": "Texte à Taper",
                "text_placeholder": "Entrez le texte que vous voulez taper automatiquement...",
                "settings_group_title": "Paramètres de Saisie",
                "wpm_label": "Mots par minute (WPM):",
                "random_delay_label": "Retard aléatoire (± ms):",
                "human_like_checkbox": "Saisie humaine (variations aléatoires)",
                "delay_label": "Retard avant démarrage (secondes):",
                "show_progress_checkbox": "Afficher la barre de progression",
                "protected_mode_checkbox": "Mode protégé (confirmation avant de taper)",
                "punctuation_label": "Multiplicateur de pause pour la ponctuation:",
                "newline_label": "Multiplicateur de pause pour nouvelle ligne/paragraphe:",
                "start_button": "Commencer la Saisie",
                "stop_button": "Arrêter",
                "export_button": "Exporter les paramètres",
                "import_button": "Importer les paramètres",
                "preset_label": "Préréglage :",
                "apply_preset_button": "Appliquer",
                "preset_applied": "Préréglage '{}' appliqué.",
                "preset_failed": "Impossible d'appliquer le préréglage '{}'.",
                "status_ready": "Prêt",
                "status_starting": "Démarrage dans {} secondes...",
                "status_typing": "En cours de frappe...",
                "status_finished": "Frappe terminée !",
                "status_error": "Erreur : {}",
                "status_finished_short": "Terminé",
                "status_stopped": "Arrêté",
                "elapsed_label": "Temps écoulé : {} s",
                "language_label": "Langue:",
                "confirm_window_title": "Confirmer le début de la frappe",
                "confirm_message": "Tapez '{token}' pour commencer à taper dans {seconds} secondes :",
                "confirm_token": "CONFIRM",
                "confirm_input_placeholder": "Tapez CONFIRM ici",
                "confirm_button_text": "Confirmer",
                "confirm_cancel_button": "Annuler",
                "import_dialog_title": "Importer les paramètres",
                "import_dialog_label": "Sélectionnez un fichier de paramètres à importer :",
                "import_success": "Paramètres importés avec succès !",
                "import_error": "Erreur lors de l'importation des paramètres : {}",
                "invalid_settings": "Format de fichier de paramètres non valide.",
                "export_success": "Paramètres exportés avec succès !",
                "export_error": "Erreur lors de l'exportation des paramètres : {}",
                "empty_text_warning": "Entrez du texte à saisir.",
                "max_label": "MAX",
                "confirm_message_simple": "Cliquez sur CONFIRMER pour commencer à taper",
                "special_key_label": "Insérer une touche spéciale :",
                "repeat_label": "Répéter :",
                "wait_seconds_label": "Secondes :",
                "insert_button": "Insérer",
                "special_key_hint": "Les touches spéciales s'écrivent entre accolades, ex. {DOWN}, {DOWN 3}, {CTRL+A}, {WAIT 2}. Un {texte} non reconnu est tapé tel quel.",
            },
            "العربية": {
                "window_title": "AutoTyper",
                "text_group_title": "النص لكتابة",
                "text_placeholder": "أدخل النص الذي تريد كتابته تلقائيًا...",
                "settings_group_title": "إعدادات الكتابة",
                "wpm_label": "الكلمات في الدقيقة (WPM):",
                "random_delay_label": "تأخير عشوائي (± مللي ثانية):",
                "human_like_checkbox": "الكتابة البشرية (اختلافات عشوائية)",
                "delay_label": "تأخير قبل البدء (ثوانٍ):",
                "show_progress_checkbox": "إظهار شريط التقدم",
                "protected_mode_checkbox": "الوضع المحمي (تأكيد قبل الكتابة)",
                "punctuation_label": "مضاعف توقف الترقيم:",
                "newline_label": "مضاعف توقف السطر الجديد/الفقرة:",
                "start_button": "ابدأ الكتابة",
                "stop_button": "إيقاف",
                "export_button": "تصدير الإعدادات",
                "import_button": "استيراد الإعدادات",
                "preset_label": "الإعداد المسبق:",
                "apply_preset_button": "تطبيق الإعداد المسبق",
                "preset_applied": "تم تطبيق الإداد المسبق '{}'.",
                "preset_failed": "فشل تطبيق الإداد المسبق '{}'.",
                "status_ready": " جاهز",
                "status_starting": "البدء خلال {} ثوانٍ...",
                "status_typing": "جارٍ الكتابة...",
                "status_finished": "اكتمل الكتابة!",
                "status_error": "خطأ: {}",
                "status_finished_short": "انتهى",
                "status_stopped": "تم الإيقاف",
                "elapsed_label": "الوقت المنقضي: {} ث",
                "language_label": "اللغة:",
                "confirm_window_title": "تأكيد بدء الكتابة",
                "confirm_message": "اكتب '{token}' لبدء الكتابة بعد {ثانية} ثوانٍ:",
                "confirm_token": "تأكيد",
                "confirm_input_placeholder": "أدخل تأكيد هنا",
                "confirm_button_text": "تأكيد",
                "confirm_cancel_button": "إلغاء",
                "import_dialog_title": "استيراد الإعدادات",
                "import_dialog_label": "اختر ملف إعدادات للاستيراد:",
                "import_success": "تم استيراد الإعدادات بنجاح!",
                "import_error": "فشل استيراد الإعدادات: {}",
                "invalid_settings": "تنسيق ملف الإعدادات غير صالح.",
                "export_success": "تم تصدير الإعدادات بنجاح!",
                "export_error": "فشل تصدير الإعدادات: {}",
                "empty_text_warning": "يرجى إدخال بعض النص للكتابة.",
                "max_label": "الحد الأقصى",
                "confirm_message_simple": "انقر فوق تأكيد لبدء الكتابة",
                "special_key_label": "إدراج مفتاح خاص:",
                "repeat_label": "تكرار:",
                "wait_seconds_label": "ثوانٍ:",
                "insert_button": "إدراج",
                "special_key_hint": "تُكتب المفاتيح الخاصة بين أقواس معقوفة، مثل {DOWN} و{DOWN 3} و{CTRL+A} و{WAIT 2}. يُكتب أي {نص} غير معروف كما هو.",
            },
            "हिन्दी": {
                "window_title": "ऑटो टाइपर",
                "text_group_title": "टाइप करने के लिए पाठ",
                "text_placeholder": "स्वचालित टाइपिंग के लिए पाठ दर्ज करें...",
                "settings_group_title": "टाइपिंग सेटिंग्स",
                "wpm_label": "शब्द प्रति मिनट (WPM):",
                "random_delay_label": "यादृच्छिक देरी (± ms):",
                "human_like_checkbox": "मानव जैसा टाइपिंग (यादृत्तय विविधता)",
                "delay_label": "शुरू होने से पहले देरी (सेकंड):",
                "show_progress_checkbox": "प्रगति पट्टी दिखाएं",
                "protected_mode_checkbox": "सुरक्षित मोड (टाइपिंग शुरू करने से पहले पुष्टि करें)",
                "punctuation_label": " विराम चिह्न पॉज़ मल्टीप्लायर:",
                "newline_label": "नई línė/पैराग्राफ पॉज़ मल्टीप्लायर:",
                "start_button": "टाइपिंग शुरू करें",
                "stop_button": "रोकें",
                "export_button": "सेटिंग्स निर्यात करें",
                "import_button": "सेटिंग्स आयात करें",
                "preset_label": "प्रिरेती:",
                "apply_preset_button": "प्रिरेती लागू करें",
                "preset_applied": "प्रिरेती '{}' लागू किया गया।",
                "preset_failed": "प्रिरेती '{}' लागू नहीं किया जा सका।",
                "status_ready": "तैयार",
                "status_starting": "{} सेकंड बाद शुरू हो रहा है...",
                "status_typing": "टाइपिंग चल रही है...",
                "status_finished": "टाइपिंग पूरी हुई!",
                "status_error": "त्रुटि: {}",
                "status_finished_short": "समाप्त",
                "status_stopped": "रोक दिया गया",
                "elapsed_label": "बीता समय: {}s",
                "language_label": "भाषा:",
                "confirm_window_title": "टाइपिंग स्टार्ट की पुष्टि करें",
                "confirm_message": "टाइपिंग शुरू करने के लिए {seconds} सेकंड में '{token}' टाइप करें:",
                "confirm_token": "CONFIRM",
                "confirm_input_placeholder": "यहाँ CONFIRM टाइप करें",
                "confirm_button_text": "पुष्टि करें",
                "confirm_cancel_button": "रद्द करें",
                "import_dialog_title": "सेटिंग्स आयात करें",
                "import_dialog_label": "आयात करने के लिए सेटिंग्स फ़ाइल चुनें:",
                "import_success": "सेटिंग्स सफलतापूर्वक आयात की गईं!",
                "import_error": "सेटिंग्स आयात करने में विफल: {}",
                "invalid_settings": "सेटिंग्स फ़ाइल प्रारूप अमान्य है।",
                "export_success": "सेटिंग्स सफलतापूर्वक निर्यात की गईं!",
                "export_error": "सेटिंग्स निर्यात करने में विफल: {}",
                "empty_text_warning": "कृपया टाइप करने के लिए कुछ पाठ दर्ज करें।",
                "max_label": "अधिकतम",
                "confirm_message_simple": "टाइपिंग शुरू करने के लिए CONFIRM पर क्लिक करें",
                "special_key_label": "विशेष कुंजी डालें:",
                "repeat_label": "दोहराएँ:",
                "wait_seconds_label": "सेकंड:",
                "insert_button": "डालें",
                "special_key_hint": "विशेष कुंजियाँ कोष्ठक में लिखें, जैसे {DOWN}, {DOWN 3}, {CTRL+A}, {WAIT 2}। अपरिचित {पाठ} जैसा है वैसा ही टाइप होगा।",
            },
            "Deutsch": {
                "window_title": "AutoTyper",
                "text_group_title": "Text zum Eingeben",
                "text_placeholder": "Geben Sie den Text ein, den Sie automatisch eintippen möchten...",
                "settings_group_title": "Einstellungen für die Eingabe",
                "wpm_label": "Wörter pro Minute (WPM):",
                "random_delay_label": "Zufällige Verzögerung (± ms):",
                "human_like_checkbox": "Menschenähnliche Eingabe (zufällige Variationen)",
                "delay_label": "Verzögerung vor dem Start (Sekunden):",
                "show_progress_checkbox": "Fortschrittsbalken anzeigen",
                "protected_mode_checkbox": "Geschützter Modus (Bestätigung vor der Eingabe)",
                "punctuation_label": "Multiplikator für Satzzeichen-Pausen:",
                "newline_label": "Multiplikator für Zeilenumbruch/Absatz-Pausen:",
                "start_button": "Eingabe starten",
                "stop_button": "Stopp",
                "export_button": "Einstellungen exportieren",
                "import_button": "Einstellungen importieren",
                "preset_label": "Voreinstellung:",
                "apply_preset_button": "Voreinstellung anwenden",
                "preset_applied": "Voreinstellung '{}' angewendet.",
                "preset_failed": "Voreinstellung '{}' konnte nicht angewendet werden.",
                "status_ready": "Bereit",
                "status_starting": "Start in {} Sekunden...",
                "status_typing": "Wird eingegeben...",
                "status_finished": "Eingabe abgeschlossen!",
                "status_error": "Fehler: {}",
                "status_finished_short": "Fertig",
                "status_stopped": "Gestoppt",
                "elapsed_label": "Verstrichene Zeit: {} s",
                "language_label": "Sprache:",
                "confirm_window_title": "Eingabestart bestätigen",
                "confirm_message": "Geben Sie '{token}' ein, um die Eingabe in {seconds} Sekunden zu starten:",
                "confirm_token": "CONFIRM",
                "confirm_input_placeholder": "Geben Sie CONFIRM hier ein",
                "confirm_button_text": "Bestätigen",
                "confirm_cancel_button": "Abbrechen",
                "import_dialog_title": "Einstellungen importieren",
                "import_dialog_label": "Wählen Sie eine Einstellungsdatei zum Importieren:",
                "import_success": "Einstellungen erfolgreich importiert!",
                "import_error": "Fehler beim Importieren der Einstellungen: {}",
                "invalid_settings": "Ungültiges Einstellungsdateiformat.",
                "export_success": "Einstellungen erfolgreich exportiert!",
                "export_error": "Fehler beim Exportieren der Einstellungen: {}",
                "empty_text_warning": "Bitte geben Sie Text zum Eingeben ein.",
                "max_label": "MAX",
                "confirm_message_simple": "Klicken Sie auf BESTÄTIGEN, um die Eingabe zu starten",
                "special_key_label": "Sondertaste einfügen:",
                "repeat_label": "Wiederholen:",
                "wait_seconds_label": "Sekunden:",
                "insert_button": "Einfügen",
                "special_key_hint": "Sondertasten stehen in geschweiften Klammern, z. B. {DOWN}, {DOWN 3}, {CTRL+A}, {WAIT 2}. Nicht erkannter {Text} wird unverändert getippt.",
            },
            "Bahasa Indonesia": {
                "window_title": "AutoTyper",
                "text_group_title": "Teks untuk Diketik",
                "text_placeholder": "Masukkan teks yang ingin Anda ketik secara otomatis...",
                "settings_group_title": "Pengaturan Pengetikan",
                "wpm_label": "Kata per Menit (WPM):",
                "random_delay_label": "Penundaan Acak (± ms):",
                "human_like_checkbox": "Pengetikan seperti manusia (variasi acak)",
                "delay_label": "Penundaan sebelum mulai (detik):",
                "show_progress_checkbox": "Tampilkan bilah kemajuan",
                "protected_mode_checkbox": "Mode terlindungi (konfirmasi sebelum mengetik)",
                "punctuation_label": "Pengganda jeda tanda baca:",
                "newline_label": "Pengganda jeda baris baru/paragraf:",
                "start_button": "Mulai Mengetik",
                "stop_button": "Berhenti",
                "export_button": "Ekspor Pengaturan",
                "import_button": "Impor Pengaturan",
                "preset_label": "Preset:",
                "apply_preset_button": "Terapkan Preset",
                "preset_applied": "Preset '{}' diterapkan.",
                "preset_failed": "Preset '{}' tidak dapat diterapkan.",
                "status_ready": "Siap",
                "status_starting": "Mulai dalam {} detik...",
                "status_typing": "Sedang mengetik...",
                "status_finished": "Pengetikan selesai!",
                "status_error": "Kesalahan: {}",
                "status_finished_short": "Selesai",
                "status_stopped": "Dihentikan",
                "elapsed_label": "Waktu berlalu: {} s",
                "language_label": "Bahasa:",
                "confirm_window_title": "Konfirmasi Awal Pengetikan",
                "confirm_message": "Ketik '{token}' untuk mulai mengetik dalam {seconds} detik:",
                "confirm_token": "CONFIRM",
                "confirm_input_placeholder": "Ketik CONFIRM di sini",
                "confirm_button_text": "Konfirmasi",
                "confirm_cancel_button": "Batal",
                "import_dialog_title": "Impor Pengaturan",
                "import_dialog_label": "Pilih file pengaturan untuk diimpor:",
                "import_success": "Pengaturan berhasil diimpor!",
                "import_error": "Gagal mengimpor pengaturan: {}",
                "invalid_settings": "Format file pengaturan tidak valid.",
                "export_success": "Pengaturan berhasil diekspor!",
                "export_error": "Gagal mengekspor pengaturan: {}",
                "empty_text_warning": "Harap masukkan teks untuk diketik.",
                "max_label": "MAX",
                "confirm_message_simple": "Klik KONFIRMASI untuk mulai mengetik",
                "special_key_label": "Sisipkan tombol khusus:",
                "repeat_label": "Ulangi:",
                "wait_seconds_label": "Detik:",
                "insert_button": "Sisipkan",
                "special_key_hint": "Tombol khusus ditulis dalam kurung kurawal, mis. {DOWN}, {DOWN 3}, {CTRL+A}, {WAIT 2}. {Teks} yang tidak dikenali diketik apa adanya.",
            },
        }

        self.init_ui()
        self.load_settings(restore_geometry=True)

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        # Title
        self.title_label = QLabel()
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        self.title_label.setFont(title_font)
        self.title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(self.title_label)

        # Text input group
        self.text_group = QGroupBox()
        text_layout = QVBoxLayout()
        self.text_edit = QTextEdit()
        self.text_edit.setAcceptRichText(False)
        self.text_edit.setAutoFormatting(QTextEdit.AutoFormattingFlag.AutoNone)
        self.text_edit.setMinimumHeight(324)
        text_layout.addWidget(self.text_edit)

        # Special key picker: inserts a {COMMAND} token at the cursor
        special_layout = QHBoxLayout()
        self.special_key_label = QLabel()
        self.special_key_combo = QComboBox()
        for command in INSERTABLE_COMMANDS:
            self.special_key_combo.addItem(f"{{{command}}}", command)
        self.special_repeat_label = QLabel()
        self.special_repeat_spin = QSpinBox()
        self.special_repeat_spin.setRange(1, 99)
        self.special_repeat_spin.setValue(1)
        self.insert_special_button = QPushButton()
        self.insert_special_button.clicked.connect(self.insert_special_key)
        self.special_key_combo.currentIndexChanged.connect(self.update_special_repeat_label)
        special_layout.addWidget(self.special_key_label)
        special_layout.addWidget(self.special_key_combo)
        special_layout.addWidget(self.special_repeat_label)
        special_layout.addWidget(self.special_repeat_spin)
        special_layout.addWidget(self.insert_special_button)
        special_layout.addStretch()
        text_layout.addLayout(special_layout)
        self.special_key_hint = QLabel()
        self.special_key_hint.setWordWrap(True)
        self.special_key_hint.setProperty("maxHint", True)
        text_layout.addWidget(self.special_key_hint)

        self.text_group.setLayout(text_layout)
        main_layout.addWidget(self.text_group)

        # Settings group
        self.settings_group = QGroupBox()
        settings_layout = QVBoxLayout()

        # WPM setting
        wpm_layout = QHBoxLayout()
        self.wpm_label = QLabel()
        self.wpm_spin = QSpinBox()
        self.wpm_spin.setRange(1, 1000)
        self.wpm_spin.setValue(60)
        self.wpm_spin.setSingleStep(5)
        self.wpm_max_label = QLabel()
        self.wpm_max_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.wpm_max_label.setMinimumWidth(140)
        self.wpm_max_label.setProperty("maxHint", True)
        wpm_layout.addWidget(self.wpm_label)
        wpm_layout.addWidget(self.wpm_spin)
        wpm_layout.addStretch()
        wpm_layout.addWidget(self.wpm_max_label)
        settings_layout.addLayout(wpm_layout)

        # Human-like typing checkbox
        self.human_checkbox = QCheckBox()
        self.human_checkbox.setChecked(True)
        self.human_checkbox.toggled.connect(self.update_random_delay_visibility)
        settings_layout.addWidget(self.human_checkbox)

        # Random delay setting
        self.random_delay_widget = QWidget()
        random_layout = QHBoxLayout()
        random_layout.setContentsMargins(0, 0, 0, 0)
        self.random_delay_label = QLabel()
        self.random_spin = QSpinBox()
        self.random_spin.setRange(0, 500)
        self.random_spin.setValue(50)
        self.random_spin.setSingleStep(10)
        self.random_max_label = QLabel()
        self.random_max_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.random_max_label.setMinimumWidth(140)
        self.random_max_label.setProperty("maxHint", True)
        random_layout.addWidget(self.random_delay_label)
        random_layout.addWidget(self.random_spin)
        random_layout.addStretch()
        random_layout.addWidget(self.random_max_label)
        self.random_delay_widget.setLayout(random_layout)
        settings_layout.addWidget(self.random_delay_widget)

        # Show progress checkbox
        self.show_progress_checkbox = QCheckBox()
        self.show_progress_checkbox.setChecked(True)
        settings_layout.addWidget(self.show_progress_checkbox)

        # Protected mode (safety confirmation)
        self.protected_mode_checkbox = QCheckBox()
        self.protected_mode_checkbox.setChecked(False)
        self.protected_mode_checkbox.setToolTip("Enable confirmation countdown before typing starts")
        settings_layout.addWidget(self.protected_mode_checkbox)

        # Delay before starting
        delay_layout = QHBoxLayout()
        self.delay_label = QLabel()
        self.delay_spin = QDoubleSpinBox()
        self.delay_spin.setRange(0, 30)
        self.delay_spin.setValue(3.0)
        self.delay_spin.setSingleStep(0.5)
        self.delay_max_label = QLabel()
        self.delay_max_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.delay_max_label.setMinimumWidth(140)
        self.delay_max_label.setProperty("maxHint", True)
        delay_layout.addWidget(self.delay_label)
        delay_layout.addWidget(self.delay_spin)
        delay_layout.addStretch()
        delay_layout.addWidget(self.delay_max_label)
        settings_layout.addLayout(delay_layout)

        # Punctuation pause multiplier
        punct_layout = QHBoxLayout()
        self.punct_label = QLabel()
        self.punct_spin = QDoubleSpinBox()
        self.punct_spin.setRange(0.5, 5.0)
        self.punct_spin.setValue(2.0)
        self.punct_spin.setSingleStep(0.1)
        self.punct_max_label = QLabel()
        self.punct_max_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.punct_max_label.setMinimumWidth(140)
        self.punct_max_label.setProperty("maxHint", True)
        punct_layout.addWidget(self.punct_label)
        punct_layout.addWidget(self.punct_spin)
        punct_layout.addStretch()
        punct_layout.addWidget(self.punct_max_label)
        settings_layout.addLayout(punct_layout)

        # Newline pause multiplier
        newline_layout = QHBoxLayout()
        self.newline_label = QLabel()
        self.newline_spin = QDoubleSpinBox()
        self.newline_spin.setRange(0.5, 5.0)
        self.newline_spin.setValue(3.0)
        self.newline_spin.setSingleStep(0.1)
        self.newline_max_label = QLabel()
        self.newline_max_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.newline_max_label.setMinimumWidth(140)
        self.newline_max_label.setProperty("maxHint", True)
        newline_layout.addWidget(self.newline_label)
        newline_layout.addWidget(self.newline_spin)
        newline_layout.addStretch()
        newline_layout.addWidget(self.newline_max_label)
        settings_layout.addLayout(newline_layout)

        # Preset profile controls
        preset_layout = QHBoxLayout()
        self.preset_label = QLabel()
        self.preset_combo = QComboBox()
        self.preset_combo.addItems(PRESETS.keys())
        self.apply_preset_button = QPushButton()
        self.apply_preset_button.clicked.connect(self.apply_selected_preset)
        preset_layout.addWidget(self.preset_label)
        preset_layout.addWidget(self.preset_combo)
        preset_layout.addWidget(self.apply_preset_button)
        preset_layout.addStretch()
        settings_layout.addLayout(preset_layout)

        self.settings_group.setLayout(settings_layout)
        main_layout.addWidget(self.settings_group)

        # Control buttons
        button_layout = QHBoxLayout()
        self.start_button = QPushButton()
        self.start_button.setMinimumHeight(40)
        self.start_button.clicked.connect(self.start_typing)
        self.stop_button = QPushButton()
        self.stop_button.setMinimumHeight(40)
        self.stop_button.setEnabled(False)
        self.stop_button.clicked.connect(self.stop_typing)
        self.export_button = QPushButton()
        self.export_button.setMinimumHeight(40)
        self.export_button.clicked.connect(self.export_settings)
        self.import_button = QPushButton()
        self.import_button.setMinimumHeight(40)
        self.import_button.clicked.connect(self.import_settings)
        button_layout.addWidget(self.start_button)
        button_layout.addWidget(self.stop_button)
        button_layout.addWidget(self.export_button)
        button_layout.addWidget(self.import_button)
        main_layout.addLayout(button_layout)

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        main_layout.addWidget(self.progress_bar)

        # Language selection row (below progress bar)
        language_layout = QHBoxLayout()
        self.language_label = QLabel()
        language_layout.addWidget(self.language_label)
        self.language_buttons = {}
        langs = ["English", "中文", "Español", "Português", "Русский", "Français", "العربية", "हिन्दी", "Deutsch", "Bahasa Indonesia"]
        for lang in langs:
            btn = QPushButton(lang)
            btn.setCheckable(True)
            btn.setMinimumWidth(85)
            btn.clicked.connect(lambda checked, l=lang: self.set_language(l))
            language_layout.addWidget(btn)
            self.language_buttons[lang] = btn
        language_layout.addStretch()
        main_layout.addLayout(language_layout)

        # Status label
        self.status_label = QLabel()
        self.status_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(self.status_label)

        # Elapsed time label
        self.elapsed_label = QLabel()
        self.elapsed_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(self.elapsed_label)

        # Stretch to push everything up
        main_layout.addStretch()

        # Apply stylesheet for a modern look
        self.setStyleSheet("""
            QMainWindow {
                background-color: #000000;
            }
            QLabel {
                color: #FFFFFF;
            }
            QLabel[maxHint="true"] {
                color: #9E9E9E;
                font-size: 12px;
            }
            QGroupBox {
                font-weight: bold;
                border: 2px solid #555555;
                border-radius: 8px;
                margin-top: 1ex;
                padding-top: 10px;
                color: #FFFFFF;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
                color: #FFFFFF;
            }
            QPushButton {
                background-color: #1E90FF;
                color: #FFFFFF;
                border: none;
                padding: 8px 16px;
                text-align: center;
                font-size: 14px;
                border-radius: 4px;
                cursor: pointer;
            }
            QPushButton:hover {
                background-color: #1C86EE;
            }
            QPushButton:pressed {
                background-color: #1874CD;
            }
            QPushButton:disabled {
                background-color: #444444;
                color: #888888;
            }
            QPushButton:checked {
                background-color: #0D47A1;
                color: #FFFFFF;
                font-weight: bold;
            }
            QTextEdit, QLineEdit {
                background-color: #111111;
                border: 1px solid #555555;
                border-radius: 4px;
                padding: 4px;
                color: #FFFFFF;
            }
            QSpinBox, QDoubleSpinBox {
                background-color: #111111;
                border: 1px solid #555555;
                border-radius: 4px;
                padding: 4px;
                color: #FFFFFF;
                min-width: 80px;
                cursor: pointer;
            }
            QSpinBox::up-button, QDoubleSpinBox::up-button {
                subcontrol-origin: border;
                subcontrol-position: top right;
                width: 16px;
                border-left: 1px solid #555555;
                border-bottom: 1px solid #555555;
                border-top-right-radius: 3px;
                background-color: #1E90FF;
                cursor: pointer;
            }
            QSpinBox::up-button:hover, QDoubleSpinBox::up-button:hover {
                background-color: #1C86EE;
            }
            QSpinBox::up-button:pressed, QDoubleSpinBox::up-button:pressed {
                background-color: #1874CD;
            }
            QSpinBox::down-button, QDoubleSpinBox::down-button {
                subcontrol-origin: border;
                subcontrol-position: bottom right;
                width: 16px;
                border-left: 1px solid #555555;
                border-top: 1px solid #555555;
                border-bottom-right-radius: 3px;
                background-color: #1E90FF;
                cursor: pointer;
            }
            QSpinBox::down-button:hover, QDoubleSpinBox::down-button:hover {
                background-color: #1C86EE;
            }
            QSpinBox::down-button:pressed, QDoubleSpinBox::down-button:pressed {
                background-color: #1874CD;
            }
            QSpinBox::up-arrow, QDoubleSpinBox::up-arrow {
                width: 0;
                height: 0;
                border-left: 4px solid transparent;
                border-right: 4px solid transparent;
                border-bottom: 4px solid white;
            }
            QSpinBox::down-arrow, QDoubleSpinBox::down-arrow {
                width: 0;
                height: 0;
                border-left: 4px solid transparent;
                border-right: 4px solid transparent;
                border-top: 4px solid white;
            }
            QProgressBar {
                border: 1px solid #555555;
                border-radius: 4px;
                text-align: center;
                background-color: #111111;
            }
            QProgressBar::chunk {
                background-color: #1E90FF;
                width: 10px;
            }
            QCheckBox {
                color: #FFFFFF;
                spacing: 5px;
                cursor: pointer;
            }
            QCheckBox::indicator {
                width: 16px;
                height: 16px;
                border: 1px solid #555555;
                background-color: #111111;
                border-radius: 3px;
            }
            QCheckBox::indicator:checked {
                background-color: #1E90FF;
                border: 1px solid #1E90FF;
            }
        """)
        self.stop_button.setObjectName("stop_button")

        # Initial translation
        self.retranslate_ui()

    def update_random_delay_visibility(self, checked):
        self.random_delay_widget.setVisible(checked)

    def update_special_repeat_label(self):
        # The number means seconds for {WAIT n} and a repeat count for everything else
        t = self.translations[self.current_language]
        if self.special_key_combo.currentData() == "WAIT":
            self.special_repeat_label.setText(t["wait_seconds_label"])
        else:
            self.special_repeat_label.setText(t["repeat_label"])

    def insert_special_key(self):
        command = self.special_key_combo.currentData()
        amount = self.special_repeat_spin.value()
        if command == "WAIT" or amount > 1:
            token = f"{{{command} {amount}}}"
        else:
            token = f"{{{command}}}"
        self.text_edit.insertPlainText(token)
        self.text_edit.setFocus()

    def retranslate_ui(self):
        t = self.translations[self.current_language]
        self.setWindowTitle(t["window_title"])
        self.title_label.setText(t["window_title"])
        self.text_group.setTitle(t["text_group_title"])
        self.text_edit.setPlaceholderText(t["text_placeholder"])
        self.special_key_label.setText(t["special_key_label"])
        self.update_special_repeat_label()
        self.insert_special_button.setText(t["insert_button"])
        self.special_key_hint.setText(t["special_key_hint"])
        self.settings_group.setTitle(t["settings_group_title"])
        self.wpm_label.setText(t["wpm_label"])
        self.random_delay_label.setText(t["random_delay_label"])
        self.human_checkbox.setText(t["human_like_checkbox"])
        self.delay_label.setText(t["delay_label"])
        self.show_progress_checkbox.setText(t["show_progress_checkbox"])
        self.protected_mode_checkbox.setText(t["protected_mode_checkbox"])
        self.punct_label.setText(t["punctuation_label"])
        self.newline_label.setText(t["newline_label"])
        max_word = t.get("max_label", "MAX")
        self.wpm_max_label.setText(f"{max_word} = ({self.wpm_spin.maximum()})")
        self.random_max_label.setText(f"{max_word} = ({self.random_spin.maximum()})")
        self.delay_max_label.setText(f"{max_word} = ({self.delay_spin.maximum():g})")
        self.punct_max_label.setText(f"{max_word} = ({self.punct_spin.maximum():g})")
        self.newline_max_label.setText(f"{max_word} = ({self.newline_spin.maximum():g})")
        self.preset_label.setText(t["preset_label"])
        self.apply_preset_button.setText(t["apply_preset_button"])
        self.start_button.setText(t["start_button"])
        self.stop_button.setText(t["stop_button"])
        self.export_button.setText(t["export_button"])
        self.import_button.setText(t["import_button"])
        self.status_label.setText(t["status_ready"])
        self.elapsed_label.setText(t["elapsed_label"].format(0))
        self.language_label.setText(t["language_label"])
        # Update language button labels and check states
        for lang, btn in self.language_buttons.items():
            btn.setText(lang)  # keep language name in its own script
            btn.setChecked(lang == self.current_language)

    def set_language(self, lang):
        if lang == self.current_language:
            return
        self.current_language = lang
        self.retranslate_ui()
        self.save_settings()

    def load_settings(self, restore_geometry=False):
        self.wpm_spin.setValue(self.settings.get('wpm', 60))
        self.random_spin.setValue(self.settings.get('random_delay', 50))
        self.human_checkbox.setChecked(self.settings.get('human_like', True))
        self.update_random_delay_visibility(self.human_checkbox.isChecked())
        self.delay_spin.setValue(self.settings.get('start_delay', 3.0))
        self.show_progress_checkbox.setChecked(self.settings.get('show_progress', True))
        self.protected_mode_checkbox.setChecked(self.settings.get('protected_mode', False))
        self.punct_spin.setValue(self.settings.get('punctuation_pause_multiplier', 2.0))
        self.newline_spin.setValue(self.settings.get('newline_pause_multiplier', 3.0))
        preset_profile = self.settings.get('preset_profile', 'Natural')
        if preset_profile in PRESETS:
            self.preset_combo.setCurrentText(preset_profile)
        lang = self.settings.get('language', 'English')
        if lang in self.translations:
            self.current_language = lang
        else:
            self.current_language = "English"
        # Restore window geometry only during initial startup load.
        if restore_geometry:
            geometry = self.settings.get('geometry')
            if isinstance(geometry, str) and geometry:
                decoded = QByteArray.fromBase64(geometry.encode('ascii'))
                if not decoded.isEmpty():
                    self.restoreGeometry(decoded)
        # Update UI with loaded language
        self.retranslate_ui()

    def save_settings(self):
        self.settings.set('wpm', self.wpm_spin.value())
        self.settings.set('random_delay', self.random_spin.value())
        self.settings.set('human_like', self.human_checkbox.isChecked())
        self.settings.set('start_delay', self.delay_spin.value())
        self.settings.set('show_progress', self.show_progress_checkbox.isChecked())
        self.settings.set('protected_mode', self.protected_mode_checkbox.isChecked())
        self.settings.set('punctuation_pause_multiplier', self.punct_spin.value())
        self.settings.set('newline_pause_multiplier', self.newline_spin.value())
        self.settings.set('preset_profile', self.preset_combo.currentText())
        self.settings.set('language', self.current_language)
        self.settings.set('geometry', bytes(self.saveGeometry().toBase64()).decode('ascii'))
        self.settings.save()

    def closeEvent(self, event):
        self.save_settings()
        if self.worker and self.worker.isRunning():
            self.stop_typing()
        event.accept()

    def start_typing(self):
        t = self.translations[self.current_language]
        text = self.text_edit.toPlainText()
        if not text.strip():
            QMessageBox.warning(self, t["window_title"], t["empty_text_warning"])
            return

        self.save_settings()

        # Check if protected mode is enabled
        if self.protected_mode_checkbox.isChecked():
            self.start_protected_mode(text)
            return

        # Normal start without protection
        self.start_normal_typing(text)

    def stop_typing(self):
        if self.worker and self.worker.isRunning():
            self.worker.stop()
            self.worker.wait()
            self.reset_ui()
            t = self.translations[self.current_language]
            self.status_label.setText(t["status_stopped"])
            self.status_label.setStyleSheet("color: #ff9800;")
        else:
            self.reset_ui()

    def update_progress(self, value):
        self.progress_bar.setValue(value)

    def update_status(self, status_data):
        # Handle new tuple format: (status_type, *args)
        if isinstance(status_data, tuple):
            status_type = status_data[0]
            args = status_data[1:] if len(status_data) > 1 else ()
            t = self.translations[self.current_language]

            if status_type == 'starting':
                # args[0] is remaining time in seconds
                remaining = args[0] if args else 0
                message = t["status_starting"].format(int(remaining))
                self.status_label.setText(message)
                self.status_label.setStyleSheet("color: #ff9800;")  # Orange
            elif status_type == 'typing':
                self.status_label.setText(t["status_typing"])
                self.status_label.setStyleSheet("color: #CCCCCC;")  # Light gray - readable on black
            elif status_type == 'finished':
                self.status_label.setText(t["status_finished"])
                self.status_label.setStyleSheet("color: #4caf50;")  # Green
            elif status_type == 'error':
                error_msg = args[0] if args else "Unknown error"
                self.status_label.setText(t["status_error"].format(error_msg))
                self.status_label.setStyleSheet("color: #f44336;")  # Red
            elif status_type == 'stopped':
                self.status_label.setText(t["status_stopped"])
                self.status_label.setStyleSheet("color: #ff9800;")  # Orange - same as starting for visibility
        else:
            # Backward compatibility: handle old string format (shouldn't happen with our worker, but just in case)
            message = status_data
            self.status_label.setText(message)
            t = self.translations[self.current_language]
            # Reset status color to default unless it's an error or success
            if "Error" in message or "Error:" in message or "错误" in message or "Erro" in message or "Erreur" in message or "Ошибка" in message:
                self.status_label.setStyleSheet("color: #f44336;")  # Red
            elif "Finished" in message or "完成" in message or "finalizada" in message or "concluída" in message or "завершена" in message or "terminée" in message:
                self.status_label.setStyleSheet("color: #4caf50;")  # Green
            elif "Starting" in message or "开始" in message or "Iniciando" in message or "Iniciando" in message or "Запуск" in message or "Démarrage" in message:
                self.status_label.setStyleSheet("color: #ff9800;")  # Orange
            else:
                self.status_label.setStyleSheet("color: #CCCCCC;")  # Light gray - readable on black

    def typing_finished(self):
        self.timer.stop()
        self.reset_ui()
        t = self.translations[self.current_language]
        self.status_label.setText(t["status_finished_short"])
        self.status_label.setStyleSheet("color: #4caf50;")  # Green
        elapsed = int(time.time() - self.start_time) if self.start_time else 0
        self.elapsed_label.setText(t["elapsed_label"].format(elapsed))

    def typing_error(self, error_msg):
        self.timer.stop()
        self.reset_ui()
        t = self.translations[self.current_language]
        self.status_label.setText(t["status_error"].format(error_msg))
        self.status_label.setStyleSheet("color: #f44336;")  # Red
        QMessageBox.critical(self, t["window_title"], t["status_error"].format(error_msg))

    def reset_ui(self):
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.export_button.setEnabled(True)
        self.import_button.setEnabled(True)
        self.text_edit.setReadOnly(False)
        self.special_key_combo.setEnabled(True)
        self.special_repeat_spin.setEnabled(True)
        self.insert_special_button.setEnabled(True)
        self.wpm_spin.setEnabled(True)
        self.random_spin.setEnabled(True)
        self.human_checkbox.setEnabled(True)
        self.delay_spin.setEnabled(True)
        self.show_progress_checkbox.setEnabled(True)
        self.protected_mode_checkbox.setEnabled(True)
        self.punct_spin.setEnabled(True)
        self.newline_spin.setEnabled(True)
        self.preset_combo.setEnabled(True)
        self.apply_preset_button.setEnabled(True)
        self.progress_bar.setVisible(False)

    def start_normal_typing(self, text):
        # Disable UI during typing
        self.start_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        self.export_button.setEnabled(False)
        self.import_button.setEnabled(False)
        self.text_edit.setReadOnly(True)
        self.special_key_combo.setEnabled(False)
        self.special_repeat_spin.setEnabled(False)
        self.insert_special_button.setEnabled(False)
        self.wpm_spin.setEnabled(False)
        self.random_spin.setEnabled(False)
        self.human_checkbox.setEnabled(False)
        self.delay_spin.setEnabled(False)
        self.show_progress_checkbox.setEnabled(False)
        self.protected_mode_checkbox.setEnabled(False)
        self.punct_spin.setEnabled(False)
        self.newline_spin.setEnabled(False)
        self.preset_combo.setEnabled(False)
        self.apply_preset_button.setEnabled(False)

        # Create worker thread (parses special keys like {DOWN 3} into actions)
        self.worker = TypingWorker(
            text=text,
            wpm=self.wpm_spin.value(),
            random_delay_ms=self.random_spin.value(),
            human_like=self.human_checkbox.isChecked(),
            start_delay=self.delay_spin.value(),
            show_progress=self.show_progress_checkbox.isChecked(),
            punctuation_pause_multiplier=self.punct_spin.value(),
            newline_pause_multiplier=self.newline_spin.value()
        )

        # Show progress bar if enabled
        if self.show_progress_checkbox.isChecked():
            self.progress_bar.setVisible(True)
            self.progress_bar.setMaximum(len(self.worker.actions))
            self.progress_bar.setValue(0)

        # Reset elapsed time and start time
        self.elapsed_time = 0
        self.start_time = time.time()
        self.timer.start(1000)  # Update every second

        self.worker.progress.connect(self.update_progress)
        self.worker.status.connect(self.update_status)
        self.worker.finished.connect(self.typing_finished)
        self.worker.error.connect(self.typing_error)
        self.worker.start()

    def start_protected_mode(self, text):
        # Show simple CONFIRM button dialog
        self.confirm_dialog = QDialog(self)
        self.confirm_dialog.setWindowTitle(self.translations[self.current_language]["confirm_window_title"])
        self.confirm_dialog.setFixedSize(350, 150)
        self.confirm_dialog.setModal(True)
        self.confirm_dialog.setStyleSheet("""
            QDialog {
                background-color: #000000;
            }
            QLabel {
                color: #FFFFFF;
            }
            QPushButton {
                background-color: #1E90FF;
                color: #FFFFFF;
                border: none;
                padding: 10px 20px;
                text-align: center;
                font-size: 14px;
                border-radius: 4px;
                min-width: 100px;
                min-height: 40px;
                cursor: pointer;
            }
            QPushButton:hover {
                background-color: #1C86EE;
            }
            QPushButton:pressed {
                background-color: #1874CD;
            }
        """)

        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)

        # Message label
        t = self.translations[self.current_language]
        message_label = QLabel(t.get("confirm_message_simple", "Click CONFIRM to start typing"))
        message_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(message_label)

        # Buttons layout
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        confirm_button = QPushButton(t.get("confirm_button_text", "Confirm"))
        confirm_button.clicked.connect(self.confirm_and_start_typing)
        button_layout.addWidget(confirm_button)

        cancel_button = QPushButton(t.get("confirm_cancel_button", "Cancel"))
        cancel_button.clicked.connect(self.cancel_confirmation)
        button_layout.addWidget(cancel_button)

        button_layout.addStretch()
        layout.addLayout(button_layout)

        self.confirm_dialog.setLayout(layout)
        self.confirm_dialog.exec()

    def update_countdown(self):
        # Kept for backward compatibility but no longer used in simplified mode
        pass

    def confirm_and_start_typing(self):
        self.confirm_dialog.accept()
        text = self.text_edit.toPlainText()
        self.start_normal_typing(text)

    def cancel_confirmation(self):
        if hasattr(self, 'confirm_dialog'):
            self.confirm_dialog.reject()

    def update_elapsed_time(self):
        # This is called every second by the timer
        if self.start_time is not None:
            elapsed = int(time.time() - self.start_time)
            t = self.translations[self.current_language]
            self.elapsed_label.setText(t["elapsed_label"].format(elapsed))

    def export_settings(self):
        """Export settings to a JSON file."""
        t = self.translations[self.current_language]
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            t["export_button"],
            "",
            "JSON Files (*.json);;All Files (*)"
        )
        if not file_path:
            return
        try:
            data = self.settings.export_settings()
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            QMessageBox.information(
                self,
                t["window_title"],
                t["export_success"]
            )
        except Exception as e:
            QMessageBox.critical(
                self,
                t["window_title"],
                t["export_error"].format(str(e))
            )

    def import_settings(self):
        """Import settings from a JSON file."""
        t = self.translations[self.current_language]
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            t["import_button"],
            "",
            "JSON Files (*.json);;All Files (*)"
        )
        if not file_path:
            return
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            if self.settings.import_settings(data):
                QMessageBox.information(
                    self,
                    t["window_title"],
                    t["import_success"]
                )
                self.load_settings()
            else:
                QMessageBox.warning(
                    self,
                    t["window_title"],
                    t["invalid_settings"]
                )
        except Exception as e:
            QMessageBox.critical(
                self,
                t["window_title"],
                t["import_error"].format(str(e))
            )

    def apply_selected_preset(self):
        t = self.translations[self.current_language]
        preset_name = self.preset_combo.currentText()
        if not self.settings.apply_preset(preset_name):
            QMessageBox.warning(self, t["window_title"], t["preset_failed"].format(preset_name))
            return

        self.load_settings()
        self.status_label.setText(t["preset_applied"].format(preset_name))
        self.status_label.setStyleSheet("color: #CCCCCC;")