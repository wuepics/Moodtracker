import os
import random
from datetime import datetime

from kivy.app import App
from kivy.core.window import Window
from kivy.graphics import Color, Ellipse, Line, RoundedRectangle
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.filechooser import FileChooserListView
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.tabbedpanel import TabbedPanel, TabbedPanelItem
from kivy.uix.textinput import TextInput
from kivy.uix.widget import Widget

# Fenstergröße für Desktop-Test (wird auf Android automatisch angepasst)
Window.size = (460, 800)
Window.clearcolor = (0.11, 0.12, 0.15, 1)


class LogoHeader(BoxLayout):
    """Vektor-Logo ohne externe Bilddateien (Windows & Android kompatibel)."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = "horizontal"
        self.size_hint_y = None
        self.height = dp(74)
        self.padding = [dp(12), dp(8)]
        self.spacing = dp(12)

        with self.canvas.before:
            Color(0.16, 0.19, 0.24, 1)
            self.bg_rect = RoundedRectangle(
                pos=self.pos, size=self.size, radius=[dp(12)]
            )
        self.bind(pos=self._update_bg, size=self._update_bg)

        self.icon_box = Widget(size_hint=(None, None), size=(dp(54), dp(54)))
        self.icon_box.bind(pos=self._draw_icon, size=self._draw_icon)
        self.add_widget(self.icon_box)

        title_box = BoxLayout(orientation="vertical", spacing=dp(2))
        lbl_main = Label(
            text="[b]MOODTRACKER[/b]",
            markup=True,
            font_size="21sp",
            color=(0.35, 0.85, 0.75, 1),
            halign="left",
            valign="bottom",
        )
        lbl_main.bind(size=lbl_main.setter("text_size"))

        lbl_sub = Label(
            text="by Matze",
            font_size="14sp",
            italic=True,
            color=(0.75, 0.78, 0.82, 1),
            halign="left",
            valign="top",
        )
        lbl_sub.bind(size=lbl_sub.setter("text_size"))

        title_box.add_widget(lbl_main)
        title_box.add_widget(lbl_sub)
        self.add_widget(title_box)

    def _update_bg(self, *args):
        self.bg_rect.pos = self.pos
        self.bg_rect.size = self.size

    def _draw_icon(self, *args):
        self.icon_box.canvas.clear()
        x, y = self.icon_box.pos
        w, h = self.icon_box.size
        with self.icon_box.canvas:
            Color(0.35, 0.85, 0.75, 1)
            Ellipse(pos=(x + dp(2), y + dp(2)), size=(w - dp(4), h - dp(4)))
            Color(0.14, 0.16, 0.20, 1)
            Ellipse(pos=(x + dp(6), y + dp(6)), size=(w - dp(12), h - dp(12)))
            Color(0.98, 0.82, 0.25, 1)
            Ellipse(pos=(x + w * 0.30, y + h * 0.56), size=(dp(6), dp(6)))
            Ellipse(pos=(x + w * 0.58, y + h * 0.56), size=(dp(6), dp(6)))
            Line(
                circle=(x + w * 0.5, y + h * 0.45, w * 0.22, 120, 240),
                width=dp(2.2),
            )


class MoodTrackerApp(App):
    ENTRY_SEPARATOR = "=" * 52

    UPLIFTING_QUOTES = [
        "Ein Schritt nach dem anderen reicht vollkommen aus.",
        "Du hast schon ganz andere Tage gemeistert.",
        "Nicht jeder Tag muss perfekt sein, um ein guter Tag zu sein.",
        "Kleine Fortschritte sind immer noch Fortschritte.",
        "Atme kurz durch. Du machst das besser, als du denkst.",
        "Auch graue Tage ziehen irgendwann weiter.",
        "Fokus auf das, was du heute beeinflussen kannst.",
        "Du musst heute nicht alles lösen. Nur das Nächste.",
        "Ruhe ist keine Verschwendung, sondern Auftanken.",
        "Sei heute genauso fair zu dir wie zu einem guten Freund.",
    ]

    # 7 Stufen von 7 (Sehr gut) bis 1 (Sehr schlecht)
    MOOD_LEVELS = [
        {
            "score": 7,
            "face": "^_^",
            "label": "Top",
            "color": (0.20, 0.78, 0.45, 1),
        },
        {
            "score": 6,
            "face": ":)",
            "label": "Gut",
            "color": (0.42, 0.80, 0.38, 1),
        },
        {
            "score": 5,
            "face": ":]",
            "label": "Okay+",
            "color": (0.68, 0.80, 0.32, 1),
        },
        {
            "score": 4,
            "face": ":|",
            "label": "Neutral",
            "color": (0.90, 0.75, 0.25, 1),
        },
        {
            "score": 3,
            "face": ":/",
            "label": "Naja",
            "color": (0.92, 0.55, 0.22, 1),
        },
        {
            "score": 2,
            "face": ":(",
            "label": "Schlecht",
            "color": (0.88, 0.35, 0.25, 1),
        },
        {
            "score": 1,
            "face": "T_T",
            "label": "Mies",
            "color": (0.75, 0.20, 0.25, 1),
        },
    ]

    def build(self):
        self.title = "MOODTRACKER by Matze"
        self.selected_mood = None
        self.mood_buttons = []

        # Standard-TXT-Datei im plattformunabhängigen Datenverzeichnis
        os.makedirs(self.user_data_dir, exist_ok=True)
        self.current_txt_file = os.path.join(
            self.user_data_dir, "moodtracker_standard.txt"
        )
        self._ensure_file_exists(self.current_txt_file)

        root = BoxLayout(orientation="vertical", padding=dp(10), spacing=dp(8))

        # 1. Logo Header
        root.add_widget(LogoHeader())

        # 2. Aufbauende Worte (Random Quote Box)
        quote_box = BoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(64),
            padding=[dp(10), dp(6)],
            spacing=dp(8),
        )
        with quote_box.canvas.before:
            Color(0.18, 0.22, 0.28, 1)
            self.quote_rect = RoundedRectangle(
                pos=quote_box.pos, size=quote_box.size, radius=[dp(10)]
            )
        quote_box.bind(pos=self._update_quote_bg, size=self._update_quote_bg)
        self.quote_box = quote_box

        self.quote_label = Label(
            text=f'"{random.choice(self.UPLIFTING_QUOTES)}"',
            font_size="13.5sp",
            color=(0.92, 0.95, 0.98, 1),
            halign="left",
            valign="middle",
        )
        self.quote_label.bind(size=self.quote_label.setter("text_size"))

        btn_new_quote = Button(
            text="Neu",
            size_hint=(None, None),
            size=(dp(50), dp(42)),
            pos_hint={"center_y": 0.5},
            background_normal="",
            background_color=(0.28, 0.35, 0.45, 1),
            font_size="13sp",
        )
        btn_new_quote.bind(on_release=self.refresh_quote)

        quote_box.add_widget(self.quote_label)
        quote_box.add_widget(btn_new_quote)
        root.add_widget(quote_box)

        # Aktive Nutzer-Datei Info-Zeile
        self.active_file_label = Label(
            text=f"Aktive Datei: {os.path.basename(self.current_txt_file)}",
            size_hint_y=None,
            height=dp(20),
            font_size="12sp",
            color=(0.55, 0.85, 0.78, 1),
            halign="left",
        )
        self.active_file_label.bind(size=self.active_file_label.setter("text_size"))
        root.add_widget(self.active_file_label)

        # 3. Tabs (Eintrag, Verlauf & Dateien, Über)
        tabs = TabbedPanel(
            do_default_tab=False,
            tab_width=dp(135),
            background_color=(0.11, 0.12, 0.15, 1),
        )

        # --- TAB 1: EINTRAG ---
        tab_entry = TabbedPanelItem(text="Eintrag")
        entry_layout = BoxLayout(
            orientation="vertical", padding=dp(8), spacing=dp(8)
        )

        dt_label = Label(
            text="Datum & Uhrzeit:",
            size_hint_y=None,
            height=dp(22),
            halign="left",
            color=(0.8, 0.85, 0.9, 1),
        )
        dt_label.bind(size=dt_label.setter("text_size"))
        entry_layout.add_widget(dt_label)

        dt_row = BoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(42),
            spacing=dp(8),
        )
        now = datetime.now()
        self.date_input = TextInput(
            text=now.strftime("%d.%m.%Y"),
            multiline=False,
            hint_text="TT.MM.JJJJ",
            background_color=(0.18, 0.20, 0.25, 1),
            foreground_color=(1, 1, 1, 1),
            cursor_color=(0.35, 0.85, 0.75, 1),
            padding=[dp(10), dp(10)],
        )
        self.time_input = TextInput(
            text=now.strftime("%H:%M"),
            multiline=False,
            hint_text="SS:MM",
            size_hint_x=0.45,
            background_color=(0.18, 0.20, 0.25, 1),
            foreground_color=(1, 1, 1, 1),
            cursor_color=(0.35, 0.85, 0.75, 1),
            padding=[dp(10), dp(10)],
        )
        btn_now = Button(
            text="Jetzt",
            size_hint_x=0.35,
            background_normal="",
            background_color=(0.25, 0.30, 0.38, 1),
        )
        btn_now.bind(on_release=self.set_current_datetime)

        dt_row.add_widget(self.date_input)
        dt_row.add_widget(self.time_input)
        dt_row.add_widget(btn_now)
        entry_layout.add_widget(dt_row)

        mood_label = Label(
            text="Gemütszustand (Gut -> Schlecht):",
            size_hint_y=None,
            height=dp(24),
            halign="left",
            color=(0.8, 0.85, 0.9, 1),
        )
        mood_label.bind(size=mood_label.setter("text_size"))
        entry_layout.add_widget(mood_label)

        smiley_row = BoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(66),
            spacing=dp(4),
        )
        for item in self.MOOD_LEVELS:
            btn = Button(
                text=f"{item['face']}\n[size=11sp]{item['label']}[/size]",
                markup=True,
                halign="center",
                background_normal="",
                background_color=(0.18, 0.20, 0.25, 1),
                color=(0.95, 0.95, 0.95, 1),
                font_size="16sp",
            )
            btn.mood_data = item
            btn.bind(on_release=self.select_mood)
            self.mood_buttons.append(btn)
            smiley_row.add_widget(btn)
        entry_layout.add_widget(smiley_row)

        note_label = Label(
            text="Notizen zum Gemütszustand:",
            size_hint_y=None,
            height=dp(22),
            halign="left",
            color=(0.8, 0.85, 0.9, 1),
        )
        note_label.bind(size=note_label.setter("text_size"))
        entry_layout.add_widget(note_label)

        self.note_input = TextInput(
            hint_text="Was beschäftigt dich gerade? Was lief gut oder schlecht?",
            multiline=True,
            background_color=(0.18, 0.20, 0.25, 1),
            foreground_color=(1, 1, 1, 1),
            cursor_color=(0.35, 0.85, 0.75, 1),
            padding=[dp(10), dp(10)],
        )
        entry_layout.add_widget(self.note_input)

        btn_save = Button(
            text="Eintrag speichern (Auto-TXT)",
            size_hint_y=None,
            height=dp(48),
            background_normal="",
            background_color=(0.22, 0.68, 0.58, 1),
            font_size="15sp",
            bold=True,
        )
        btn_save.bind(on_release=self.save_entry)
        entry_layout.add_widget(btn_save)

        tab_entry.add_widget(entry_layout)
        tabs.add_widget(tab_entry)

        # --- TAB 2: VERLAUF & DATEI-VERWALTUNG ---
        tab_history = TabbedPanelItem(text="Verlauf / Datei")
        history_layout = BoxLayout(
            orientation="vertical", padding=dp(8), spacing=dp(8)
        )

        # Buttons für Mehrbenutzer-Dateien (Laden & Speichern unter)
        file_btn_row = BoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(42),
            spacing=dp(8),
        )
        btn_load_txt = Button(
            text="TXT laden (Nutzer)",
            background_normal="",
            background_color=(0.26, 0.38, 0.52, 1),
            font_size="13sp",
            bold=True,
        )
        btn_load_txt.bind(on_release=self.open_load_dialog)

        btn_save_as_txt = Button(
            text="TXT speichern unter...",
            background_normal="",
            background_color=(0.26, 0.48, 0.45, 1),
            font_size="13sp",
            bold=True,
        )
        btn_save_as_txt.bind(on_release=self.open_save_as_dialog)

        file_btn_row.add_widget(btn_load_txt)
        file_btn_row.add_widget(btn_save_as_txt)
        history_layout.add_widget(file_btn_row)

        # Scrollbare Verlaufsanzeige
        scroll = ScrollView()
        self.history_list = BoxLayout(
            orientation="vertical", size_hint_y=None, spacing=dp(8)
        )
        self.history_list.bind(minimum_height=self.history_list.setter("height"))
        scroll.add_widget(self.history_list)
        history_layout.add_widget(scroll)

        tab_history.add_widget(history_layout)
        tabs.add_widget(tab_history)

        # --- TAB 3: ÜBER ---
        tab_about = TabbedPanelItem(text="Über")
        about_scroll = ScrollView()
        about_text = (
            "[b]MOODTRACKER by Matze[/b]\n"
            "Version 1.1 (TXT Multi-User & Android Ready)\n\n"
            "[b]Zweck der Anwendung:[/b]\n"
            "Dieses Programm dient der persönlichen Selbstreflexion und "
            "Dokumentation der eigenen Stimmung im Alltag.\n\n"
            "[b]Mehrbenutzer-Funktion:[/b]\n"
            "Alle Einträge werden automatisch in der aktuell gewählten .txt-Datei "
            "gespeichert. Über 'TXT speichern unter...' können eigene Profile "
            "(z. B. matze.txt, person2.txt) angelegt und über 'TXT laden (Nutzer)' "
            "jederzeit gewechselt werden.\n\n"
            "[b]Rechtliche Hinweise & Haftungsausschluss:[/b]\n"
            "1. Nutzung auf eigene Gefahr: Die Anwendung wird ohne jegliche "
            "Gewährleistung bereitgestellt.\n"
            "2. Kein medizinischer Ersatz: Diese App ersetzt keine ärztliche, "
            "psychologische oder therapeutische Beratung, Diagnose oder Behandlung.\n"
            "3. Datenspeicherung: Alle eingegebenen Daten und Notizen werden "
            "ausschließlich lokal in Textdateien gespeichert. Für Backups und den "
            "Schutz vor unbefugtem Zugriff auf die Dateien ist der Nutzer selbst "
            "verantwortlich.\n\n"
            "Entwickelt von Mathias W."
        )
        lbl_about = Label(
            text=about_text,
            markup=True,
            size_hint_y=None,
            halign="left",
            valign="top",
            padding=(dp(10), dp(10)),
            color=(0.88, 0.90, 0.94, 1),
        )
        lbl_about.bind(
            width=lambda inst, val: setattr(inst, "text_size", (val, None)),
            texture_size=lambda inst, val: setattr(inst, "height", val[1]),
        )
        about_scroll.add_widget(lbl_about)
        tab_about.add_widget(about_scroll)
        tabs.add_widget(tab_about)

        root.add_widget(tabs)
        self.load_history()
        return root

    # --- UI HELFER ---

    def _update_quote_bg(self, *args):
        self.quote_rect.pos = self.quote_box.pos
        self.quote_rect.size = self.quote_box.size

    def refresh_quote(self, *args):
        current = self.quote_label.text.strip('"')
        choices = [q for q in self.UPLIFTING_QUOTES if q != current]
        self.quote_label.text = f'"{random.choice(choices)}"'

    def set_current_datetime(self, *args):
        now = datetime.now()
        self.date_input.text = now.strftime("%d.%m.%Y")
        self.time_input.text = now.strftime("%H:%M")

    def select_mood(self, btn):
        self.selected_mood = btn.mood_data
        for b in self.mood_buttons:
            if b == btn:
                b.background_color = b.mood_data["color"]
            else:
                b.background_color = (0.18, 0.20, 0.25, 1)

    def show_popup(self, title, message):
        box = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(10))
        lbl = Label(text=message, halign="center", valign="middle")
        lbl.bind(size=lbl.setter("text_size"))
        btn = Button(
            text="OK",
            size_hint_y=None,
            height=dp(40),
            background_normal="",
            background_color=(0.22, 0.68, 0.58, 1),
        )
        box.add_widget(lbl)
        box.add_widget(btn)
        popup = Popup(title=title, content=box, size_hint=(0.85, 0.36))
        btn.bind(on_release=popup.dismiss)
        popup.open()

    def _update_active_file(self, filepath):
        self.current_txt_file = filepath
        self.active_file_label.text = (
            f"Aktive Datei: {os.path.basename(self.current_txt_file)}"
        )
        self.load_history()

    # --- TXT SPEICHERN & LADEN LOGIK ---

    def _ensure_file_exists(self, filepath):
        if not os.path.exists(filepath):
            parent = os.path.dirname(filepath)
            if parent:
                os.makedirs(parent, exist_ok=True)
            with open(filepath, "w", encoding="utf-8") as f:
                f.write("MOODTRACKER by Matze - Stimmungsprotokoll\n")
                f.write(f"{self.ENTRY_SEPARATOR}\n")

    def save_entry(self, *args):
        if not self.selected_mood:
            self.show_popup(
                "Hinweis", "Bitte wähle zuerst einen Smiley für deine Stimmung aus."
            )
            return

        date_str = self.date_input.text.strip()
        time_str = self.time_input.text.strip()
        note_str = self.note_input.text.strip() or "(Keine Notiz)"

        if not date_str or not time_str:
            self.show_popup("Hinweis", "Bitte Datum und Uhrzeit angeben.")
            return

        entry = {
            "date": date_str,
            "time": time_str,
            "score": self.selected_mood["score"],
            "face": self.selected_mood["face"],
            "label": self.selected_mood["label"],
            "note": note_str,
        }

        entries = self._read_entries_from_txt(self.current_txt_file)
        entries.insert(0, entry)
        self._write_entries_to_txt(self.current_txt_file, entries)

        # Formular zurücksetzen
        self.note_input.text = ""
        self.selected_mood = None
        for b in self.mood_buttons:
            b.background_color = (0.18, 0.20, 0.25, 1)

        self.load_history()
        self.show_popup(
            "Gespeichert",
            f"Automatisch gespeichert in:\n{os.path.basename(self.current_txt_file)}",
        )

    def _write_entries_to_txt(self, filepath, entries):
        parent = os.path.dirname(filepath)
        if parent:
            os.makedirs(parent, exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write("MOODTRACKER by Matze - Stimmungsprotokoll\n")
            f.write(f"{self.ENTRY_SEPARATOR}\n")
            for item in entries:
                f.write(f"Datum: {item['date']} | Uhrzeit: {item['time']}\n")
                f.write(
                    f"Stimmung: {item['face']} | Bewertung: {item['label']} ({item['score']}/7)\n"
                )
                f.write("Notiz:\n")
                f.write(f"{item['note']}\n")
                f.write(f"{self.ENTRY_SEPARATOR}\n")

    def _read_entries_from_txt(self, filepath):
        if not os.path.exists(filepath):
            return []
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
        except OSError:
            return []

        blocks = content.split(self.ENTRY_SEPARATOR)
        entries = []
        for block in blocks:
            lines = [line.rstrip() for line in block.strip().splitlines()]
            if len(lines) < 3:
                continue
            if not lines[0].startswith("Datum:"):
                continue

            try:
                # Zeile 1: Datum: TT.MM.JJJJ | Uhrzeit: SS:MM
                dt_parts = lines[0].split("|")
                date_val = dt_parts[0].replace("Datum:", "").strip()
                time_val = (
                    dt_parts[1].replace("Uhrzeit:", "").strip()
                    if len(dt_parts) > 1
                    else ""
                )

                # Zeile 2: Stimmung: ^_^ | Bewertung: Top (7/7)
                mood_parts = lines[1].split("|")
                face_val = mood_parts[0].replace("Stimmung:", "").strip()
                rating_raw = (
                    mood_parts[1].replace("Bewertung:", "").strip()
                    if len(mood_parts) > 1
                    else ""
                )

                label_val = rating_raw
                score_val = 4
                if "(" in rating_raw and "/7)" in rating_raw:
                    label_val = rating_raw.split("(")[0].strip()
                    score_part = rating_raw.split("(")[1].split("/7)")[0].strip()
                    score_val = int(score_part)

                # Zeile 3+: Notiz: ...
                note_lines = []
                in_note = False
                for line in lines[2:]:
                    if line.startswith("Notiz:"):
                        in_note = True
                        rest = line.replace("Notiz:", "", 1).strip()
                        if rest:
                            note_lines.append(rest)
                    elif in_note:
                        note_lines.append(line)

                entries.append(
                    {
                        "date": date_val,
                        "time": time_val,
                        "face": face_val,
                        "label": label_val,
                        "score": score_val,
                        "note": "\n".join(note_lines).strip() or "(Keine Notiz)",
                    }
                )
            except (ValueError, IndexError):
                continue

        return entries

    def load_history(self):
        self.history_list.clear_widgets()
        entries = self._read_entries_from_txt(self.current_txt_file)
        if not entries:
            empty_lbl = Label(
                text="Noch keine Einträge in dieser TXT-Datei.",
                size_hint_y=None,
                height=dp(40),
                color=(0.7, 0.7, 0.7, 1),
            )
            self.history_list.add_widget(empty_lbl)
            return

        for item in entries:
            card_text = (
                f"[b]{item['date']} um {item['time']} Uhr[/b]  |  "
                f"{item['face']} ({item['label']} - {item['score']}/7)\n"
                f"{item['note']}"
            )
            lbl = Label(
                text=card_text,
                markup=True,
                size_hint_y=None,
                halign="left",
                valign="top",
                padding=(dp(8), dp(8)),
                color=(0.92, 0.94, 0.96, 1),
            )
            lbl.bind(
                width=lambda inst, val: setattr(inst, "text_size", (val, None)),
                texture_size=lambda inst, val: setattr(inst, "height", val[1] + dp(12)),
            )
            self.history_list.add_widget(lbl)

    # --- DATEIDIALOGE (PLATTFORMUNABHÄNGIG FÜR WINDOWS & ANDROID) ---

    def _get_default_browse_dir(self):
        # Startet im Ordner der aktuellen Datei (oder im Nutzer-Datenordner)
        current_dir = os.path.dirname(self.current_txt_file)
        if current_dir and os.path.exists(current_dir):
            return current_dir
        return self.user_data_dir

    def open_load_dialog(self, *args):
        content = BoxLayout(orientation="vertical", spacing=dp(8), padding=dp(8))
        filechooser = FileChooserListView(
            path=self._get_default_browse_dir(), filters=["*.txt"]
        )
        content.add_widget(filechooser)

        btn_row = BoxLayout(
            orientation="horizontal", size_hint_y=None, height=dp(42), spacing=dp(8)
        )
        btn_cancel = Button(
            text="Abbrechen",
            background_normal="",
            background_color=(0.35, 0.35, 0.40, 1),
        )
        btn_select = Button(
            text="Laden",
            background_normal="",
            background_color=(0.22, 0.68, 0.58, 1),
        )
        btn_row.add_widget(btn_cancel)
        btn_row.add_widget(btn_select)
        content.add_widget(btn_row)

        popup = Popup(
            title="Nutzer-TXT-Datei auswählen",
            content=content,
            size_hint=(0.92, 0.82),
        )
        btn_cancel.bind(on_release=popup.dismiss)

        def on_load(_):
            if filechooser.selection:
                chosen_file = filechooser.selection[0]
                self._update_active_file(chosen_file)
                popup.dismiss()
                self.show_popup(
                    "Datei geladen",
                    f"Aktives Profil gewechselt zu:\n{os.path.basename(chosen_file)}",
                )
            else:
                self.show_popup("Hinweis", "Bitte wähle eine .txt-Datei aus der Liste.")

        btn_select.bind(on_release=on_load)
        popup.open()

    def open_save_as_dialog(self, *args):
        content = BoxLayout(orientation="vertical", spacing=dp(8), padding=dp(8))
        filechooser = FileChooserListView(
            path=self._get_default_browse_dir(), filters=["*.txt"]
        )
        content.add_widget(filechooser)

        filename_input = TextInput(
            text=os.path.basename(self.current_txt_file),
            hint_text="Dateiname.txt (z. B. matze.txt)",
            multiline=False,
            size_hint_y=None,
            height=dp(40),
            background_color=(0.18, 0.20, 0.25, 1),
            foreground_color=(1, 1, 1, 1),
            padding=[dp(8), dp(8)],
        )
        content.add_widget(filename_input)

        # Übernimmt Namen, falls eine bestehende Datei angeklickt wird
        def on_selection(_, selection):
            if selection:
                filename_input.text = os.path.basename(selection[0])

        filechooser.bind(selection=on_selection)

        btn_row = BoxLayout(
            orientation="horizontal", size_hint_y=None, height=dp(42), spacing=dp(8)
        )
        btn_cancel = Button(
            text="Abbrechen",
            background_normal="",
            background_color=(0.35, 0.35, 0.40, 1),
        )
        btn_save = Button(
            text="Speichern & Aktivieren",
            background_normal="",
            background_color=(0.22, 0.68, 0.58, 1),
        )
        btn_row.add_widget(btn_cancel)
        btn_row.add_widget(btn_save)
        content.add_widget(btn_row)

        popup = Popup(
            title="TXT speichern unter (Neues Profil / Backup)",
            content=content,
            size_hint=(0.92, 0.85),
        )
        btn_cancel.bind(on_release=popup.dismiss)

        def on_save_as(_):
            raw_name = filename_input.text.strip()
            if not raw_name:
                self.show_popup("Hinweis", "Bitte einen Dateinamen eingeben.")
                return
            if not raw_name.lower().endswith(".txt"):
                raw_name += ".txt"

            target_path = os.path.join(filechooser.path, raw_name)
            current_entries = self._read_entries_from_txt(self.current_txt_file)
            self._write_entries_to_txt(target_path, current_entries)
            self._update_active_file(target_path)
            popup.dismiss()
            self.show_popup(
                "Gespeichert",
                f"Datei gespeichert und als aktives Profil gesetzt:\n{raw_name}",
            )

        btn_save.bind(on_release=on_save_as)
        popup.open()


if __name__ == "__main__":
    MoodTrackerApp().run()