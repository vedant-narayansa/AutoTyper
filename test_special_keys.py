import unittest
from contextlib import contextmanager

from pynput.keyboard import Key

from special_keys import parse_special_keys
from typing_engine import TypingWorker


def chars(text):
    return [('char', c) for c in text]


class ParseSpecialKeysTests(unittest.TestCase):
    def test_plain_text(self):
        self.assertEqual(parse_special_keys("hi"), chars("hi"))

    def test_single_key(self):
        self.assertEqual(
            parse_special_keys("a{DOWN}b"),
            chars("a") + [('keys', (), Key.down, 1)] + chars("b"),
        )

    def test_repeat_and_case_insensitive(self):
        self.assertEqual(parse_special_keys("{down 3}"), [('keys', (), Key.down, 3)])

    def test_combo_with_char(self):
        self.assertEqual(parse_special_keys("{CTRL+A}"), [('keys', (Key.ctrl,), 'a', 1)])

    def test_combo_with_several_modifiers(self):
        self.assertEqual(
            parse_special_keys("{ctrl+shift+left 2}"),
            [('keys', (Key.ctrl, Key.shift), Key.left, 2)],
        )

    def test_wait(self):
        self.assertEqual(parse_special_keys("{WAIT 1.5}"), [('wait', 1.5)])
        self.assertEqual(parse_special_keys("{WAIT}"), [('wait', 1.0)])

    def test_unrecognized_braces_are_literal(self):
        for text in ("{hello}", "{ }", "{A}", "if (x) { return; }", "{DOWN", "{{", "{CTRL+}"):
            self.assertEqual(parse_special_keys(text), chars(text), text)

    def test_invalid_arguments_are_literal(self):
        for text in ("{DOWN 0}", "{DOWN abc}", "{DOWN 1000}", "{DOWN 1 2}", "{WAIT 0}", "{WAIT nan}", "{WAIT x}"):
            self.assertEqual(parse_special_keys(text), chars(text), text)

    def test_token_inside_literal_braces(self):
        self.assertEqual(
            parse_special_keys("{x {TAB}}"),
            chars("{x ") + [('keys', (), Key.tab, 1)] + chars("}"),
        )


class FakeKeyboard:
    def __init__(self):
        self.events = []
        self.held = []

    def type(self, char):
        self.events.append(('type', char))

    def tap(self, key):
        self.events.append(('tap', tuple(self.held), key))

    @contextmanager
    def pressed(self, *keys):
        self.held.extend(keys)
        try:
            yield
        finally:
            del self.held[len(self.held) - len(keys):]


class TypingWorkerSpecialKeysTests(unittest.TestCase):
    def test_worker_types_text_and_presses_keys(self):
        worker = TypingWorker("ab{DOWN 2}{CTRL+A}{WAIT 0.01}c", wpm=0, human_like=False)
        worker.keyboard = FakeKeyboard()
        progress = []
        worker.progress.connect(progress.append)

        worker.run()

        self.assertEqual(worker.keyboard.events, [
            ('type', 'a'),
            ('type', 'b'),
            ('tap', (), Key.down),
            ('tap', (), Key.down),
            ('tap', (Key.ctrl,), 'a'),
            ('type', 'c'),
        ])
        self.assertEqual(worker.keyboard.held, [])
        self.assertEqual(progress, [1, 2, 3, 4, 5, 6])


if __name__ == "__main__":
    unittest.main()
