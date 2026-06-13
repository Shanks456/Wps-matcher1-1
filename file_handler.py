"""
文件处理模块 - 支持 xlsx/docx/pptx 文件的读写操作
"""

import os
import logging
from typing import List, Tuple, Optional, Dict, Any
from openpyxl import load_workbook, Workbook
from openpyxl.utils import get_column_letter

logger = logging.getLogger(__name__)


class FileHandlerError(Exception):
    """文件处理相关异常的基类"""
    pass


class FileHandler:
    """统一的文件处理接口"""

    SUPPORTED_EXTENSIONS = {'.xlsx', '.docx', '.pptx'}

    @staticmethod
    def get_file_type(file_path: str) -> str:
        """根据扩展名判断文件类型"""
        ext = os.path.splitext(file_path)[1].lower()
        if ext not in FileHandler.SUPPORTED_EXTENSIONS:
            raise FileHandlerError(f"不支持的文件格式: {ext}")
        return ext

    @staticmethod
    def is_file_locked(file_path: str) -> bool:
        """检查文件是否被其他程序锁定"""
        try:
            with open(file_path, 'a'):
                pass
            return False
        except (IOError, PermissionError):
            return True

    @classmethod
    def read_file(cls, file_path: str) -> Dict[str, Any]:
        """统一读取接口，返回标准化数据结构"""
        ext = cls.get_file_type(file_path)
        if ext == '.xlsx':
            return cls._read_xlsx(file_path)
        elif ext == '.docx':
            return cls._read_docx(file_path)
        elif ext == '.pptx':
            return cls._read_pptx(file_path)
        return {}

    @classmethod
    def write_file(cls, file_path: str, data: Dict[str, Any]) -> None:
        """统一写入接口"""
        ext = cls.get_file_type(file_path)
        if ext == '.xlsx':
            cls._write_xlsx(file_path, data)
        elif ext == '.docx':
            cls._write_docx(file_path, data)
        elif ext == '.pptx':
            cls._write_pptx(file_path, data)

    # ---- XLSX 处理 ----

    @staticmethod
    def _read_xlsx(file_path: str) -> Dict[str, Any]:
        """读取 xlsx 文件，返回 {sheet_name: {headers: [], rows: [[], ...]}}"""
        try:
            wb = load_workbook(file_path, data_only=True, read_only=False)
            result = {'sheets': {}, 'type': 'xlsx', 'path': file_path}
            for sheet_name in wb.sheetnames:
                ws = wb[sheet_name]
                rows = []
                for row in ws.iter_rows(values_only=True):
                    rows.append(list(row))
                if rows:
                    result['sheets'][sheet_name] = {
                        'headers': rows[0] if rows else [],
                        'rows': rows[1:] if len(rows) > 1 else [],
                        'total_rows': len(rows),
                    }
                else:
                    result['sheets'][sheet_name] = {
                        'headers': [],
                        'rows': [],
                        'total_rows': 0,
                    }
            wb.close()
            return result
        except Exception as e:
            raise FileHandlerError(f"读取 xlsx 文件失败: {e}")

    @staticmethod
    def _write_xlsx(file_path: str, data: Dict[str, Any]) -> None:
        """写入 xlsx 文件"""
        try:
            wb = load_workbook(file_path) if os.path.exists(file_path) else Workbook()
            # 移除默认 sheet
            if 'Sheet' in wb.sheetnames:
                del wb['Sheet']

            for sheet_name, sheet_data in data.get('sheets', {}).items():
                if sheet_name in wb.sheetnames:
                    ws = wb[sheet_name]
                else:
                    ws = wb.create_sheet(title=sheet_name)

                # 清空原有内容
                for row in ws.iter_rows(min_row=1, max_row=ws.max_row or 1):
                    for cell in row:
                        cell.value = None

                # 写入数据
                headers = sheet_data.get('headers', [])
                rows = sheet_data.get('rows', [])
                all_rows = [headers] + rows if headers else rows
                for row_idx, row_data in enumerate(all_rows, 1):
                    for col_idx, value in enumerate(row_data, 1):
                        ws.cell(row=row_idx, column=col_idx, value=value)

            wb.save(file_path)
            wb.close()
        except Exception as e:
            raise FileHandlerError(f"写入 xlsx 文件失败: {e}")

    @staticmethod
    def get_xlsx_sheets(file_path: str) -> List[str]:
        """获取 xlsx 文件的所有 sheet 名称"""
        try:
            wb = load_workbook(file_path, read_only=True)
            sheets = wb.sheetnames
            wb.close()
            return sheets
        except Exception as e:
            raise FileHandlerError(f"读取 sheet 列表失败: {e}")

    @staticmethod
    def get_xlsx_headers(file_path: str, sheet_name: str) -> List[str]:
        """获取指定 sheet 的列头"""
        try:
            wb = load_workbook(file_path, read_only=True)
            ws = wb[sheet_name]
            headers = []
            for cell in next(ws.iter_rows(max_row=1), []):
                headers.append(str(cell.value) if cell.value is not None else '')
            wb.close()
            return headers
        except Exception as e:
            raise FileHandlerError(f"读取列头失败: {e}")

    @staticmethod
    def update_xlsx_cells(file_path: str, sheet_name: str,
                          updates: List[Tuple[int, int, Any]]) -> int:
        """
        批量更新 xlsx 单元格
        updates: [(row, col, value), ...]
        返回更新的行数
        """
        try:
            wb = load_workbook(file_path)
            ws = wb[sheet_name]
            updated_rows = set()
            for row, col, value in updates:
                ws.cell(row=row, column=col, value=value)
                updated_rows.add(row)
            wb.save(file_path)
            wb.close()
            return len(updated_rows)
        except Exception as e:
            raise FileHandlerError(f"更新单元格失败: {e}")

    # ---- DOCX 处理 ----

    @staticmethod
    def _read_docx(file_path: str) -> Dict[str, Any]:
        """读取 docx 文件中的表格"""
        try:
            from docx import Document
            doc = Document(file_path)
            result = {'tables': [], 'type': 'docx', 'path': file_path}
            for table in doc.tables:
                table_data = {'headers': [], 'rows': []}
                for row_idx, row in enumerate(table.rows):
                    row_values = [cell.text for cell in row.cells]
                    if row_idx == 0:
                        table_data['headers'] = row_values
                    else:
                        table_data['rows'].append(row_values)
                table_data['total_rows'] = len(table.rows)
                result['tables'].append(table_data)
            return result
        except Exception as e:
            raise FileHandlerError(f"读取 docx 文件失败: {e}")

    @staticmethod
    def _write_docx(file_path: str, data: Dict[str, Any]) -> None:
        """写入 docx 文件（更新表格）"""
        try:
            from docx import Document
            doc = Document(file_path)
            for table_idx, table_data in enumerate(data.get('tables', [])):
                if table_idx < len(doc.tables):
                    table = doc.tables[table_idx]
                    headers = table_data.get('headers', [])
                    rows = table_data.get('rows', [])
                    all_rows = [headers] + rows if headers else rows
                    for row_idx, row_data in enumerate(all_rows):
                        if row_idx < len(table.rows):
                            for col_idx, value in enumerate(row_data):
                                if col_idx < len(table.rows[row_idx].cells):
                                    table.rows[row_idx].cells[col_idx].text = str(value)
            doc.save(file_path)
        except Exception as e:
            raise FileHandlerError(f"写入 docx 文件失败: {e}")

    # ---- PPTX 处理 ----

    @staticmethod
    def _read_pptx(file_path: str) -> Dict[str, Any]:
        """读取 pptx 文件中的表格"""
        try:
            from pptx import Presentation
            prs = Presentation(file_path)
            result = {'slides': [], 'type': 'pptx', 'path': file_path}
            for slide in prs.slides:
                slide_tables = []
                for shape in slide.shapes:
                    if shape.has_table:
                        table = shape.table
                        table_data = {'headers': [], 'rows': []}
                        for row_idx, row in enumerate(table.rows):
                            row_values = [cell.text for cell in row.cells]
                            if row_idx == 0:
                                table_data['headers'] = row_values
                            else:
                                table_data['rows'].append(row_values)
                        table_data['total_rows'] = len(table.rows)
                        slide_tables.append(table_data)
                result['slides'].append({'tables': slide_tables})
            return result
        except Exception as e:
            raise FileHandlerError(f"读取 pptx 文件失败: {e}")

    @staticmethod
    def _write_pptx(file_path: str, data: Dict[str, Any]) -> None:
        """写入 pptx 文件（更新表格）"""
        try:
            from pptx import Presentation
            prs = Presentation(file_path)
            slide_idx = 0
            for slide_data in data.get('slides', []):
                if slide_idx < len(prs.slides):
                    slide = prs.slides[slide_idx]
                    table_idx = 0
                    for shape in slide.shapes:
                        if shape.has_table and table_idx < len(slide_data.get('tables', [])):
                            table = shape.table
                            tbl_data = slide_data['tables'][table_idx]
                            headers = tbl_data.get('headers', [])
                            rows = tbl_data.get('rows', [])
                            all_rows = [headers] + rows if headers else rows
                            for row_idx, row_data in enumerate(all_rows):
                                if row_idx < len(table.rows):
                                    for col_idx, value in enumerate(row_data):
                                        if col_idx < len(table.rows[row_idx].cells):
                                            table.rows[row_idx].cells[col_idx].text = str(value)
                            table_idx += 1
                    slide_idx += 1
            prs.save(file_path)
        except Exception as e:
            raise FileHandlerError(f"写入 pptx 文件失败: {e}")
