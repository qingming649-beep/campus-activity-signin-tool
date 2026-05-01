import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional
from datetime import datetime
import os


class ReportExporter:
    def __init__(self):
        pass

    def _get_col_letter(self, col_idx: int) -> str:
        letters = []
        while col_idx >= 0:
            letters.append(chr(ord('A') + (col_idx % 26)))
            col_idx = col_idx // 26 - 1
        return ''.join(reversed(letters))

    def _auto_column_width_xlsxwriter(
        self,
        worksheet,
        df: pd.DataFrame,
        start_col: int = 0
    ):
        if df.empty:
            return

        for col_idx, col_name in enumerate(df.columns):
            col_letter = self._get_col_letter(start_col + col_idx)
            
            col_name_str = str(col_name)
            max_width = len(col_name_str) + 2
            
            for val in df[col_name].astype(str):
                val_len = len(val) + 2
                if val_len > max_width:
                    max_width = val_len
            
            if max_width > 50:
                max_width = 50
            
            worksheet.set_column(f'{col_letter}:{col_letter}', max_width)

    def _apply_header_style(
        self,
        worksheet,
        workbook,
        num_cols: int,
        num_rows: int = 1,
        start_row: int = 0
    ):
        header_format = workbook.add_format({
            'bold': True,
            'bg_color': '#4472C4',
            'font_color': 'white',
            'border': 1,
            'align': 'center',
            'valign': 'vcenter',
            'font_size': 11
        })
        
        for row in range(start_row, start_row + num_rows):
            for col in range(num_cols):
                worksheet.write(row, col, worksheet.get_value(row, col) if hasattr(worksheet, 'get_value') else '', header_format)

    def _style_df_header(
        self,
        worksheet,
        workbook,
        df: pd.DataFrame,
        start_row: int = 0
    ):
        if df.empty:
            return

        header_format = workbook.add_format({
            'bold': True,
            'bg_color': '#4472C4',
            'font_color': 'white',
            'border': 1,
            'align': 'center',
            'valign': 'vcenter',
            'font_size': 11
        })

        for col_idx, col_name in enumerate(df.columns):
            worksheet.write(start_row, col_idx, col_name, header_format)

    def export_summary_sheet(
        self,
        writer,
        overall_summary: Dict[str, Any],
        sheet_name: str = '汇总概览'
    ):
        workbook = writer.book

        title_format = workbook.add_format({
            'bold': True,
            'font_size': 14,
            'align': 'center',
            'valign': 'vcenter'
        })

        date_format = workbook.add_format({
            'italic': True,
            'font_color': '#666666',
            'align': 'right'
        })

        header_format = workbook.add_format({
            'bold': True,
            'bg_color': '#4472C4',
            'font_color': 'white',
            'border': 1,
            'align': 'center',
            'valign': 'vcenter',
            'font_size': 11
        })

        key_format = workbook.add_format({
            'border': 1,
            'align': 'left',
            'valign': 'vcenter'
        })

        value_format = workbook.add_format({
            'border': 1,
            'align': 'left',
            'valign': 'vcenter'
        })

        worksheet = workbook.add_worksheet(sheet_name)
        writer.sheets[sheet_name] = worksheet

        worksheet.merge_range('A1:B1', '活动参与情况统计报告', title_format)
        worksheet.set_row(0, 30)

        generate_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        worksheet.write(1, 1, f'生成时间: {generate_time}', date_format)

        worksheet.write(3, 0, '指标', header_format)
        worksheet.write(3, 1, '数值', header_format)

        row_idx = 4
        for key, value in overall_summary.items():
            worksheet.write(row_idx, 0, key, key_format)
            worksheet.write(row_idx, 1, str(value), value_format)
            row_idx += 1

        worksheet.set_column('A:A', 25)
        worksheet.set_column('B:B', 40)

    def _write_df_with_style(
        self,
        worksheet,
        workbook,
        df: pd.DataFrame,
        add_index: bool = False
    ):
        if df.empty:
            header_format = workbook.add_format({
                'bold': True,
                'bg_color': '#4472C4',
                'font_color': 'white',
                'border': 1,
                'align': 'center',
                'valign': 'vcenter',
                'font_size': 11
            })
            cell_format = workbook.add_format({
                'border': 1,
                'align': 'center',
                'valign': 'vcenter'
            })
            worksheet.write(0, 0, '提示', header_format)
            worksheet.write(1, 0, '该Sheet暂无数据', cell_format)
            worksheet.set_column('A:A', 20)
            return

        header_format = workbook.add_format({
            'bold': True,
            'bg_color': '#4472C4',
            'font_color': 'white',
            'border': 1,
            'align': 'center',
            'valign': 'vcenter',
            'font_size': 11
        })

        cell_format = workbook.add_format({
            'border': 1,
            'align': 'left',
            'valign': 'vcenter'
        })

        start_col = 0
        if add_index:
            worksheet.write(0, 0, '序号', header_format)
            start_col = 1

        for col_idx, col_name in enumerate(df.columns):
            worksheet.write(0, start_col + col_idx, col_name, header_format)

        for row_idx, (_, row) in enumerate(df.iterrows()):
            if add_index:
                worksheet.write(row_idx + 1, 0, row_idx + 1, cell_format)
            for col_idx, value in enumerate(row):
                if pd.isna(value):
                    worksheet.write(row_idx + 1, start_col + col_idx, '', cell_format)
                else:
                    worksheet.write(row_idx + 1, start_col + col_idx, value, cell_format)

        for col_idx, col_name in enumerate(df.columns):
            col_letter = self._get_col_letter(start_col + col_idx)
            col_name_str = str(col_name)
            max_width = len(col_name_str) + 2
            
            for val in df[col_name].astype(str):
                val_len = len(val) + 2
                if val_len > max_width:
                    max_width = val_len
            
            if max_width > 50:
                max_width = 50
            
            worksheet.set_column(f'{col_letter}:{col_letter}', max_width)

        if add_index:
            worksheet.set_column('A:A', 8)

    def export_dataframe_sheet(
        self,
        writer,
        df: pd.DataFrame,
        sheet_name: str,
        add_index: bool = False
    ):
        workbook = writer.book
        worksheet = workbook.add_worksheet(sheet_name)
        writer.sheets[sheet_name] = worksheet
        
        self._write_df_with_style(worksheet, workbook, df, add_index)

    def export_full_report(
        self,
        output_path: str,
        cleaned_signup_df: pd.DataFrame,
        signed_in_df: pd.DataFrame,
        not_signed_in_df: pd.DataFrame,
        duplicates_df: pd.DataFrame,
        incomplete_df: pd.DataFrame,
        college_stats_df: pd.DataFrame,
        class_stats_df: pd.DataFrame,
        overall_summary: Dict[str, Any],
        activity_name: str = ''
    ) -> bool:
        try:
            output_dir = os.path.dirname(output_path)
            if output_dir and not os.path.exists(output_dir):
                os.makedirs(output_dir)

            with pd.ExcelWriter(output_path, engine='xlsxwriter') as writer:
                self.export_summary_sheet(writer, overall_summary, '汇总概览')

                if activity_name:
                    if '活动名称' not in cleaned_signup_df.columns:
                        cleaned_signup_df = cleaned_signup_df.copy()
                        cleaned_signup_df['活动名称'] = activity_name

                self.export_dataframe_sheet(
                    writer, cleaned_signup_df, '清洗后报名名单'
                )

                self.export_dataframe_sheet(
                    writer, signed_in_df, '已签到名单'
                )

                self.export_dataframe_sheet(
                    writer, not_signed_in_df, '未签到名单'
                )

                self.export_dataframe_sheet(
                    writer, duplicates_df, '重复报名'
                )

                self.export_dataframe_sheet(
                    writer, incomplete_df, '信息异常'
                )

                self.export_dataframe_sheet(
                    writer, college_stats_df, '学院统计'
                )

                self.export_dataframe_sheet(
                    writer, class_stats_df, '班级统计'
                )

            return True
        except Exception as e:
            print(f"导出报告时出错: {e}")
            import traceback
            traceback.print_exc()
            return False

    def generate_report_name(
        self,
        activity_name: str = '',
        prefix: str = '活动签到统计报告',
        extension: str = '.xlsx'
    ) -> str:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        if activity_name:
            safe_activity_name = ''.join(
                c for c in activity_name if c.isalnum() or c in ('-', '_', ' ', '（', '）', '(', ')')
            ).strip()
            if safe_activity_name:
                return f'{prefix}_{safe_activity_name}_{timestamp}{extension}'
        
        return f'{prefix}_{timestamp}{extension}'

    def export_match_details(
        self,
        output_path: str,
        match_details: List[Dict[str, Any]]
    ) -> bool:
        if not match_details:
            return False

        try:
            df = pd.DataFrame(match_details)
            output_dir = os.path.dirname(output_path)
            if output_dir and not os.path.exists(output_dir):
                os.makedirs(output_dir)

            with pd.ExcelWriter(output_path, engine='xlsxwriter') as writer:
                self.export_dataframe_sheet(writer, df, '匹配明细')

            return True
        except Exception as e:
            print(f"导出匹配明细时出错: {e}")
            return False
