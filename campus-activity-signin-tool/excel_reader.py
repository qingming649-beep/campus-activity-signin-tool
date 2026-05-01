import os
import pandas as pd
from typing import List, Dict, Any, Tuple, Optional
from dataclasses import dataclass
import warnings
warnings.filterwarnings('ignore')

@dataclass
class ColumnMapping:
    name: List[str] = None
    student_id: List[str] = None
    college: List[str] = None
    class_name: List[str] = None
    phone: List[str] = None
    activity_name: List[str] = None
    signup_time: List[str] = None
    signin_time: List[str] = None
    is_signed: List[str] = None

    def __post_init__(self):
        if self.name is None:
            self.name = ['姓名', '名字', 'Name', 'name', '学生姓名']
        if self.student_id is None:
            self.student_id = ['学号', '学生ID', 'Student ID', 'student_id', 'id', 'ID']
        if self.college is None:
            self.college = ['学院', '院系', 'College', 'college', 'Department', 'department']
        if self.class_name is None:
            self.class_name = ['班级', '班', 'Class', 'class']
        if self.phone is None:
            self.phone = ['手机号', '电话', '手机号码', '联系电话', 'Phone', 'phone']
        if self.activity_name is None:
            self.activity_name = ['活动名称', '活动名', '活动', 'Activity', 'activity', 'Activity Name']
        if self.signup_time is None:
            self.signup_time = ['报名时间', '报名日期', 'Signup Time', 'signup_time', '时间', 'Time']
        if self.signin_time is None:
            self.signin_time = ['签到时间', '签到日期', 'Signin Time', 'signin_time', '时间', 'Time']
        if self.is_signed is None:
            self.is_signed = ['是否签到', '签到状态', '状态', 'Is Signed', 'is_signed', '签到']


@dataclass
class SignupRequiredFields:
    name: str = '姓名'
    student_id: str = '学号'
    college: str = '学院'
    class_name: str = '班级'
    activity_name: str = '活动名称'


@dataclass
class SigninRequiredFields:
    name: str = '姓名'
    student_id: str = '学号'
    signin_time_or_is_signed: str = '签到时间或是否签到'


class ExcelReader:
    def __init__(self):
        self.column_mapping = ColumnMapping()
        self.signup_required = SignupRequiredFields()
        self.signin_required = SigninRequiredFields()

    def _find_column_name(self, df: pd.DataFrame, possible_names: List[str]) -> Optional[str]:
        df_columns_lower = {str(col).strip().lower(): col for col in df.columns}
        for name in possible_names:
            name_lower = str(name).strip().lower()
            if name_lower in df_columns_lower:
                return df_columns_lower[name_lower]
            for col in df.columns:
                if name_lower in str(col).strip().lower():
                    return col
        return None

    def _standardize_columns(self, df: pd.DataFrame, file_type: str) -> Tuple[pd.DataFrame, Dict[str, str]]:
        column_map = {}
        
        if file_type == 'signup':
            name_col = self._find_column_name(df, self.column_mapping.name)
            student_id_col = self._find_column_name(df, self.column_mapping.student_id)
            college_col = self._find_column_name(df, self.column_mapping.college)
            class_col = self._find_column_name(df, self.column_mapping.class_name)
            phone_col = self._find_column_name(df, self.column_mapping.phone)
            activity_col = self._find_column_name(df, self.column_mapping.activity_name)
            signup_time_col = self._find_column_name(df, self.column_mapping.signup_time)

            if name_col:
                column_map[name_col] = '姓名'
            if student_id_col:
                column_map[student_id_col] = '学号'
            if college_col:
                column_map[college_col] = '学院'
            if class_col:
                column_map[class_col] = '班级'
            if phone_col:
                column_map[phone_col] = '手机号'
            if activity_col:
                column_map[activity_col] = '活动名称'
            if signup_time_col:
                column_map[signup_time_col] = '报名时间'

        elif file_type == 'signin':
            name_col = self._find_column_name(df, self.column_mapping.name)
            student_id_col = self._find_column_name(df, self.column_mapping.student_id)
            signin_time_col = self._find_column_name(df, self.column_mapping.signin_time)
            is_signed_col = self._find_column_name(df, self.column_mapping.is_signed)

            if name_col:
                column_map[name_col] = '姓名'
            if student_id_col:
                column_map[student_id_col] = '学号'
            if signin_time_col:
                column_map[signin_time_col] = '签到时间'
            if is_signed_col:
                column_map[is_signed_col] = '是否签到'

        df_renamed = df.rename(columns=column_map)
        return df_renamed, column_map

    def _check_signup_fields(self, df: pd.DataFrame) -> List[str]:
        missing_fields = []
        if '姓名' not in df.columns:
            missing_fields.append('姓名')
        if '学号' not in df.columns:
            missing_fields.append('学号')
        if '学院' not in df.columns:
            missing_fields.append('学院')
        if '班级' not in df.columns:
            missing_fields.append('班级')
        if '活动名称' not in df.columns:
            missing_fields.append('活动名称')
        return missing_fields

    def _check_signin_fields(self, df: pd.DataFrame) -> List[str]:
        missing_fields = []
        if '姓名' not in df.columns:
            missing_fields.append('姓名')
        if '学号' not in df.columns:
            missing_fields.append('学号')
        if '签到时间' not in df.columns and '是否签到' not in df.columns:
            missing_fields.append('签到时间或是否签到')
        return missing_fields

    def read_signup_file(self, file_path: str) -> Tuple[pd.DataFrame, List[str], bool]:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"文件不存在: {file_path}")
        
        if not (file_path.endswith('.xlsx') or file_path.endswith('.xls')):
            raise ValueError(f"文件格式不支持，请提供 xlsx 或 xls 格式的文件: {file_path}")

        df = pd.read_excel(file_path, engine='openpyxl') if file_path.endswith('.xlsx') else pd.read_excel(file_path)
        
        df_standardized, _ = self._standardize_columns(df, 'signup')
        
        missing_fields = self._check_signup_fields(df_standardized)
        is_valid = len(missing_fields) == 0
        
        return df_standardized, missing_fields, is_valid

    def read_signin_file(self, file_path: str) -> Tuple[pd.DataFrame, List[str], bool]:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"文件不存在: {file_path}")
        
        if not (file_path.endswith('.xlsx') or file_path.endswith('.xls')):
            raise ValueError(f"文件格式不支持，请提供 xlsx 或 xls 格式的文件: {file_path}")

        df = pd.read_excel(file_path, engine='openpyxl') if file_path.endswith('.xlsx') else pd.read_excel(file_path)
        
        df_standardized, _ = self._standardize_columns(df, 'signin')
        
        missing_fields = self._check_signin_fields(df_standardized)
        is_valid = len(missing_fields) == 0
        
        return df_standardized, missing_fields, is_valid

    def read_signup_folder(self, folder_path: str) -> Tuple[pd.DataFrame, Dict[str, List[str]], Dict[str, bool]]:
        if not os.path.exists(folder_path):
            raise FileNotFoundError(f"文件夹不存在: {folder_path}")
        
        if not os.path.isdir(folder_path):
            raise NotADirectoryError(f"路径不是一个文件夹: {folder_path}")

        excel_files = []
        for f in os.listdir(folder_path):
            if f.endswith('.xlsx') or f.endswith('.xls'):
                if not f.startswith('~$'):
                    excel_files.append(os.path.join(folder_path, f))

        if not excel_files:
            raise ValueError(f"文件夹中没有找到 Excel 文件: {folder_path}")

        all_data = []
        file_errors = {}
        file_validity = {}

        for file_path in excel_files:
            try:
                df, missing_fields, is_valid = self.read_signup_file(file_path)
                file_name = os.path.basename(file_path)
                file_errors[file_name] = missing_fields
                file_validity[file_name] = is_valid
                
                if is_valid:
                    all_data.append(df)
            except Exception as e:
                file_name = os.path.basename(file_path)
                file_errors[file_name] = [f"读取错误: {str(e)}"]
                file_validity[file_name] = False

        if all_data:
            combined_df = pd.concat(all_data, ignore_index=True)
        else:
            combined_df = pd.DataFrame()

        return combined_df, file_errors, file_validity

    def get_file_columns(self, file_path: str) -> List[str]:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"文件不存在: {file_path}")
        
        df = pd.read_excel(file_path, engine='openpyxl') if file_path.endswith('.xlsx') else pd.read_excel(file_path)
        return list(df.columns)
