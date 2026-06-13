"""
WPS 数据匹配填充工具 - 主入口
支持在 WPS Office 文件（xlsx, docx, pptx）之间进行数据匹配和填充
"""

import sys
import os
import logging


def setup_logging():
    """配置日志系统"""
    log_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'logs')
    os.makedirs(log_dir, exist_ok=True)

    log_file = os.path.join(log_dir, 'wps_matcher.log')

    logging.basicConfig(
        level=logging.DEBUG,
        format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler(sys.stderr) if __debug__ else logging.NullHandler(),
        ]
    )


def main():
    """主函数"""
    setup_logging()
    logger = logging.getLogger(__name__)
    logger.info("WPS 数据匹配填充工具启动")

    try:
        from gui import launch_gui
        launch_gui()
    except Exception as e:
        logger.exception("程序启动失败")
        try:
            import tkinter as tk
            from tkinter import messagebox
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror(
                "启动错误",
                f"程序启动失败:\n{e}\n\n"
                f"请确保已安装所有依赖:\n"
                f"pip install openpyxl python-docx python-pptx rapidfuzz"
            )
        except Exception:
            print(f"程序启动失败: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
