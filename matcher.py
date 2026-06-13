"""
匹配引擎模块 - 提供精确匹配和模糊匹配功能
"""

import logging
from typing import List, Tuple, Optional, Callable
from collections import Counter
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


def character_overlap_similarity(str1: str, str2: str) -> float:
    """
    计算两个字符串的字符重叠相似度 (0.0 - 1.0)

    算法：
    1. 提取两个字符串中的所有字符
    2. 计算共享字符数（使用 Counter 计算交集）
    3. 相似度 = 共享字符数 / 总唯一字符数
    4. 如果两个字符串都为空，返回 1.0

    示例：
    "ABCDEFG" vs "ABC" -> 3/7 ≈ 0.429
    "ABCDEFG" vs "ABDG" -> 4/7 ≈ 0.571
    "北京市朝阳区" vs "朝阳" -> 2/7 ≈ 0.286
    """
    if not str1 and not str2:
        return 1.0
    if not str1 or not str2:
        return 0.0

    str1_lower = str1.lower()
    str2_lower = str2.lower()

    # 使用 Counter 计算字符频率
    counter1 = Counter(str1_lower)
    counter2 = Counter(str2_lower)

    # 计算共享字符数
    shared = sum(min(counter1[c], counter2[c]) for c in counter1 if c in counter2)

    # 总唯一字符数（并集）
    total = len(set(str1_lower) | set(str2_lower))

    if total == 0:
        return 1.0

    return shared / total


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


def fuzzy_match_score(query: str, candidate: str) -> float:
    """
    计算查询字符串与候选字符串的模糊匹配得分 (0.0 - 1.0)

    综合使用字符重叠和位置信息:
    1. 字符重叠相似度
    2. 如果匹配字符在查询中连续出现，额外加分
    """
    if not query or not candidate:
        return 0.0

    # 基础字符重叠相似度
    base_score = character_overlap_similarity(query, candidate)

    # 计算连续匹配加分
    query_lower = query.lower()
    candidate_lower = candidate.lower()

    # 检查 query 中的连续子串是否出现在 candidate 中
    max_consecutive = 0
    q_len = len(query_lower)
    c_len = len(candidate_lower)

    # 最长公共子串长度
    for i in range(q_len):
        for j in range(i + 1, q_len + 1):
            if query_lower[i:j] in candidate_lower:
                max_consecutive = max(max_consecutive, j - i)

    # 连续匹配加分：用两字符串中较长者归一化，避免长公共后缀过度影响
    # 例如 "北京科技有限公司" vs "南京科技有限公司" 共享"科技有限公司"后缀
    # 此时 bonus 应受 max(q_len, c_len) 限制而非仅 q_len
    consecutive_bonus = max_consecutive / max(q_len, c_len, 1) * 0.25

    # 最终得分 = 基础分 + 连续匹配加分，上限 1.0
    final_score = min(base_score + consecutive_bonus, 1.0)
    return final_score


def find_best_match(query: str, candidates: List[str],
                    threshold: float = 0.4) -> Tuple[Optional[str], float, int]:
    """
    在候选列表中寻找最佳匹配

    参数:
        query: 要匹配的字符串
        candidates: 候选字符串列表
        threshold: 相似度阈值 (0.0-1.0)，低于此值视为无匹配

    返回:
        (最佳匹配字符串, 相似度得分, 匹配索引)
        如果无匹配，返回 (None, 0.0, -1)
    """
    if not query or not candidates:
        return None, 0.0, -1

    best_match = None
    best_score = 0.0
    best_idx = -1

    for idx, candidate in enumerate(candidates):
        score = fuzzy_match_score(str(query), str(candidate) if candidate else '')
        if score > best_score:
            best_score = score
            best_match = candidate
            best_idx = idx

    if best_score >= threshold:
        return best_match, best_score, best_idx
    return None, 0.0, -1


class Matcher:
    """
    匹配器类 - 管理匹配规则和执行
    """

    MATCH_EXACT = "精确匹配"
    MATCH_FUZZY = "模糊匹配"
    MATCH_SMART = "智能匹配"

    def __init__(self, match_type: str = MATCH_SMART, threshold: float = 0.5):
        self.match_type = match_type
        self.threshold = threshold
        self.stats = {'matched': 0, 'unmatched': 0, 'total': 0}

    def set_match_type(self, match_type: str):
        """设置匹配类型"""
        self.match_type = match_type

    def set_threshold(self, threshold: float):
        """设置模糊匹配阈值"""
        self.threshold = threshold

    def is_match(self, value1: str, value2: str) -> bool:
        """判断两个值是否匹配"""
        if self.match_type == self.MATCH_EXACT:
            return str(value1).strip().lower() == str(value2).strip().lower()
        elif self.match_type == self.MATCH_SMART:
            return smart_match_score(str(value1), str(value2)) >= self.threshold
        else:
            return fuzzy_match_score(str(value1), str(value2)) >= self.threshold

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

    def match_and_update(self, source_data: List[List],
                         target_data: List[List],
                         source_match_col: int,
                         target_match_col: int,
                         source_data_cols: List[int],
                         target_data_cols: List[int],
                         has_header: bool = True) -> List[Tuple[int, int, Any]]:
        """
        执行匹配并生成更新列表

        参数:
            source_data: 源数据行列表
            target_data: 目标数据行列表
            source_match_col: 源匹配列索引 (0-based)
            target_match_col: 目标匹配列索引
            source_data_cols: 源数据列索引列表
            target_data_cols: 目标数据列索引列表
            has_header: 是否包含标题行

        返回:
            [(目标行号, 目标列号, 值), ...]
        """
        from openpyxl.utils import get_column_letter

        self.stats = {'matched': 0, 'unmatched': 0, 'total': 0}

        # 提取源数据的匹配列
        start_row = 1 if has_header else 0
        source_match_values = []
        for row in source_data:
            if row and len(row) > source_match_col:
                source_match_values.append(str(row[source_match_col]) if row[source_match_col] is not None else '')
            else:
                source_match_values.append('')

        # 提取目标数据的匹配列
        target_match_values = []
        for row in target_data:
            if row and len(row) > target_match_col:
                target_match_values.append(str(row[target_match_col]) if row[target_match_col] is not None else '')
            else:
                target_match_values.append('')

        # 为每个源值在目标中寻找匹配
        # 记录已匹配的目标行索引，防止后匹配的源行覆盖已填充数据
        matched_target_rows = set()
        update_cells = []
        for src_idx, src_val in enumerate(source_match_values):
            if not src_val.strip():
                self.stats['unmatched'] += 1
                continue

            match_val, score, tgt_idx = self.find_match(src_val, target_match_values)

            if match_val is not None and tgt_idx >= 0:
                # 跳过已被其他源行匹配的目标行（防止覆盖）
                if tgt_idx in matched_target_rows:
                    self.stats['unmatched'] += 1
                    continue
                matched_target_rows.add(tgt_idx)
                self.stats['matched'] += 1
                # 复制源数据列到目标数据列（一一对应映射）
                for src_col, tgt_col in zip(source_data_cols, target_data_cols):
                    if src_col < len(source_data[src_idx]):
                        val = source_data[src_idx][src_col]
                        update_cells.append((tgt_idx + 1 + start_row, tgt_col + 1, val))
            else:
                self.stats['unmatched'] += 1

        self.stats['total'] = len(source_match_values)
        return update_cells


class BatchMatcher:
    """
    批量匹配器 - 处理多个源文件匹配到一个目标文件
    """

    def __init__(self, threshold: float = 0.4):
        self.threshold = threshold
        self.results = []

    def add_match_job(self, source_path: str, target_path: str,
                      source_sheet: str, target_sheet: str,
                      source_match_col: int, target_match_col: int,
                      source_data_cols: List[int], target_data_cols: List[int],
                      match_type: str = Matcher.MATCH_FUZZY):
        """添加匹配任务"""
        self.results.append({
            'source_path': source_path,
            'target_path': target_path,
            'source_sheet': source_sheet,
            'target_sheet': target_sheet,
            'source_match_col': source_match_col,
            'target_match_col': target_match_col,
            'source_data_cols': source_data_cols,
            'target_data_cols': target_data_cols,
            'match_type': match_type,
        })

    def run_all(self, progress_callback: Optional[Callable] = None) -> List[dict]:
        """
        执行所有匹配任务
        返回每个任务的统计结果
        """
        from file_handler import FileHandler

        summary = []
        total_jobs = len(self.results)

        for job_idx, job in enumerate(self.results):
            try:
                # 读取源文件和目标文件
                source_data = FileHandler.read_file(job['source_path'])
                target_data = FileHandler.read_file(job['target_path'])

                source_rows = source_data['sheets'][job['source_sheet']]['rows']
                target_rows = target_data['sheets'][job['target_sheet']]['rows']

                matcher = Matcher(match_type=job['match_type'], threshold=self.threshold)
                updates = matcher.match_and_update(
                    source_rows, target_rows,
                    job['source_match_col'], job['target_match_col'],
                    job['source_data_cols'], job['target_data_cols'],
                    has_header=True
                )

                # 执行更新
                if updates:
                    FileHandler.update_xlsx_cells(
                        job['target_path'],
                        job['target_sheet'],
                        updates
                    )

                summary.append({
                    'source': job['source_path'],
                    'matched': matcher.stats['matched'],
                    'unmatched': matcher.stats['unmatched'],
                    'total': matcher.stats['total'],
                    'success': True,
                })

            except Exception as e:
                logger.error(f"匹配任务失败: {e}")
                summary.append({
                    'source': job['source_path'],
                    'matched': 0,
                    'unmatched': 0,
                    'total': 0,
                    'success': False,
                    'error': str(e),
                })

            if progress_callback:
                progress_callback((job_idx + 1) / total_jobs)

        return summary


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

    # 子串包含加分：如果短的核心名(<=3字)被长名完全包含，说明是合法缩写
    # 例如 "朝阳" → "北京市朝阳区"，"北京" → "北京科技有限公司"
    # 但不影响两个长核心名(>=4字)的匹配（防止假匹配）
    short_core = core_q if len(core_q) <= len(core_c) else core_c
    long_core = core_c if len(core_q) <= len(core_c) else core_q
    if len(short_core) <= 3 and short_core.lower() in long_core.lower():
        base_score += 0.2  # 缩写加分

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
