"""
单元测试 - 测试所有核心模块
运行: python tests.py
"""

import sys
import os
import unittest

# 添加项目目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


class TestSmartMatcher(unittest.TestCase):
    """测试智能匹配引擎 (v2.0)—Phase 1 精确 / Phase 2 核心精确 / Phase 3 模糊+惩罚"""

    def setUp(self):
        from matcher import Matcher, smart_match_score, extract_core_name
        self.extract = extract_core_name
        self.smart_score = smart_match_score
        self.matcher = Matcher(match_type="智能匹配", threshold=0.5)

    # ---- extract_core_name 单元测试 ----

    def test_extract_core_chinese_full(self):
        """剥离完整中文后缀"""
        self.assertEqual(self.extract("北京科技有限公司"), "北京科技")
        self.assertEqual(self.extract("阿里巴巴股份有限公司"), "阿里巴巴")
        self.assertEqual(self.extract("腾讯集团有限公司"), "腾讯")

    def test_extract_core_chinese_short(self):
        """剥离短后缀"""
        self.assertEqual(self.extract("华为技术有限公司"), "华为技术")
        self.assertEqual(self.extract("张三有限责任公司"), "张三")

    def test_extract_core_chinese_conservative(self):
        """短名称(≤4字)不剥离末尾'公司'"""
        original = "ABC公司"
        self.assertEqual(self.extract(original), original)  # 少于5字时不动

    def test_extract_core_no_suffix(self):
        """无后缀时返回原字符串"""
        self.assertEqual(self.extract("北京科技"), "北京科技")
        self.assertEqual(self.extract("朝阳"), "朝阳")

    def test_extract_core_english(self):
        """剥离英文后缀"""
        self.assertEqual(self.extract("ABC Ltd"), "ABC")
        self.assertEqual(self.extract("ABC Limited"), "ABC")
        self.assertEqual(self.extract("Acme Inc"), "Acme")
        self.assertEqual(self.extract("Tech Corp."), "Tech")
        self.assertEqual(self.extract("Global LLC"), "Global")

    def test_extract_core_empty(self):
        """空字符串处理"""
        self.assertEqual(self.extract(""), "")
        self.assertEqual(self.extract(None), None)

    # ---- smart_match_score Phase 1 ----

    def test_smart_phase1_exact(self):
        """Phase 1: 完全相等 → 1.0"""
        self.assertEqual(self.smart_score("ABC", "ABC"), 1.0)
        self.assertEqual(self.smart_score("abc", "ABC"), 1.0)

    def test_smart_phase1_exact_chinese(self):
        """Phase 1: 中文精确匹配"""
        self.assertEqual(self.smart_score("北京科技有限公司", "北京科技有限公司"), 1.0)

    # ---- smart_match_score Phase 2 ----

    def test_smart_phase2_core_exact(self):
        """Phase 2: 剥离后缀后核心名相等 → 1.0"""
        self.assertEqual(self.smart_score("北京科技有限公司", "北京科技"), 1.0)
        self.assertEqual(self.smart_score("ABC Ltd", "ABC"), 1.0)
        self.assertEqual(self.smart_score("阿里巴巴股份有限公司", "阿里巴巴"), 1.0)

    # ---- smart_match_score Phase 3 ----

    def test_smart_phase3_valid_abbreviation(self):
        """Phase 3: 合法缩写(朝阳→北京市朝阳区) → 高于阈值"""
        score = self.smart_score("北京市朝阳区", "朝阳")
        self.assertGreaterEqual(score, 0.5)

    def test_smart_phase3_valid_location(self):
        """Phase 3: 合法地区匹配(北京朝阳→北京市朝阳区) → 高于阈值"""
        score = self.smart_score("北京市朝阳区", "北京朝阳")
        self.assertGreaterEqual(score, 0.5)

    # ---- smart_match_score 前缀惩罚 ----

    def test_smart_phase3_prefix_penalty(self):
        """Phase 3: '北京科技' vs '南京科技'(不同前缀) → 低于阈值0.5"""
        score = self.smart_score("北京科技有限公司", "南京科技有限公司")
        self.assertLess(score, 0.5)

    def test_smart_phase3_no_false_positive_shared_suffix(self):
        """Phase 3: 共享后缀的不同公司 → 低于阈值0.5"""
        score = self.smart_score("天津物流有限公司", "北京科技有限公司")
        self.assertLess(score, 0.5)

    # ---- Matcher 类集成测试 ----

    def test_smart_matcher_find_exact(self):
        """智能匹配模式下精确查找"""
        match, score, idx = self.matcher.find_match("张三", ["李四", "张三", "王五"])
        self.assertEqual(match, "张三")
        self.assertEqual(score, 1.0)

    def test_smart_matcher_find_core_match(self):
        """智能匹配模式下核心名精确查找"""
        match, score, idx = self.matcher.find_match("北京科技有限公司",
                                                     ["上海公司", "北京科技", "南京公司"])
        self.assertEqual(match, "北京科技")

    def test_smart_matcher_find_fuzzy(self):
        """智能匹配模式下模糊查找(朝阳→北京市朝阳区)"""
        match, score, idx = self.matcher.find_match("朝阳",
                                                     ["上海浦东", "北京市朝阳区", "广州天河"])
        self.assertEqual(match, "北京市朝阳区")
        self.assertGreaterEqual(score, 0.5)

    def test_smart_matcher_rejects_false_positive(self):
        """智能匹配拒绝不同公司的假匹配"""
        match, score, idx = self.matcher.find_match("北京科技有限公司",
                                                     ["南京科技有限公司", "上海公司"])
        # 不应匹配到"南京科技有限公司"(共享有限公司后缀)
        if match is not None:
            self.assertEqual(match, "上海公司")  # 允许匹配到其他，但不能是南京科技
            self.assertLess(score, 0.6)  # 但得分应该很低


class TestMatcher(unittest.TestCase):
    """测试匹配引擎"""

    def setUp(self):
        from matcher import Matcher
        self.exact_matcher = Matcher(match_type="精确匹配")
        self.fuzzy_matcher = Matcher(match_type="模糊匹配")

    # ---- 字符重叠相似度测试 ----

    def test_character_overlap_exact(self):
        from matcher import character_overlap_similarity
        self.assertEqual(character_overlap_similarity("ABCDEFG", "ABCDEFG"), 1.0)

    def test_character_overlap_partial(self):
        from matcher import character_overlap_similarity
        score = character_overlap_similarity("ABCDEFG", "ABC")
        self.assertAlmostEqual(score, 3/7)

    def test_character_overlap_discontiguous(self):
        from matcher import character_overlap_similarity
        score = character_overlap_similarity("ABCDEFG", "ABDG")
        self.assertAlmostEqual(score, 4/7)

    def test_character_overlap_chinese(self):
        from matcher import character_overlap_similarity
        score = character_overlap_similarity("北京市朝阳区", "朝阳")
        # 6 unique chars (北/京/市/朝/阳/区), 2 shared (朝/阳)
        self.assertAlmostEqual(score, 2/6)

    def test_character_overlap_empty(self):
        from matcher import character_overlap_similarity
        self.assertEqual(character_overlap_similarity("", ""), 1.0)
        self.assertEqual(character_overlap_similarity("", "ABC"), 0.0)
        self.assertEqual(character_overlap_similarity("ABC", ""), 0.0)

    def test_character_overlap_case_insensitive(self):
        from matcher import character_overlap_similarity
        self.assertEqual(character_overlap_similarity("Abc", "abc"), 1.0)

    def test_character_overlap_no_match(self):
        from matcher import character_overlap_similarity
        self.assertEqual(character_overlap_similarity("ABC", "XYZ"), 0.0)

    # ---- 模糊匹配得分测试 ----

    def test_fuzzy_match_score(self):
        from matcher import fuzzy_match_score
        score = fuzzy_match_score("ABC", "ABDG")
        self.assertGreater(score, 0.5)

    def test_fuzzy_match_chinese(self):
        from matcher import fuzzy_match_score
        # "北京市朝阳区" 匹配 "朝阳" - 朝阳是连续的
        score = fuzzy_match_score("北京市朝阳区", "朝阳")
        self.assertGreater(score, 0.3)

    def test_fuzzy_match_no_match(self):
        from matcher import fuzzy_match_score
        score = fuzzy_match_score("ABC", "XYZ")
        self.assertEqual(score, 0.0)

    # ---- 最佳匹配查找测试 ----

    def test_find_best_match(self):
        from matcher import find_best_match
        best, score, idx = find_best_match("ABC", ["DEF", "ABDG", "XYZ"])
        self.assertEqual(best, "ABDG")
        self.assertGreater(score, 0)

    def test_find_best_match_no_candidates(self):
        from matcher import find_best_match
        best, score, idx = find_best_match("ABC", [])
        self.assertIsNone(best)
        self.assertEqual(score, 0.0)
        self.assertEqual(idx, -1)

    def test_find_best_match_threshold(self):
        from matcher import find_best_match
        best, score, idx = find_best_match("ABC", ["XYZ", "123"])
        self.assertIsNone(best)

    # ---- Matcher 类测试 ----

    def test_exact_match(self):
        self.assertTrue(self.exact_matcher.is_match("ABC", "ABC"))
        self.assertTrue(self.exact_matcher.is_match("abc", "ABC"))
        self.assertFalse(self.exact_matcher.is_match("ABC", "ABD"))

    def test_fuzzy_match(self):
        self.assertTrue(self.fuzzy_matcher.is_match("ABC", "ABDG"))
        self.assertTrue(self.fuzzy_matcher.is_match("ABCDEFG", "ABC"))
        self.assertFalse(self.fuzzy_matcher.is_match("ABC", "XYZ"))

    def test_matcher_find_exact(self):
        match, score, idx = self.exact_matcher.find_match("张三", ["李四", "张三", "王五"])
        self.assertEqual(match, "张三")
        self.assertEqual(idx, 1)

    def test_matcher_find_exact_case(self):
        match, score, idx = self.exact_matcher.find_match("ZHANGSAN", ["LISI", "zhangsan", "WANGWU"])
        self.assertEqual(match, "zhangsan")
        self.assertEqual(idx, 1)

    def test_matcher_find_fuzzy(self):
        from matcher import Matcher
        matcher = Matcher(match_type="模糊匹配", threshold=0.3)
        match, score, idx = matcher.find_match("北京市朝阳区",
                                               ["上海用户", "朝阳用户", "广州用户"])
        self.assertIsNotNone(match)

    def test_matcher_stats(self):
        from matcher import Matcher
        src = [["张三"], ["李四"], ["王五"]]
        tgt = [["张三"], ["李四"]]
        matcher = Matcher(match_type="精确匹配")
        updates = matcher.match_and_update(src, tgt, 0, 0, [0], [0], has_header=False)
        self.assertEqual(matcher.stats['matched'], 2)
        self.assertEqual(matcher.stats['unmatched'], 1)


class TestFileHandler(unittest.TestCase):
    """测试文件处理器"""

    def setUp(self):
        self.test_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "test_data")
        os.makedirs(self.test_dir, exist_ok=True)

    def test_file_type_detection(self):
        from file_handler import FileHandler
        self.assertEqual(FileHandler.get_file_type("test.xlsx"), '.xlsx')
        self.assertEqual(FileHandler.get_file_type("test.docx"), '.docx')
        self.assertEqual(FileHandler.get_file_type("test.pptx"), '.pptx')
        with self.assertRaises(Exception):
            FileHandler.get_file_type("test.txt")

    def test_read_write_xlsx(self):
        from file_handler import FileHandler
        from openpyxl import Workbook

        # 创建测试文件
        test_file = os.path.join(self.test_dir, "test_read_write.xlsx")
        wb = Workbook()
        ws = wb.active
        ws.title = "测试表"
        ws.cell(row=1, column=1, value="名称")
        ws.cell(row=1, column=2, value="数值")
        ws.cell(row=2, column=1, value="苹果")
        ws.cell(row=2, column=2, value=10)
        ws.cell(row=3, column=1, value="香蕉")
        ws.cell(row=3, column=2, value=20)
        wb.save(test_file)
        wb.close()

        # 读取验证
        data = FileHandler.read_file(test_file)
        self.assertIn('sheets', data)
        self.assertIn('测试表', data['sheets'])
        sheet = data['sheets']['测试表']
        self.assertEqual(sheet['headers'], ["名称", "数值"])
        self.assertEqual(len(sheet['rows']), 2)

        # 清理
        os.remove(test_file)

    def test_get_xlsx_sheets(self):
        from file_handler import FileHandler
        from openpyxl import Workbook

        test_file = os.path.join(self.test_dir, "test_sheets.xlsx")
        wb = Workbook()
        wb.create_sheet("第一页")
        wb.create_sheet("第二页")
        wb.save(test_file)
        wb.close()

        sheets = FileHandler.get_xlsx_sheets(test_file)
        # 默认 Sheet + 两张新表
        self.assertIn("第一页", sheets)
        self.assertIn("第二页", sheets)

        os.remove(test_file)

    def test_update_xlsx_cells(self):
        from file_handler import FileHandler
        from openpyxl import Workbook

        test_file = os.path.join(self.test_dir, "test_update.xlsx")
        wb = Workbook()
        ws = wb.active
        ws.title = "Sheet1"
        ws.cell(row=1, column=1, value="Name")
        ws.cell(row=2, column=1, value="Old")
        wb.save(test_file)
        wb.close()

        updated = FileHandler.update_xlsx_cells(test_file, "Sheet1", [(2, 1, "New")])
        self.assertEqual(updated, 1)

        # 验证更新
        data = FileHandler.read_file(test_file)
        self.assertEqual(data['sheets']['Sheet1']['rows'][0][0], "New")

        os.remove(test_file)


if __name__ == '__main__':
    unittest.main(verbosity=2)
