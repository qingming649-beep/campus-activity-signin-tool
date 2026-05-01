import pandas as pd
import numpy as np
from typing import Tuple, List, Dict, Any
from dataclasses import dataclass


@dataclass
class MatchResult:
    signed_in_df: pd.DataFrame
    not_signed_in_df: pd.DataFrame
    signed_with_student_id_match: int
    signed_with_name_match: int
    match_details: List[Dict[str, Any]]


class Matcher:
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
        return str(name).strip().replace(' ', '')

    def _detect_signed_in(self, signin_row: pd.Series) -> bool:
        if '是否签到' in signin_row.index:
            value = signin_row.get('是否签到')
            if pd.isna(value):
                return False
            value_str = str(value).strip().lower()
            if value_str in ['是', '已签到', '签到', 'yes', 'y', 'true', '1', '已签']:
                return True
            if value_str in ['否', '未签到', '未签', 'no', 'n', 'false', '0']:
                return False
            if value_str:
                return True
        if '签到时间' in signin_row.index:
            return not pd.isna(signin_row.get('签到时间'))
        return True

    def match_signup_and_signin(
        self,
        signup_df: pd.DataFrame,
        signin_df: pd.DataFrame
    ) -> MatchResult:
        if signup_df.empty:
            return MatchResult(
                signed_in_df=pd.DataFrame(),
                not_signed_in_df=pd.DataFrame(),
                signed_with_student_id_match=0,
                signed_with_name_match=0,
                match_details=[]
            )

        signup_df = signup_df.copy()
        signin_df = signin_df.copy()

        signup_df['_normalized_student_id'] = signup_df.get('学号', pd.Series([])).apply(self._normalize_student_id)
        signup_df['_normalized_name'] = signup_df.get('姓名', pd.Series([])).apply(self._normalize_name)

        signin_df['_normalized_student_id'] = signin_df.get('学号', pd.Series([])).apply(self._normalize_student_id)
        signin_df['_normalized_name'] = signin_df.get('姓名', pd.Series([])).apply(self._normalize_name)

        signin_signed_indices = []
        for idx, row in signin_df.iterrows():
            if self._detect_signed_in(row):
                signin_signed_indices.append(idx)

        signin_signed_df = signin_df.loc[signin_signed_indices].copy()

        signed_student_id_set = set()
        signed_name_set = set()

        if not signin_signed_df.empty:
            signed_student_id_set = set(
                signin_signed_df[signin_signed_df['_normalized_student_id'] != '']['_normalized_student_id']
            )
            signed_name_set = set(
                signin_signed_df[signin_signed_df['_normalized_name'] != '']['_normalized_name']
            )

        matched_by_student_id = []
        matched_by_name = []
        not_signed_in = []
        match_details = []

        for idx, signup_row in signup_df.iterrows():
            student_id = signup_row['_normalized_student_id']
            name = signup_row['_normalized_name']

            signed_flag = False
            match_method = None
            signin_info = {}

            if student_id and student_id in signed_student_id_set:
                matched_signin = signin_signed_df[
                    signin_signed_df['_normalized_student_id'] == student_id
                ]
                if not matched_signin.empty:
                    signed_flag = True
                    match_method = '学号匹配'
                    first_match = matched_signin.iloc[0]
                    if '签到时间' in first_match.index:
                        signin_info['签到时间'] = first_match.get('签到时间')
                    if '是否签到' in first_match.index:
                        signin_info['是否签到'] = first_match.get('是否签到')

            if not signed_flag and name and name in signed_name_set:
                matched_signin = signin_signed_df[
                    (signin_signed_df['_normalized_name'] == name) &
                    (signin_signed_df['_normalized_student_id'] == '')
                ]
                if matched_signin.empty:
                    matched_signin = signin_signed_df[
                        signin_signed_df['_normalized_name'] == name
                    ]
                if not matched_signin.empty:
                    signed_flag = True
                    match_method = '姓名匹配'
                    first_match = matched_signin.iloc[0]
                    if '签到时间' in first_match.index:
                        signin_info['签到时间'] = first_match.get('签到时间')
                    if '是否签到' in first_match.index:
                        signin_info['是否签到'] = first_match.get('是否签到')

            signup_dict = signup_row.to_dict()
            signup_dict.update(signin_info)
            signup_dict['匹配方式'] = match_method if match_method else '未匹配'

            detail = {
                '姓名': signup_row.get('姓名', ''),
                '学号': signup_row.get('学号', ''),
                '是否签到': '已签到' if signed_flag else '未签到',
                '匹配方式': match_method if match_method else '无'
            }
            match_details.append(detail)

            if signed_flag:
                if match_method == '学号匹配':
                    matched_by_student_id.append(signup_dict)
                else:
                    matched_by_name.append(signup_dict)
            else:
                not_signed_in.append(signup_dict)

        all_signed = matched_by_student_id + matched_by_name

        columns_to_drop = ['_normalized_student_id', '_normalized_name']

        def clean_df(df_list: List[Dict]) -> pd.DataFrame:
            if not df_list:
                return pd.DataFrame()
            result_df = pd.DataFrame(df_list)
            for col in columns_to_drop:
                if col in result_df.columns:
                    result_df = result_df.drop(columns=[col])
            return result_df

        signed_in_df = clean_df(all_signed)
        not_signed_in_df = clean_df(not_signed_in)

        return MatchResult(
            signed_in_df=signed_in_df,
            not_signed_in_df=not_signed_in_df,
            signed_with_student_id_match=len(matched_by_student_id),
            signed_with_name_match=len(matched_by_name),
            match_details=match_details
        )

    def get_match_statistics(self, match_result: MatchResult) -> Dict[str, Any]:
        total_signup = len(match_result.signed_in_df) + len(match_result.not_signed_in_df)
        total_signed = len(match_result.signed_in_df)
        total_not_signed = len(match_result.not_signed_in_df)
        
        signin_rate = (total_signed / total_signup * 100) if total_signup > 0 else 0

        return {
            '总报名人数': total_signup,
            '已签到人数': total_signed,
            '未签到人数': total_not_signed,
            '签到率': f"{signin_rate:.2f}%",
            '学号匹配签到人数': match_result.signed_with_student_id_match,
            '姓名匹配签到人数': match_result.signed_with_name_match
        }
