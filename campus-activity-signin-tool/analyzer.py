import pandas as pd
import numpy as np
from typing import Dict, Any, List, Tuple
from dataclasses import dataclass


@dataclass
class StatisticsResult:
    college_stats_df: pd.DataFrame
    class_stats_df: pd.DataFrame
    overall_summary: Dict[str, Any]


class Analyzer:
    def __init__(self):
        pass

    def _normalize_college(self, college: Any) -> str:
        if pd.isna(college):
            return '未知学院'
        college_str = str(college).strip()
        if not college_str:
            return '未知学院'
        return college_str

    def _normalize_class(self, class_name: Any) -> str:
        if pd.isna(class_name):
            return '未知班级'
        class_str = str(class_name).strip()
        if not class_str:
            return '未知班级'
        return class_str

    def analyze_by_college(
        self,
        signup_df: pd.DataFrame,
        signed_in_df: pd.DataFrame,
        not_signed_in_df: pd.DataFrame
    ) -> pd.DataFrame:
        if signup_df.empty:
            return pd.DataFrame(columns=['学院', '报名人数', '签到人数', '未签到人数', '签到率'])

        signup_copy = signup_df.copy()
        signed_in_copy = signed_in_df.copy()
        not_signed_in_copy = not_signed_in_df.copy()

        signup_copy['学院_标准化'] = signup_copy.get('学院', pd.Series([])).apply(self._normalize_college)
        if not signed_in_copy.empty:
            signed_in_copy['学院_标准化'] = signed_in_copy.get('学院', pd.Series([])).apply(self._normalize_college)
        if not not_signed_in_copy.empty:
            not_signed_in_copy['学院_标准化'] = not_signed_in_copy.get('学院', pd.Series([])).apply(self._normalize_college)

        signup_by_college = signup_copy.groupby('学院_标准化').size().reset_index(name='报名人数')

        if not signed_in_copy.empty:
            signed_by_college = signed_in_copy.groupby('学院_标准化').size().reset_index(name='签到人数')
        else:
            signed_by_college = pd.DataFrame(columns=['学院_标准化', '签到人数'])

        if not not_signed_in_copy.empty:
            not_signed_by_college = not_signed_in_copy.groupby('学院_标准化').size().reset_index(name='未签到人数')
        else:
            not_signed_by_college = pd.DataFrame(columns=['学院_标准化', '未签到人数'])

        result = signup_by_college.merge(
            signed_by_college,
            on='学院_标准化',
            how='left'
        )
        result = result.merge(
            not_signed_by_college,
            on='学院_标准化',
            how='left'
        )

        result['签到人数'] = result['签到人数'].fillna(0).astype(int)
        result['未签到人数'] = result['未签到人数'].fillna(0).astype(int)

        result['签到率'] = result.apply(
            lambda row: f"{(row['签到人数'] / row['报名人数'] * 100):.2f}%" if row['报名人数'] > 0 else '0.00%',
            axis=1
        )

        result = result.rename(columns={'学院_标准化': '学院'})
        
        cols_order = ['学院', '报名人数', '签到人数', '未签到人数', '签到率']
        result = result[[col for col in cols_order if col in result.columns]]

        result = result.sort_values('报名人数', ascending=False)

        return result

    def analyze_by_class(
        self,
        signup_df: pd.DataFrame,
        signed_in_df: pd.DataFrame,
        not_signed_in_df: pd.DataFrame
    ) -> pd.DataFrame:
        if signup_df.empty:
            return pd.DataFrame(columns=['学院', '班级', '报名人数', '签到人数', '未签到人数', '签到率'])

        signup_copy = signup_df.copy()
        signed_in_copy = signed_in_df.copy()
        not_signed_in_copy = not_signed_in_df.copy()

        signup_copy['学院_标准化'] = signup_copy.get('学院', pd.Series([])).apply(self._normalize_college)
        signup_copy['班级_标准化'] = signup_copy.get('班级', pd.Series([])).apply(self._normalize_class)
        
        if not signed_in_copy.empty:
            signed_in_copy['学院_标准化'] = signed_in_copy.get('学院', pd.Series([])).apply(self._normalize_college)
            signed_in_copy['班级_标准化'] = signed_in_copy.get('班级', pd.Series([])).apply(self._normalize_class)
        
        if not not_signed_in_copy.empty:
            not_signed_in_copy['学院_标准化'] = not_signed_in_copy.get('学院', pd.Series([])).apply(self._normalize_college)
            not_signed_in_copy['班级_标准化'] = not_signed_in_copy.get('班级', pd.Series([])).apply(self._normalize_class)

        signup_by_class = signup_copy.groupby(['学院_标准化', '班级_标准化']).size().reset_index(name='报名人数')

        if not signed_in_copy.empty:
            signed_by_class = signed_in_copy.groupby(['学院_标准化', '班级_标准化']).size().reset_index(name='签到人数')
        else:
            signed_by_class = pd.DataFrame(columns=['学院_标准化', '班级_标准化', '签到人数'])

        if not not_signed_in_copy.empty:
            not_signed_by_class = not_signed_in_copy.groupby(['学院_标准化', '班级_标准化']).size().reset_index(name='未签到人数')
        else:
            not_signed_by_class = pd.DataFrame(columns=['学院_标准化', '班级_标准化', '未签到人数'])

        result = signup_by_class.merge(
            signed_by_class,
            on=['学院_标准化', '班级_标准化'],
            how='left'
        )
        result = result.merge(
            not_signed_by_class,
            on=['学院_标准化', '班级_标准化'],
            how='left'
        )

        result['签到人数'] = result['签到人数'].fillna(0).astype(int)
        result['未签到人数'] = result['未签到人数'].fillna(0).astype(int)

        result['签到率'] = result.apply(
            lambda row: f"{(row['签到人数'] / row['报名人数'] * 100):.2f}%" if row['报名人数'] > 0 else '0.00%',
            axis=1
        )

        result = result.rename(columns={
            '学院_标准化': '学院',
            '班级_标准化': '班级'
        })

        cols_order = ['学院', '班级', '报名人数', '签到人数', '未签到人数', '签到率']
        result = result[[col for col in cols_order if col in result.columns]]

        result = result.sort_values(['学院', '报名人数'], ascending=[True, False])

        return result

    def get_overall_summary(
        self,
        signup_df: pd.DataFrame,
        signed_in_df: pd.DataFrame,
        not_signed_in_df: pd.DataFrame,
        duplicates_df: pd.DataFrame,
        incomplete_df: pd.DataFrame
    ) -> Dict[str, Any]:
        total_signup = len(signup_df)
        total_signed = len(signed_in_df)
        total_not_signed = len(not_signed_in_df)
        total_duplicates = len(duplicates_df)
        total_incomplete = len(incomplete_df)

        signin_rate = (total_signed / total_signup * 100) if total_signup > 0 else 0
        duplicate_rate = (total_duplicates / (total_signup + total_duplicates) * 100) if (total_signup + total_duplicates) > 0 else 0
        incomplete_rate = (total_incomplete / (total_signup + total_duplicates + total_incomplete) * 100) if (total_signup + total_duplicates + total_incomplete) > 0 else 0

        colleges_count = 0
        classes_count = 0
        if not signup_df.empty:
            colleges = signup_df.get('学院', pd.Series([])).dropna().unique()
            colleges_count = len([c for c in colleges if str(c).strip()])
            classes = signup_df.get('班级', pd.Series([])).dropna().unique()
            classes_count = len([c for c in classes if str(c).strip()])

        return {
            '总报名人数（去重后）': total_signup,
            '已签到人数': total_signed,
            '未签到人数': total_not_signed,
            '总签到率': f"{signin_rate:.2f}%",
            '重复报名记录数': total_duplicates,
            '重复率': f"{duplicate_rate:.2f}%",
            '信息不完整记录数': total_incomplete,
            '信息不完整率': f"{incomplete_rate:.2f}%",
            '涉及学院数': colleges_count,
            '涉及班级数': classes_count
        }

    def analyze(
        self,
        signup_df: pd.DataFrame,
        signed_in_df: pd.DataFrame,
        not_signed_in_df: pd.DataFrame,
        duplicates_df: pd.DataFrame = None,
        incomplete_df: pd.DataFrame = None
    ) -> StatisticsResult:
        if duplicates_df is None:
            duplicates_df = pd.DataFrame()
        if incomplete_df is None:
            incomplete_df = pd.DataFrame()

        college_stats = self.analyze_by_college(
            signup_df, signed_in_df, not_signed_in_df
        )

        class_stats = self.analyze_by_class(
            signup_df, signed_in_df, not_signed_in_df
        )

        overall_summary = self.get_overall_summary(
            signup_df, signed_in_df, not_signed_in_df,
            duplicates_df, incomplete_df
        )

        return StatisticsResult(
            college_stats_df=college_stats,
            class_stats_df=class_stats,
            overall_summary=overall_summary
        )
