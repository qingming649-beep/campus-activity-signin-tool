import pandas as pd
import numpy as np
import os
from typing import List, Dict, Any
from datetime import datetime, timedelta
import random


class SampleDataGenerator:
    def __init__(self):
        self.colleges = [
            '计算机学院',
            '电子信息学院',
            '经济管理学院',
            '外国语学院',
            '机械工程学院',
            '土木建筑学院',
            '艺术设计学院',
            '法学院'
        ]
        
        self.class_prefixes = {
            '计算机学院': ['计科', '软工', '网安'],
            '电子信息学院': ['电信', '通信', '电子'],
            '经济管理学院': ['金融', '会计', '国贸'],
            '外国语学院': ['英语', '日语', '翻译'],
            '机械工程学院': ['机械', '车辆', '智能制造'],
            '土木建筑学院': ['土木', '建筑', '给排水'],
            '艺术设计学院': ['视觉', '环艺', '产品'],
            '法学院': ['法学', '知识产权']
        }
        
        self.names = [
            '张三', '李四', '王五', '赵六', '钱七', '孙八', '周九', '吴十',
            '郑一', '王二', '冯三', '陈四', '褚五', '卫六', '蒋七', '沈八',
            '韩梅梅', '李雷', '王芳', '刘洋', '张伟', '王静', '李娜', '王强',
            '张磊', '刘敏', '杨洋', '赵亮', '周杰', '吴昊', '郑鑫', '王宇',
            '李婷', '陈瑶', '冯雪', '褚丽', '卫佳', '蒋欣', '沈悦', '韩萌',
            '张宇', '刘畅', '王涛', '赵敏', '孙浩', '周璇', '吴迪', '郑阳'
        ]
        
        self.phone_prefixes = ['138', '139', '186', '189', '135', '136', '150', '151', '158', '159']

    def generate_student_id(self, year: int = 2022, index: int = 1) -> str:
        return f"{year}{index:06d}"

    def generate_phone(self) -> str:
        prefix = random.choice(self.phone_prefixes)
        suffix = ''.join([str(random.randint(0, 9)) for _ in range(8)])
        return prefix + suffix

    def generate_class_name(self, college: str, year: int = 2022, class_num: int = 1) -> str:
        prefixes = self.class_prefixes.get(college, ['班'])
        prefix = random.choice(prefixes)
        return f"{year}{prefix}{class_num}班"

    def generate_signup_data(
        self,
        activity_name: str,
        num_students: int = 50,
        start_date: datetime = None
    ) -> pd.DataFrame:
        if start_date is None:
            start_date = datetime.now() - timedelta(days=30)
        
        data = []
        
        for i in range(num_students):
            college = random.choice(self.colleges)
            class_num = random.randint(1, 4)
            year = random.choice([2021, 2022, 2023])
            
            signup_days = random.randint(1, 30)
            signup_time = start_date + timedelta(days=signup_days)
            signup_time = signup_time.replace(
                hour=random.randint(8, 22),
                minute=random.randint(0, 59)
            )
            
            student = {
                '姓名': random.choice(self.names),
                '学号': self.generate_student_id(year, i + 1),
                '学院': college,
                '班级': self.generate_class_name(college, year, class_num),
                '手机号': self.generate_phone(),
                '活动名称': activity_name,
                '报名时间': signup_time.strftime('%Y-%m-%d %H:%M:%S')
            }
            data.append(student)
        
        return pd.DataFrame(data)

    def generate_signin_data(
        self,
        signup_df: pd.DataFrame,
        signin_rate: float = 0.8,
        signin_date: datetime = None
    ) -> pd.DataFrame:
        if signin_date is None:
            signin_date = datetime.now()
        
        num_signup = len(signup_df)
        num_signin = int(num_signup * signin_rate)
        
        signed_indices = random.sample(range(num_signup), num_signin)
        
        data = []
        
        for idx in signed_indices:
            row = signup_df.iloc[idx]
            
            signin_hour = random.randint(18, 21)
            signin_minute = random.randint(0, 59)
            signin_time = signin_date.replace(
                hour=signin_hour,
                minute=signin_minute
            )
            
            student = {
                '姓名': row['姓名'],
                '学号': row['学号'],
                '签到时间': signin_time.strftime('%Y-%m-%d %H:%M:%S'),
                '是否签到': '是'
            }
            data.append(student)
        
        not_signed_indices = [i for i in range(num_signup) if i not in signed_indices]
        for idx in not_signed_indices[:random.randint(0, min(5, len(not_signed_indices)))]:
            row = signup_df.iloc[idx]
            student = {
                '姓名': row['姓名'],
                '学号': row['学号'],
                '签到时间': '',
                '是否签到': '否'
            }
            data.append(student)
        
        return pd.DataFrame(data)

    def generate_duplicates(
        self,
        df: pd.DataFrame,
        num_duplicates: int = 5
    ) -> pd.DataFrame:
        if len(df) == 0:
            return pd.DataFrame()
        
        duplicate_indices = random.sample(range(len(df)), min(num_duplicates, len(df)))
        duplicates = df.iloc[duplicate_indices].copy()
        
        for i in range(len(duplicates)):
            if random.random() > 0.5:
                signup_time = datetime.now() - timedelta(days=random.randint(1, 10))
                duplicates.iloc[i, df.columns.get_loc('报名时间')] = signup_time.strftime('%Y-%m-%d %H:%M:%S')
        
        return duplicates

    def generate_incomplete(
        self,
        num_incomplete: int = 5,
        activity_name: str = ''
    ) -> pd.DataFrame:
        data = []
        
        for i in range(num_incomplete):
            student = {
                '姓名': random.choice(self.names) if random.random() > 0.3 else '',
                '学号': self.generate_student_id(2022, 1000 + i) if random.random() > 0.3 else '',
                '学院': random.choice(self.colleges) if random.random() > 0.3 else '',
                '班级': '',
                '手机号': self.generate_phone() if random.random() > 0.5 else '',
                '活动名称': activity_name if random.random() > 0.2 else '',
                '报名时间': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            data.append(student)
        
        return pd.DataFrame(data)

    def create_sample_files(
        self,
        output_dir: str,
        activity_name: str = '2024年迎新晚会',
        num_signup: int = 60,
        num_files: int = 2
    ):
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        signup_folder = os.path.join(output_dir, '报名表')
        if not os.path.exists(signup_folder):
            os.makedirs(signup_folder)
        
        all_signup_data = pd.DataFrame()
        
        students_per_file = num_signup // num_files
        remaining = num_signup % num_files
        
        for file_idx in range(num_files):
            num_students = students_per_file + (1 if file_idx < remaining else 0)
            
            signup_df = self.generate_signup_data(
                activity_name=activity_name,
                num_students=num_students
            )
            
            if file_idx == num_files - 1:
                duplicates = self.generate_duplicates(signup_df, num_duplicates=3)
                signup_df = pd.concat([signup_df, duplicates], ignore_index=True)
            
            signup_path = os.path.join(signup_folder, f'报名表_{file_idx + 1}.xlsx')
            with pd.ExcelWriter(signup_path, engine='xlsxwriter') as writer:
                signup_df.to_excel(writer, index=False, sheet_name='Sheet1')
            print(f"生成: {signup_path}")
            
            all_signup_data = pd.concat([all_signup_data, signup_df], ignore_index=True)
        
        signin_df = self.generate_signin_data(
            all_signup_data,
            signin_rate=0.75
        )
        
        signin_path = os.path.join(output_dir, '签到表.xlsx')
        with pd.ExcelWriter(signin_path, engine='xlsxwriter') as writer:
            signin_df.to_excel(writer, index=False, sheet_name='Sheet1')
        print(f"生成: {signin_path}")
        
        print()
        print("示例数据生成完成！")
        print(f"报名表文件夹: {signup_folder}")
        print(f"签到表: {signin_path}")
        print(f"总报名记录: {len(all_signup_data)} 条")
        print(f"签到记录: {len(signin_df)} 条")
        
        return {
            'signup_folder': signup_folder,
            'signin_file': signin_path,
            'signup_count': len(all_signup_data),
            'signin_count': len(signin_df)
        }


def main():
    print("=" * 50)
    print("    示例数据生成器")
    print("=" * 50)
    print()
    
    generator = SampleDataGenerator()
    
    output_dir = os.path.join(os.getcwd(), 'sample_data')
    
    result = generator.create_sample_files(
        output_dir=output_dir,
        activity_name='2024年迎新晚会',
        num_signup=60,
        num_files=2
    )
    
    print()
    print("测试命令示例:")
    print(f"python -m campus_activity_signin_tool --signup-folder {result['signup_folder']} --signin-file {result['signin_file']}")
    print()


if __name__ == '__main__':
    main()
