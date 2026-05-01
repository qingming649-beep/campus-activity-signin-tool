import pandas as pd
import numpy as np
from typing import Tuple, List, Dict, Any
from datetime import datetime


class DataCleaner:
    def __init__(self):
        pass

    def _normalize_student_id(self, student_id: Any) -> str:
        if pd.isna(student_id):
            return ''
        student_id_str = str(student_id).strip()
        if student_id_str.isdigit():
            return student_id_str
        student_id_str = student_id_str.replace(' ', '').replace('.', '')
        import re
        match = re.search(r'\d+', student_id_str)
        if match:
            return match.group()
        return student_id_str

    def _normalize_name(self, name: Any) -> str:
        if pd.isna(name):
            return ''
        name_str = str(name).strip()
        name_str = name_str.replace(' ', '')
        return name_str

    def _normalize_college(self, college: Any) -> str:
        if pd.isna(college):
            return ''
        return str(college).strip()

    def _normalize_class(self, class_name: Any) -> str:
        if pd.isna(class_name):
            return ''
        return str(class_name).strip()

    def _normalize_activity_name(self, activity_name: Any) -> str:
        if pd.isna(activity_name):
            return ''
        return str(activity_name).strip()

    def clean_signup_data(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        if df.empty:
            return pd.DataFrame(), pd.DataFrame(), pd.DataFrame()

        df_clean = df.copy()

        df_clean['学号_标准化'] = df_clean.get('学号', pd.Series([])).apply(self._normalize_student_id)
        df_clean['姓名_标准化'] = df_clean.get('姓名', pd.Series([])).apply(self._normalize_name)
        df_clean['活动名称_标准化'] = df_clean.get('活动名称', pd.Series([])).apply(self._normalize_activity_name)
        df_clean['_has_student_id'] = (df_clean['学号_标准化'] != '')

        incomplete_mask = (
            (df_clean['姓名_标准化'] == '') |
            (df_clean.get('学院', pd.Series([])).apply(lambda x: str(x).strip() if not pd.isna(x) else '') == '') |
            (df_clean.get('班级', pd.Series([])).apply(lambda x: str(x).strip() if not pd.isna(x) else '') == '') |
            (df_clean['活动名称_标准化'] == '')
        )

        df_incomplete = df_clean[incomplete_mask].copy()
        df_complete = df_clean[~incomplete_mask].copy()

        if df_complete.empty:
            return pd.DataFrame(), pd.DataFrame(), df_incomplete

        has_id_mask = df_complete['_has_student_id']
        no_id_mask = ~has_id_mask

        duplicate_mask = pd.Series([False] * len(df_complete), index=df_complete.index)

        if has_id_mask.any():
            with_id_df = df_complete[has_id_mask]
            id_dup_mask = with_id_df.duplicated(
                subset=['学号_标准化', '活动名称_标准化'],
                keep='first'
            )
            duplicate_mask.loc[id_dup_mask.index] = id_dup_mask

        if no_id_mask.any():
            no_id_df = df_complete[no_id_mask]
            name_dup_mask = no_id_df.duplicated(
                subset=['姓名_标准化', '活动名称_标准化'],
                keep='first'
            )
            duplicate_mask.loc[name_dup_mask.index] = name_dup_mask

        df_duplicates = df_complete[duplicate_mask].copy()
        df_deduplicated = df_complete[~duplicate_mask].copy()

        columns_to_keep = [col for col in df.columns if col not in ['学号_标准化', '姓名_标准化', '活动名称_标准化', '_has_student_id']]
        df_deduplicated_final = df_deduplicated[columns_to_keep].copy()
        df_duplicates_final = df_duplicates[columns_to_keep].copy()
        df_incomplete_final = df_incomplete[columns_to_keep].copy()

        return df_deduplicated_final, df_duplicates_final, df_incomplete_final

    def clean_signin_data(self, df: pd.DataFrame) -> pd.DataFrame:
        if df.empty:
            return pd.DataFrame()

        df_clean = df.copy()

        if '学号' in df_clean.columns:
            df_clean['学号'] = df_clean['学号'].apply(self._normalize_student_id)

        if '姓名' in df_clean.columns:
            df_clean['姓名'] = df_clean['姓名'].apply(self._normalize_name)

        if '是否签到' in df_clean.columns:
            df_clean['是否签到'] = df_clean['是否签到'].apply(self._normalize_is_signed)

        return df_clean

    def _normalize_is_signed(self, value: Any) -> bool:
        if pd.isna(value):
            return False
        value_str = str(value).strip().lower()
        if value_str in ['是', '已签到', '签到', 'yes', 'y', 'true', '1', '已签']:
            return True
        if value_str in ['否', '未签到', '未签', 'no', 'n', 'false', '0']:
            return False
        if value_str:
            return True
        return False

    def get_activity_list(self, df: pd.DataFrame) -> List[str]:
        if df.empty or '活动名称' not in df.columns:
            return []
        activities = df['活动名称'].dropna().unique().tolist()
        return [str(act).strip() for act in activities if str(act).strip()]

    def filter_by_activity(self, df: pd.DataFrame, activity_name: str) -> pd.DataFrame:
        if df.empty or '活动名称' not in df.columns:
            return pd.DataFrame()
        
        activity_normalized = self._normalize_activity_name(activity_name)
        
        mask = df['活动名称'].apply(
            lambda x: self._normalize_activity_name(x) == activity_normalized
        )
        
        return df[mask].copy()

    def detect_signin_status(self, df: pd.DataFrame) -> pd.Series:
        if df.empty:
            return pd.Series(dtype=bool)

        if '是否签到' in df.columns:
            return df['是否签到'].apply(self._normalize_is_signed)

        if '签到时间' in df.columns:
            return ~pd.isna(df['签到时间'])

        return pd.Series([True] * len(df), index=df.index)
