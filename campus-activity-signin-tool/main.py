import argparse
import os
import sys
from datetime import datetime
from typing import Dict, Any, Optional

if __name__ == '__main__' and __package__ is None:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from excel_reader import ExcelReader
    from data_cleaner import DataCleaner
    from matcher import Matcher
    from analyzer import Analyzer
    from chart_generator import ChartGenerator
    from report_exporter import ReportExporter
else:
    from .excel_reader import ExcelReader
    from .data_cleaner import DataCleaner
    from .matcher import Matcher
    from .analyzer import Analyzer
    from .chart_generator import ChartGenerator
    from .report_exporter import ReportExporter


def print_header():
    print("=" * 60)
    print("        校园活动报名名单整理与签到统计工具")
    print("=" * 60)
    print()


def print_step(step: str, description: str):
    print(f"[{step}] {description}")


def print_success(message: str):
    print(f"  [OK] {message}")


def print_error(message: str):
    print(f"  [错误] {message}")


def print_warning(message: str):
    print(f"  [警告] {message}")


def print_info(message: str):
    print(f"  {message}")


class ActivitySigninTool:
    def __init__(self):
        self.excel_reader = ExcelReader()
        self.data_cleaner = DataCleaner()
        self.matcher = Matcher()
        self.analyzer = Analyzer()
        self.chart_generator = ChartGenerator()
        self.report_exporter = ReportExporter()

    def process(
        self,
        signup_folder: Optional[str] = None,
        signup_file: Optional[str] = None,
        signin_file: str = None,
        output_dir: str = None,
        activity_name: str = None,
        no_charts: bool = False
    ) -> Dict[str, Any]:
        results = {
            'success': False,
            'report_path': None,
            'chart_paths': {},
            'statistics': {},
            'errors': []
        }

        try:
            print_step("1", "读取报名数据...")
            
            signup_df = None
            file_errors = {}
            file_validity = {}

            if signup_folder:
                signup_df, file_errors, file_validity = self.excel_reader.read_signup_folder(signup_folder)
                print_info(f"读取文件夹: {signup_folder}")
            elif signup_file:
                signup_df, missing_fields, is_valid = self.excel_reader.read_signup_file(signup_file)
                file_name = os.path.basename(signup_file)
                file_errors[file_name] = missing_fields
                file_validity[file_name] = is_valid
                print_info(f"读取文件: {signup_file}")

            if signup_df is None or signup_df.empty:
                print_error("没有读取到有效的报名数据")
                if file_errors:
                    for fname, errs in file_errors.items():
                        if errs:
                            print_error(f"文件 {fname} 缺少字段: {', '.join(errs)}")
                results['errors'].append("没有有效报名数据")
                return results

            print_success(f"共读取 {len(signup_df)} 条报名记录")

            for fname, errs in file_errors.items():
                if errs:
                    print_warning(f"文件 {fname} 存在问题: {', '.join(errs)}")

            print_step("2", "读取签到数据...")
            
            if signin_file:
                signin_df, signin_missing, signin_valid = self.excel_reader.read_signin_file(signin_file)
                print_info(f"读取签到表: {signin_file}")
                
                if not signin_valid:
                    print_warning(f"签到表缺少字段: {', '.join(signin_missing)}")
                
                if signin_df.empty:
                    print_warning("签到表为空或无法读取")
            else:
                signin_df = None
                print_warning("未提供签到表，将跳过签到匹配")

            print_step("3", "清洗报名数据...")
            
            cleaned_df, duplicates_df, incomplete_df = self.data_cleaner.clean_signup_data(signup_df)

            print_success(f"清洗后有效报名: {len(cleaned_df)} 条")
            if len(duplicates_df) > 0:
                print_warning(f"发现重复报名: {len(duplicates_df)} 条")
            if len(incomplete_df) > 0:
                print_warning(f"发现信息不完整: {len(incomplete_df)} 条")

            if cleaned_df.empty:
                print_error("清洗后没有有效数据")
                results['errors'].append("没有有效数据")
                return results

            print_step("4", "确定活动名称...")
            
            if not activity_name:
                activities = self.data_cleaner.get_activity_list(cleaned_df)
                if activities:
                    if len(activities) == 1:
                        activity_name = activities[0]
                        print_info(f"检测到活动: {activity_name}")
                    else:
                        activity_name = activities[0]
                        print_warning(f"检测到多个活动，使用第一个: {activity_name}")
                        print_info(f"所有活动: {', '.join(activities)}")

            print_step("5", "匹配报名与签到...")
            
            signed_in_df = None
            not_signed_in_df = None
            match_result = None

            if signin_df is not None and not signin_df.empty:
                cleaned_signin = self.data_cleaner.clean_signin_data(signin_df)
                
                match_result = self.matcher.match_signup_and_signin(
                    cleaned_df, cleaned_signin
                )
                
                signed_in_df = match_result.signed_in_df
                not_signed_in_df = match_result.not_signed_in_df

                match_stats = self.matcher.get_match_statistics(match_result)
                print_success(f"匹配完成: {match_stats['总报名人数']} 人报名，{match_stats['已签到人数']} 人已签到")
                print_info(f"  学号匹配: {match_stats['学号匹配签到人数']} 人")
                print_info(f"  姓名匹配: {match_stats['姓名匹配签到人数']} 人")
                print_info(f"  签到率: {match_stats['签到率']}")
            else:
                signed_in_df = cleaned_df.copy()
                not_signed_in_df = cleaned_df.head(0).copy()
                print_warning("跳过签到匹配，所有报名者标记为已签到")

            print_step("6", "统计分析...")
            
            stats_result = self.analyzer.analyze(
                cleaned_df, signed_in_df, not_signed_in_df,
                duplicates_df, incomplete_df
            )

            results['statistics'] = stats_result.overall_summary

            print_success("统计完成:")
            for key, value in stats_result.overall_summary.items():
                print_info(f"  {key}: {value}")

            print_step("7", "准备输出目录...")
            
            if not output_dir:
                output_dir = os.path.join(os.getcwd(), 'output')
            
            if not os.path.exists(output_dir):
                os.makedirs(output_dir)
            
            print_info(f"输出目录: {output_dir}")

            report_name = self.report_exporter.generate_report_name(
                activity_name=activity_name
            )
            report_path = os.path.join(output_dir, report_name)

            print_step("8", "导出报告...")
            
            export_success = self.report_exporter.export_full_report(
                output_path=report_path,
                cleaned_signup_df=cleaned_df,
                signed_in_df=signed_in_df,
                not_signed_in_df=not_signed_in_df,
                duplicates_df=duplicates_df,
                incomplete_df=incomplete_df,
                college_stats_df=stats_result.college_stats_df,
                class_stats_df=stats_result.class_stats_df,
                overall_summary=stats_result.overall_summary,
                activity_name=activity_name
            )

            if export_success:
                print_success(f"报告已导出: {report_path}")
                results['report_path'] = report_path
            else:
                print_error("报告导出失败")
                results['errors'].append("报告导出失败")

            print_step("9", "生成图表...")
            
            if not no_charts and self.chart_generator.is_matplotlib_available():
                chart_paths = self.chart_generator.create_all_charts(
                    stats_result.college_stats_df,
                    stats_result.class_stats_df,
                    output_dir,
                    activity_name
                )
                
                if chart_paths:
                    print_success("图表已生成:")
                    for chart_name, chart_path in chart_paths.items():
                        print_info(f"  {chart_name}: {chart_path}")
                    results['chart_paths'] = chart_paths
                else:
                    print_warning("未生成图表（可能缺少数据）")
            elif not self.chart_generator.is_matplotlib_available():
                print_warning("未安装 matplotlib，跳过图表生成")
            else:
                print_info("已跳过图表生成")

            results['success'] = True

            print()
            print("=" * 60)
            print("处理完成！")
            if results['report_path']:
                print(f"报告位置: {results['report_path']}")
            print("=" * 60)

        except Exception as e:
            print_error(f"处理过程中发生错误: {str(e)}")
            results['errors'].append(str(e))

        return results


def main():
    parser = argparse.ArgumentParser(
        description='校园活动报名名单整理与签到统计工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
使用示例:
  # 从文件夹读取报名表，从文件读取签到表
  python main.py --signup-folder ./报名表 --signin-file 签到表.xlsx
  
  # 读取单个报名表
  python main.py --signup-file 报名表.xlsx --signin-file 签到表.xlsx
  
  # 指定输出目录和活动名称
  python main.py --signup-folder ./报名表 --signin-file 签到表.xlsx --output ./结果 --activity "2024迎新晚会"
  
  # 不生成图表
  python main.py --signup-folder ./报名表 --signin-file 签到表.xlsx --no-charts
        '''
    )

    signup_group = parser.add_mutually_exclusive_group(required=True)
    signup_group.add_argument(
        '--signup-folder', '-sf',
        type=str,
        help='包含报名表的文件夹路径'
    )
    signup_group.add_argument(
        '--signup-file', '-s',
        type=str,
        help='单个报名表文件路径'
    )

    parser.add_argument(
        '--signin-file', '-i',
        type=str,
        default=None,
        help='签到表文件路径（可选，不提供则跳过签到匹配）'
    )

    parser.add_argument(
        '--output', '-o',
        type=str,
        default=None,
        help='输出目录路径（默认为当前目录下的 output 文件夹）'
    )

    parser.add_argument(
        '--activity', '-a',
        type=str,
        default=None,
        help='活动名称（可选，未提供则从报名表自动检测）'
    )

    parser.add_argument(
        '--no-charts',
        action='store_true',
        help='不生成图表'
    )

    args = parser.parse_args()

    print_header()

    tool = ActivitySigninTool()
    
    result = tool.process(
        signup_folder=args.signup_folder,
        signup_file=args.signup_file,
        signin_file=args.signin_file,
        output_dir=args.output,
        activity_name=args.activity,
        no_charts=args.no_charts
    )

    if not result['success']:
        sys.exit(1)


if __name__ == '__main__':
    main()
