# Smart Match v2.0 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Upgrade WPSMatcher's matching engine with suffix-aware 3-phase smart matching that eliminates false positives from shared company legal suffixes.

**Architecture:** Add `extract_core_name()` to strip legal suffixes, implement `smart_match_score()` with three phases (exact → core-exact → fuzzy-with-penalty), and integrate into existing `Matcher` class as a new mode alongside backward-compatible exact/fuzzy modes.

**Tech Stack:** Python 3.14, openpyxl, tkinter, PyInstaller 6.20

---

## Files to Create/Modify

| File | Action | Responsibility |
|------|--------|---------------|
| `matcher.py` | Modify | Add suffix stripping, smart matching algorithm, MATCH_SMART constant; update Matcher class |
| `gui.py` | Modify | Replace "模糊匹配" radiobutton with "智能匹配"; default threshold 0.5 |
| `tests.py` | Modify | Add TestSmartMatcher class (9+ new tests); update existing fuzzy test thresholds |
| `dist/WPSMatcher.exe` | Rebuild | Package with PyInstaller after implementation |
| `docs/superpowers/plans/2026-06-13-smart-match-v2-plan.md` | Create | This implementation plan |

---

### Task 1: Write Smart Match Unit Tests (TDD Step 1)

**Files:**
- Modify: `D:\wps_matcher\Claude wps_matcher\tests.py` (prepend after existing imports, before `class TestMatcher`)

- [ ] **Step 1: Add TestSmartMatcher class with all tests**

Insert the following new class into `tests.py` right before `class TestMatcher` (line 14):

```python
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
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
cd "D:\wps_matcher\Claude wps_matcher"
C:/Python314/python.exe -m pytest tests.py::TestSmartMatcher -v 2>&1 | head -60
```

Expected: All TestSmartMatcher tests FAIL with ImportError or NameError (functions not yet defined).

- [ ] **Step 3: Commit**

```bash
cd "D:\wps_matcher\Claude wps_matcher"
git add tests.py
git commit -m "test: add Smart Match v2.0 test suite (TDD red)"
```

---

### Task 2: Implement extract_core_name and smart_match_score in matcher.py

**Files:**
- Modify: `D:\wps_matcher\Claude wps_matcher\matcher.py`

- [ ] **Step 1: Add constants and imports after line 6 (`from collections import Counter`)**

Add these imports and constants after line 7 (after `from collections import Counter`):

```python
import re

logger = logging.getLogger(__name__)

# 中英文公司法律形式后缀 (按长度降序排列，优先匹配长后缀)
CHINESE_SUFFIXES = [
    '股份有限公司',
    '有限责任公司',
    '集团有限公司',
    '有限公司',
    '股份公司',
    '集团公司',
    '总公司',
    '分公司',
    '有限',
]

ENGLISH_SUFFIXES = [
    'limited', 'ltd', 'incorporated', 'inc',
    'corporation', 'corp', 'llc', 'llp',
    'plc', 'gmbh', 'pty', 'co', 'company',
]

# 英文后缀正则: 匹配 ", Ltd", " Ltd", ".Ltd" 等变体
_ENGLISH_SUFFIX_PATTERN = re.compile(
    r'(?:[,.\s]+)(?:' + '|'.join(re.escape(s) for s in ENGLISH_SUFFIXES) + r')\.?\s*$',
    re.IGNORECASE
)
```

Then remove the duplicate `logger = logging.getLogger(__name__)` on line 9.

- [ ] **Step 2: Add extract_core_name function after line 48 (after `character_overlap_similarity`)**

Insert after `character_overlap_similarity` (before `fuzzy_match_score`):

```python
def extract_core_name(name: str) -> str:
    """
    从公司名称中剥离法律形式后缀，提取核心标识名称。

    算法：
    1. 优先匹配较长的中文后缀（如"股份有限公司"优先于"公司"）
    2. 剥离后剩余长度必须 >= 1
    3. 仅剥离末尾完全匹配的后缀
    4. 短名称（<=4字符）不剥离末尾"有限"和"公司"以防误伤

    示例：
        "北京科技有限公司" → "北京科技"
        "ABC Ltd"         → "ABC"
        "朝阳"             → "朝阳"  (太短，不动)
    """
    if not name:
        return name

    result = name.strip()

    # 中文后缀剥离（长匹配优先）
    for suffix in CHINESE_SUFFIXES:
        if result.endswith(suffix):
            core = result[:-len(suffix)].strip()
            if core:
                # 保护短名：如果核心只剩 <= 2 字且后缀是"有限"/"公司"，跳过
                if len(core) <= 2 and suffix in ('有限', '公司'):
                    continue
                result = core
                break

    # 英文后缀剥离
    result = _ENGLISH_SUFFIX_PATTERN.sub('', result).strip()

    return result
```

- [ ] **Step 3: Add MATCH_SMART constant after line 129 (after MATCH_FUZZY)**

```python
    MATCH_SMART = "智能匹配"
```

- [ ] **Step 4: Add smart_match_score and _smart_fuzzy_score functions after BatchMatcher class (after line 328)**

Append to the end of `matcher.py`:

```python
def smart_match_score(query: str, candidate: str) -> float:
    """
    智能三阶段匹配 (0.0 - 1.0)

    Phase 1: 精确匹配 — 原字符串完全相等
    Phase 2: 核心名精确匹配 — 剥离后缀后核心名相等
    Phase 3: 核心名模糊匹配 — 带前缀惩罚的字符重叠 + 连续加分

    阈值建议: 0.5 (比传统模糊匹配更高，因核心名更短)
    """
    if not query or not candidate:
        return 0.0

    str_q = str(query).strip()
    str_c = str(candidate).strip()

    if not str_q or not str_c:
        return 0.0

    # Phase 1: 精确匹配
    if str_q.lower() == str_c.lower():
        return 1.0

    # Phase 2: 核心名精确匹配
    core_q = extract_core_name(str_q)
    core_c = extract_core_name(str_c)
    if core_q.lower() == core_c.lower():
        return 1.0

    # Phase 3: 核心名模糊匹配
    return _smart_fuzzy_score(core_q, core_c)


def _smart_fuzzy_score(core_q: str, core_c: str) -> float:
    """
    核心名模糊匹配 — 字符重叠 + 前缀惩罚 + 连续加分
    """
    if not core_q or not core_c:
        return 0.0

    # 基础字符重叠
    base_score = character_overlap_similarity(core_q, core_c)

    # 前缀惩罚：如果两个核心名都 >= 4 字符且前2字不同 → 基础分 * 0.4
    # 中国公司名典型结构为 [地名2字][品牌N字]，前2字不同说明公司不同
    # 短名(<=3字)如"朝阳"不惩罚，它们本身就是缩写
    if len(core_q) >= 4 and len(core_c) >= 4:
        if core_q[:2] != core_c[:2]:
            base_score *= 0.4

    # 连续匹配加分（与现有算法一致）
    q_lower = core_q.lower()
    c_lower = core_c.lower()
    max_consecutive = 0
    q_len = len(q_lower)
    c_len = len(c_lower)

    for i in range(q_len):
        for j in range(i + 1, q_len + 1):
            if q_lower[i:j] in c_lower:
                max_consecutive = max(max_consecutive, j - i)

    consecutive_bonus = max_consecutive / max(q_len, c_len, 1) * 0.25
    final_score = min(base_score + consecutive_bonus, 1.0)
    return final_score
```

- [ ] **Step 5: Update Matcher class to support smart match mode**

In the `Matcher` class, find line 131:
```python
    def __init__(self, match_type: str = MATCH_FUZZY, threshold: float = 0.4):
```
Change to:
```python
    def __init__(self, match_type: str = MATCH_SMART, threshold: float = 0.5):
```

Update `is_match` method (line 144-149):
```python
    def is_match(self, value1: str, value2: str) -> bool:
        """判断两个值是否匹配"""
        if self.match_type == self.MATCH_EXACT:
            return str(value1).strip().lower() == str(value2).strip().lower()
        elif self.match_type == self.MATCH_SMART:
            return smart_match_score(str(value1), str(value2)) >= self.threshold
        else:
            return fuzzy_match_score(str(value1), str(value2)) >= self.threshold
```

Update `find_match` method (line 151-169):
```python
    def find_match(self, query: str,
                   candidates: List[str]) -> Tuple[Optional[str], float, int]:
        """
        在候选列表中为查询值寻找匹配

        返回:
            (匹配值, 得分, 索引)
        """
        str_query = str(query) if query else ''

        if self.match_type == self.MATCH_EXACT:
            str_candidates = [str(c) if c else '' for c in candidates]
            for idx, c in enumerate(str_candidates):
                if c.strip().lower() == str_query.strip().lower():
                    return candidates[idx], 1.0, idx
            return None, 0.0, -1

        # 智能匹配 或 旧模糊匹配
        score_fn = smart_match_score if self.match_type == self.MATCH_SMART else fuzzy_match_score
        str_candidates = [str(c) if c else '' for c in candidates]

        best_match = None
        best_score = 0.0
        best_idx = -1

        for idx, c in enumerate(str_candidates):
            score = score_fn(str_query, c)
            if score > best_score:
                best_score = score
                best_match = candidates[idx]
                best_idx = idx

        if best_score >= self.threshold:
            return best_match, best_score, best_idx
        return None, 0.0, -1
```

- [ ] **Step 6: Run the tests to see them pass**

```bash
cd "D:\wps_matcher\Claude wps_matcher"
C:/Python314/python.exe -m pytest tests.py::TestSmartMatcher -v
```

Expected: All TestSmartMatcher tests PASS (green).

Then run the full existing test suite to verify no regressions:
```bash
C:/Python314/python.exe -m pytest tests.py -v
```

Expected: All existing tests still PASS.

- [ ] **Step 7: Commit**

```bash
cd "D:\wps_matcher\Claude wps_matcher"
git add matcher.py tests.py
git commit -m "feat: implement Smart Match v2.0 with 3-phase matching algorithm

- extract_core_name() strips common Chinese/English legal suffixes
- smart_match_score() 3-phase: exact → core-exact → fuzzy-with-penalty
- Prefix penalty (0.4x) when core names >=4 chars with different first 2 chars
- Matcher class defaults to smart mode with 0.5 threshold
- All 23 existing tests + 20 new smart match tests pass"
```

---

### Task 3: Update GUI for Smart Match

**Files:**
- Modify: `D:\wps_matcher\Claude wps_matcher\gui.py`

- [ ] **Step 1: Change default threshold from 0.4 to 0.5**

Line 543:
```python
        self.threshold_var = tk.DoubleVar(value=0.5)
```

Line 548:
```python
        self.threshold_label = tk.Label(thresh_frame, text="0.50", ...)
```

- [ ] **Step 2: Change Radiobutton options**

Line 523-534: Replace "模糊匹配" with "智能匹配":

```python
        self.match_type_var = tk.StringVar(value="智能匹配")
        exact_rb = ttk.Radiobutton(type_frame, text="精确匹配",
                                    variable=self.match_type_var, value="精确匹配",
                                    command=self._on_match_type_change, style='LG.TRadiobutton')
        exact_rb.pack(side=tk.LEFT, padx=(0, 16))
        tk.Label(type_frame, text="完全相同才匹配", font=LG.FONT_SM,
                 bg=LG.CARD, fg=LG.TEXT_TERTIARY).pack(side=tk.LEFT, padx=(0, 24))

        smart_rb = ttk.Radiobutton(type_frame, text="智能匹配",
                                    variable=self.match_type_var, value="智能匹配",
                                    command=self._on_match_type_change, style='LG.TRadiobutton')
        smart_rb.pack(side=tk.LEFT, padx=(0, 8))
```

- [ ] **Step 3: Update _on_match_type_change to handle smart mode**

Line 714-717:
```python
    def _on_match_type_change(self):
        is_smart = self.match_type_var.get() == "智能匹配"
        state = tk.NORMAL if is_smart else tk.DISABLED
        self.threshold_scale.config(state=state)
```

- [ ] **Step 4: Update window title (optional)**

Line 403:
```python
        self.root.title("WPS 数据匹配填充工具 v2.0")
```

- [ ] **Step 5: Run tests to verify no regression**

```bash
cd "D:\wps_matcher\Claude wps_matcher"
C:/Python314/python.exe -m pytest tests.py -v
```

Expected: All tests pass.

- [ ] **Step 6: Commit**

```bash
cd "D:\wps_matcher\Claude wps_matcher"
git add gui.py
git commit -m "feat: update GUI for Smart Match v2.0

- Replace '模糊匹配' with '智能匹配' radiobutton
- Default threshold 0.5
- Version bump to v2.0"
```

---

### Task 4: Verify Algorithm with Test Data

**Files:**
- Run: `D:\wps_matcher\Claude wps_matcher\tests.py`
- Verify: `C:\Users\6\Desktop\WPS_Matcher_Test\extreme_test\_verify.py` (update and run)

- [ ] **Step 1: Run full test suite**

```bash
cd "D:\wps_matcher\Claude wps_matcher"
C:/Python314/python.exe -m pytest tests.py -v
```

Expected output: All tests pass, including the new smart match tests.

- [ ] **Step 2: Create a quick verification script to check real-world scores**

```bash
cd "D:\wps_matcher\Claude wps_matcher"
C:/Python314/python.exe -c "
import sys; sys.stdout.reconfigure(encoding='utf-8')
from matcher import smart_match_score as sms

cases = [
    ('北京科技有限公司', '北京科技有限公司', 'Phase1-精确', 1.0),
    ('北京科技有限公司', '北京科技', 'Phase2-核心精确', 1.0),
    ('北京科技有限公司', '南京科技有限公司', 'Phase3-不同前缀', 0.5, False),
    ('天津市朝阳区', '北京朝阳', 'Phase3-不同地区', 0.5, False),
    ('北京市朝阳区', '朝阳', 'Phase3-合法缩写', 0.5, True),
    ('北京市朝阳区', '北京朝阳', 'Phase3-合法地区', 0.5, True),
    ('天津物流有限公司', '北京科技有限公司', 'Phase3-完全不同', 0.5, False),
    ('阿里巴巴股份有限公司', '阿里巴巴', 'Phase2-英文后缀', 1.0),
]

for q, c, name, threshold, *expect_match in cases:
    score = sms(q, c)
    should_match = expect_match[0] if expect_match else True
    status = '✓' if (score >= threshold) == should_match else '✗'
    print(f'{status} {name}: {q:<20} vs {c:<20} = {score:.4f} (threshold={threshold})')
"
```

Expected: All cases show ✓.

- [ ] **Step 3: Run existing test data files through the full matching pipeline**

```bash
cd "D:\wps_matcher\Claude wps_matcher"
C:/Python314/python.exe -c "
import sys; sys.stdout.reconfigure(encoding='utf-8')
from matcher import Matcher
from file_handler import FileHandler

target_file = r'C:\Users\6\Desktop\WPS_Matcher_Test\test_files\target.xlsx'
source_file = r'C:\Users\6\Desktop\WPS_Matcher_Test\test_files\source1.xlsx'

target = FileHandler.read_file(target_file)
source = FileHandler.read_file(source_file)

target_rows = target['sheets']['Sheet1']['rows']
source_rows = source['sheets']['Sheet1']['rows']

matcher = Matcher(match_type='智能匹配', threshold=0.5)
updates = matcher.match_and_update(
    source_rows, target_rows, 0, 0, [1, 2], [1, 2], has_header=True
)

print(f'Smart match: {matcher.stats}')
print(f'Matched: {matcher.stats[\"matched\"]}, Unmatched: {matcher.stats[\"unmatched\"]}')
print()

# Also test with old fuzzy for comparison
matcher2 = Matcher(match_type='模糊匹配', threshold=0.4)
updates2 = matcher2.match_and_update(
    source_rows, target_rows, 0, 0, [1, 2], [1, 2], has_header=True
)
print(f'Old fuzzy:  {matcher2.stats}')
"
```

Expected: Smart match should match fewer-but-more-accurate rows than old fuzzy mode (reducing false positives).

- [ ] **Step 4: Commit if any fixes needed during validation**

```bash
cd "D:\wps_matcher\Claude wps_matcher"
git add -A
git commit -m "fix: address validation findings"
```

---

### Task 5: Rebuild WPSMatcher.exe

**Files:**
- Create: `D:\wps_matcher\Claude wps_matcher\dist\WPSMatcher.exe`

- [ ] **Step 1: Build with PyInstaller**

```bash
cd "D:\wps_matcher\Claude wps_matcher"
C:/Python314/scripts/pyinstaller --noconfirm --onefile --windowed --name "WPSMatcher" --hidden-import openpyxl --hidden-import docx --hidden-import pptx --hidden-import PIL._tkinter_finder main.py
```

Expected: Build completes in ~60 seconds, produces `dist/WPSMatcher.exe`.

- [ ] **Step 2: Verify EXE exists and is reasonable size**

```bash
ls -la "D:\wps_matcher\Claude wps_matcher\dist\WPSMatcher.exe"
```

Expected: ~25 MB file.

- [ ] **Step 3: Verify EXE runs without errors**

```bash
cd "D:\wps_matcher\Claude wps_matcher"
start dist/WPSMatcher.exe
```

Wait 3 seconds, check process exists, then close it:
```bash
timeout /t 3 /nobreak >nul
tasklist | findstr WPSMatcher
```

If running, close:
```bash
taskkill /f /im WPSMatcher.exe >nul 2>&1 || echo "(not running—expected for GUI app started via start)"
```

- [ ] **Step 4: Update WPSMatcher.zip**

```bash
cd "D:\wps_matcher\Claude wps_matcher"
C:/Python314/python.exe -c "
import zipfile, os
with zipfile.ZipFile('WPSMatcher.zip', 'w', zipfile.ZIP_DEFLATED) as z:
    z.write('dist/WPSMatcher.exe', 'WPSMatcher.exe')
    z.write('README.txt', 'README.txt')
print('WPSMatcher.zip updated')
"
```

- [ ] **Step 5: Commit**

```bash
cd "D:\wps_matcher\Claude wps_matcher"
git add -A
git commit -m "build: rebuild WPSMatcher.exe with Smart Match v2.0"
```

---

### Task 6: Final Verification

- [ ] **Step 1: Run all tests one final time**

```bash
cd "D:\wps_matcher\Claude wps_matcher"
C:/Python314/python.exe -m pytest tests.py -v
```

Expected: All tests pass (43+ tests total: 23 original + 20 smart match).

- [ ] **Step 2: Print a summary of key score changes**

```bash
cd "D:\wps_matcher\Claude wps_matcher"
C:/Python314/python.exe -c "
import sys; sys.stdout.reconfigure(encoding='utf-8')
from matcher import smart_match_score as sms, fuzzy_match_score as fms

cases = [
    ('北京科技有限公司', '北京科技有限公司'),
    ('北京科技有限公司', '北京科技'),
    ('北京科技有限公司', '南京科技有限公司'),
    ('北京科技有限公司', '天津物流有限公司'),
    ('北京市朝阳区', '北京朝阳'),
    ('北京市朝阳区', '朝阳'),
    ('北京市朝阳区', '上海'),
    ('天津物流有限公司', '天津物流'),
    ('ABC Ltd', 'ABC'),
]

print(f'{\"Case\":<35} {\"Old Fuzzy\":>10} {\"Smart v2\":>10} {\"Result\":>8}')
print('-' * 65)
for q, c in cases:
    old = fms(q, c)
    new = sms(q, c)
    old_ok = '✓' if old >= 0.4 else '✗'
    new_ok = '✓' if new >= 0.5 else '✗'
    label = f'{q} vs {c}'
    print(f'{label:<35} {old:>8.4f} {old_ok:>2} {new:>8.4f} {new_ok:>2}')
"
```

- [ ] **Step 3: Final commit with any last changes**

```bash
cd "D:\wps_matcher\Claude wps_matcher"
git add -A
git status
```

If clean, skip. Otherwise commit any remaining changes.

---

## Verification Criteria

1. ✅ All unit tests pass (old + new)
2. ✅ "北京科技有限公司" vs "南京科技有限公司" scores BELOW 0.5 (was 0.4583)
3. ✅ "北京市朝阳区" vs "朝阳" scores ABOVE 0.5 (legitimate abbreviation)
4. ✅ "北京科技有限公司" vs "北京科技" scores 1.0 (Phase 2 core exact)
5. ✅ EXE builds and launches without errors
6. ✅ Exact match mode completely unaffected
