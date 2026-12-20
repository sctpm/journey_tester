import unittest
import tester

class FilterTargets(unittest.TestCase):
    def test_uses_visible_category_label_for_oversized_filter_frame(self):
        snapshot = '@e1 Application "NewsReader"\n  @e2 Button "Category, Category filter" val="Technology" (10,0 100x260)\n    @e3 StaticText "Technology" (20,230 70x20)\n'
        self.assertEqual(tester.filter_target(snapshot, '@e2'), ('category_menu','@e3'))
    def test_selects_only_unselected_category(self):
        snapshot = '@e1 Application "NewsReader"\n  @e2 Button "World" (0,0 10x10)\n  @e3 Button "Technology" (0,0 10x10) [selected]\n'
        self.assertEqual(tester.filter_target(snapshot,'@e2'),('category_choice','@e2'))
        self.assertIsNone(tester.filter_target(snapshot,'@e3'))
    def test_only_article_rows_inside_news_collection(self):
        snapshot = '@e1 CollectionView "Search news articles"\n  @e2 Cell\n    @e3 Button "Article headline" (0,0 10x10)\n      @e4 Button "Star article" (0,0 10x10)\n'
        self.assertEqual(tester.filter_target(snapshot,'@e3'),('article','@e3'))
        self.assertIsNone(tester.filter_target(snapshot,'@e4'))
        self.assertIsNone(tester.filter_target('@e1 Button "Something else"','@e1'))

if __name__ == '__main__': unittest.main()
