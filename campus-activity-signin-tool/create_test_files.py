import pandas as pd
import os
from datetime import datetime


def create_test_files(output_dir: str):
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    data = [
        {'姓名': '张三', '学号': '2022000001', '学院': '计算机学院', '班级': '2022计科1班', '手机号': '13800000001', '活动名称': '测试活动', '报名时间': '2024-01-01 10:00:00'},
        {'姓名': '李四', '学号': '2022000002', '学院': '电子信息学院', '班级': '2022电信1班', '手机号': '13800000002', '活动名称': '测试活动', '报名时间': '2024-01-01 11:00:00'},
        {'姓名': '王五', '学号': '2022000003', '学院': '经济管理学院', '班级': '2022金融1班', '手机号': '13800000003', '活动名称': '测试活动', '报名时间': '2024-01-01 12:00:00'},
    ]

    df = pd.DataFrame(data)

    print("=" * 50)
    print("生成测试文件...")
    print("=" * 50)

    test1_path = os.path.join(output_dir, '报名表_缺姓名.xlsx')
    df_no_name = df.drop(columns=['姓名'])
    with pd.ExcelWriter(test1_path, engine='xlsxwriter') as writer:
        df_no_name.to_excel(writer, index=False)
    print(f"[1] 生成: {test1_path} (缺少姓名字段)")

    test2_path = os.path.join(output_dir, '报名表_缺学号.xlsx')
    df_no_id = df.drop(columns=['学号'])
    with pd.ExcelWriter(test2_path, engine='xlsxwriter') as writer:
        df_no_id.to_excel(writer, index=False)
    print(f"[2] 生成: {test2_path} (缺少学号字段)")

    test3_path = os.path.join(output_dir, '报名表_缺学院班级活动.xlsx')
    df_no_college = df.drop(columns=['学院', '班级', '活动名称'])
    with pd.ExcelWriter(test3_path, engine='xlsxwriter') as writer:
        df_no_college.to_excel(writer, index=False)
    print(f"[3] 生成: {test3_path} (缺少学院、班级、活动名称字段)")

    signin_data = [
        {'姓名': '张三', '学号': '2022000001'},
        {'姓名': '李四', '学号': '2022000002'},
    ]
    df_signin = pd.DataFrame(signin_data)
    
    test4_path = os.path.join(output_dir, '签到表_缺签到时间.xlsx')
    with pd.ExcelWriter(test4_path, engine='xlsxwriter') as writer:
        df_signin.to_excel(writer, index=False)
    print(f"[4] 生成: {test4_path} (缺少签到时间和是否签到字段)")

    test5_path = os.path.join(output_dir, '报名表_学号为空.xlsx')
    df_empty_id = df.copy()
    df_empty_id.loc[0, '学号'] = ''
    df_empty_id.loc[1, '学号'] = pd.NA
    with pd.ExcelWriter(test5_path, engine='xlsxwriter') as writer:
        df_empty_id.to_excel(writer, index=False)
    print(f"[5] 生成: {test5_path} (部分学号为空，测试姓名匹配)")

    test6_path = os.path.join(output_dir, '报名表_字段顺序打乱.xlsx')
    df_shuffled = df[['活动名称', '手机号', '班级', '姓名', '学院', '报名时间', '学号']]
    with pd.ExcelWriter(test6_path, engine='xlsxwriter') as writer:
        df_shuffled.to_excel(writer, index=False)
    print(f"[6] 生成: {test6_path} (字段顺序打乱)")

    test7_path = os.path.join(output_dir, '报名表_有重复.xlsx')
    df_dup = pd.concat([df, df.head(2)], ignore_index=True)
    with pd.ExcelWriter(test7_path, engine='xlsxwriter') as writer:
        df_dup.to_excel(writer, index=False)
    print(f"[7] 生成: {test7_path} (包含重复记录)")

    signin_valid_data = [
        {'姓名': '张三', '学号': '2022000001', '签到时间': '2024-01-02 19:00:00', '是否签到': '是'},
        {'姓名': '李四', '学号': '2022000002', '签到时间': '2024-01-02 19:05:00', '是否签到': '是'},
        {'姓名': '王五', '学号': '2022000003', '签到时间': '', '是否签到': '否'},
    ]
    df_signin_valid = pd.DataFrame(signin_valid_data)
    
    test8_path = os.path.join(output_dir, '签到表_完整.xlsx')
    with pd.ExcelWriter(test8_path, engine='xlsxwriter') as writer:
        df_signin_valid.to_excel(writer, index=False)
    print(f"[8] 生成: {test8_path} (完整签到表，用于测试匹配)")

    print()
    print("测试文件生成完成！")
    print(f"输出目录: {output_dir}")


if __name__ == '__main__':
    script_dir = os.path.dirname(os.path.abspath(__file__))
    output_dir = os.path.join(script_dir, 'test_cases')
    create_test_files(output_dir)
