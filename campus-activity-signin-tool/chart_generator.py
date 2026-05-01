import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional
import os

try:
    import matplotlib.pyplot as plt
    import matplotlib
    matplotlib.use('Agg')
    from matplotlib.font_manager import FontProperties
    from matplotlib.patches import Rectangle
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False


class ChartGenerator:
    def __init__(self):
        self.font = None
        if MATPLOTLIB_AVAILABLE:
            self._setup_chinese_font()

    def _setup_chinese_font(self):
        font_paths = [
            'C:/Windows/Fonts/msyh.ttc',
            'C:/Windows/Fonts/simhei.ttf',
            'C:/Windows/Fonts/simsun.ttc',
        ]
        
        for font_path in font_paths:
            if os.path.exists(font_path):
                try:
                    self.font = FontProperties(fname=font_path)
                    plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'SimSun', 'DejaVu Sans']
                    plt.rcParams['axes.unicode_minus'] = False
                    return
                except:
                    continue
        
        self.font = None
        plt.rcParams['font.sans-serif'] = ['DejaVu Sans']
        plt.rcParams['axes.unicode_minus'] = False

    def _parse_rate(self, rate_str: Any) -> float:
        if pd.isna(rate_str):
            return 0.0
        rate_str = str(rate_str)
        if '%' in rate_str:
            rate_str = rate_str.replace('%', '').strip()
        try:
            return float(rate_str)
        except:
            return 0.0

    def create_college_signin_rate_chart(
        self,
        college_stats_df: pd.DataFrame,
        output_path: str,
        title: str = '各学院签到率统计'
    ) -> bool:
        if not MATPLOTLIB_AVAILABLE:
            return False
        
        if college_stats_df.empty:
            return False

        try:
            df = college_stats_df.copy()

            if '学院' not in df.columns or '签到率' not in df.columns:
                return False

            df['签到率数值'] = df['签到率'].apply(self._parse_rate)

            df = df.sort_values('签到率数值', ascending=True)

            fig, ax = plt.subplots(figsize=(12, 8))

            colors = plt.cm.Blues(np.linspace(0.4, 0.8, len(df)))
            
            bars = ax.barh(df['学院'], df['签到率数值'], color=colors, height=0.6)

            for i, bar in enumerate(bars):
                width = bar.get_width()
                ax.text(
                    width + 1,
                    bar.get_y() + bar.get_height() / 2,
                    f'{width:.1f}%',
                    va='center',
                    fontproperties=self.font if self.font else None,
                    fontsize=10
                )

            ax.set_xlabel('签到率 (%)', fontproperties=self.font if self.font else None, fontsize=12)
            ax.set_ylabel('学院', fontproperties=self.font if self.font else None, fontsize=12)
            ax.set_title(title, fontproperties=self.font if self.font else None, fontsize=14, pad=20)

            ax.set_xlim(0, max(df['签到率数值'].max() * 1.1, 100) if not df['签到率数值'].empty else 100)

            for label in ax.get_yticklabels():
                label.set_fontproperties(self.font)

            plt.tight_layout()

            output_dir = os.path.dirname(output_path)
            if output_dir and not os.path.exists(output_dir):
                os.makedirs(output_dir)

            plt.savefig(output_path, dpi=150, bbox_inches='tight', facecolor='white')
            plt.close(fig)

            return True
        except Exception as e:
            print(f"生成学院签到率图表时出错: {e}")
            plt.close('all')
            return False

    def create_class_signup_count_chart(
        self,
        class_stats_df: pd.DataFrame,
        output_path: str,
        title: str = '各班级报名人数统计',
        top_n: int = 15
    ) -> bool:
        if not MATPLOTLIB_AVAILABLE:
            return False
        
        if class_stats_df.empty:
            return False

        try:
            df = class_stats_df.copy()

            if '班级' not in df.columns or '报名人数' not in df.columns:
                return False

            df = df.sort_values('报名人数', ascending=True)

            if len(df) > top_n:
                df = df.tail(top_n)
                title = f'{title} (Top {top_n})'

            fig, ax = plt.subplots(figsize=(12, 8))

            colors = plt.cm.Greens(np.linspace(0.4, 0.8, len(df)))
            
            bars = ax.barh(df['班级'], df['报名人数'], color=colors, height=0.6)

            for i, bar in enumerate(bars):
                width = bar.get_width()
                ax.text(
                    width + 0.5,
                    bar.get_y() + bar.get_height() / 2,
                    f'{int(width)}',
                    va='center',
                    fontproperties=self.font if self.font else None,
                    fontsize=10
                )

            ax.set_xlabel('报名人数', fontproperties=self.font if self.font else None, fontsize=12)
            ax.set_ylabel('班级', fontproperties=self.font if self.font else None, fontsize=12)
            ax.set_title(title, fontproperties=self.font if self.font else None, fontsize=14, pad=20)

            max_count = df['报名人数'].max() if not df.empty else 1
            ax.set_xlim(0, max_count * 1.15)

            for label in ax.get_yticklabels():
                label.set_fontproperties(self.font)

            plt.tight_layout()

            output_dir = os.path.dirname(output_path)
            if output_dir and not os.path.exists(output_dir):
                os.makedirs(output_dir)

            plt.savefig(output_path, dpi=150, bbox_inches='tight', facecolor='white')
            plt.close(fig)

            return True
        except Exception as e:
            print(f"生成班级报名人数图表时出错: {e}")
            plt.close('all')
            return False

    def create_college_signup_count_chart(
        self,
        college_stats_df: pd.DataFrame,
        output_path: str,
        title: str = '各学院报名人数统计'
    ) -> bool:
        if not MATPLOTLIB_AVAILABLE:
            return False
        
        if college_stats_df.empty:
            return False

        try:
            df = college_stats_df.copy()

            if '学院' not in df.columns or '报名人数' not in df.columns:
                return False

            df = df.sort_values('报名人数', ascending=True)

            fig, ax = plt.subplots(figsize=(12, 8))

            colors = plt.cm.Oranges(np.linspace(0.4, 0.8, len(df)))
            
            bars = ax.barh(df['学院'], df['报名人数'], color=colors, height=0.6)

            for i, bar in enumerate(bars):
                width = bar.get_width()
                ax.text(
                    width + 0.5,
                    bar.get_y() + bar.get_height() / 2,
                    f'{int(width)}',
                    va='center',
                    fontproperties=self.font if self.font else None,
                    fontsize=10
                )

            ax.set_xlabel('报名人数', fontproperties=self.font if self.font else None, fontsize=12)
            ax.set_ylabel('学院', fontproperties=self.font if self.font else None, fontsize=12)
            ax.set_title(title, fontproperties=self.font if self.font else None, fontsize=14, pad=20)

            max_count = df['报名人数'].max() if not df.empty else 1
            ax.set_xlim(0, max_count * 1.15)

            for label in ax.get_yticklabels():
                label.set_fontproperties(self.font)

            plt.tight_layout()

            output_dir = os.path.dirname(output_path)
            if output_dir and not os.path.exists(output_dir):
                os.makedirs(output_dir)

            plt.savefig(output_path, dpi=150, bbox_inches='tight', facecolor='white')
            plt.close(fig)

            return True
        except Exception as e:
            print(f"生成学院报名人数图表时出错: {e}")
            plt.close('all')
            return False

    def create_all_charts(
        self,
        college_stats_df: pd.DataFrame,
        class_stats_df: pd.DataFrame,
        output_dir: str,
        activity_name: str = ''
    ) -> Dict[str, str]:
        generated_charts = {}

        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

        base_title = activity_name if activity_name else ''

        if not college_stats_df.empty:
            college_rate_path = os.path.join(output_dir, '学院签到率统计.png')
            rate_title = f'{base_title} 各学院签到率统计' if base_title else '各学院签到率统计'
            if self.create_college_signin_rate_chart(college_stats_df, college_rate_path, rate_title):
                generated_charts['学院签到率'] = college_rate_path

            college_count_path = os.path.join(output_dir, '学院报名人数统计.png')
            count_title = f'{base_title} 各学院报名人数统计' if base_title else '各学院报名人数统计'
            if self.create_college_signup_count_chart(college_stats_df, college_count_path, count_title):
                generated_charts['学院报名人数'] = college_count_path

        if not class_stats_df.empty:
            class_count_path = os.path.join(output_dir, '班级报名人数统计.png')
            class_title = f'{base_title} 各班级报名人数统计' if base_title else '各班级报名人数统计'
            if self.create_class_signup_count_chart(class_stats_df, class_count_path, class_title):
                generated_charts['班级报名人数'] = class_count_path

        return generated_charts

    def is_matplotlib_available(self) -> bool:
        return MATPLOTLIB_AVAILABLE
