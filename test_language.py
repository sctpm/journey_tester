import unittest
import language

SCREEN = '''  @e10 Button "Language, Language filter" val="French" (10,0 62x260)
    @e11 StaticText "FR" (20,230 22x20)
  @e13 CollectionView "Search news articles"
    @e14 Cell (10,270 100x100)
      @e15 Button "Le conseil vote le budget" (10,270 100x100)
    @e16 Cell (10,950 100x100) [offscreen]
      @e17 Button "Other" (10,950 100x100)
'''
MENU = '''  CollectionView
    @e2 Button "EN" (0,0 10x10)
    @e3 Button "FR" (0,0 10x10)
'''

class LanguageJourney(unittest.TestCase):
    def test_language_picker_uses_visible_child(self):
        self.assertEqual(language.target(SCREEN, '@e10', 0), ('language_menu', '@e11'))
        self.assertIsNone(language.target(SCREEN, '@e15', 0))

    def test_bare_ref_still_requires_a_current_allowed_control(self):
        self.assertEqual(language.target(SCREEN, 'e10', 0), ('language_menu', '@e11'))
        self.assertIsNone(language.target(SCREEN, 'e15', 0))
        self.assertIsNone(language.target(SCREEN, 'e999', 0))

    def test_requires_non_english_then_english(self):
        self.assertIsNotNone(language.target(MENU, '@e3', 0))
        self.assertIsNone(language.target(MENU, '@e2', 0))
        self.assertIsNone(language.target(MENU, '@e3', 1))
        self.assertIsNotNone(language.target(MENU, '@e2', 1))
        self.assertIsNone(language.target(MENU, '@e2', 2))

    def test_feed_scopes_titles_to_visible_rows(self):
        self.assertEqual(language.visible_feed(SCREEN), {'expected':'fr','titles':['Le conseil vote le budget']})
        self.assertIsNone(language.visible_feed(MENU))
