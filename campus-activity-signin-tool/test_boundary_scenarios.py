import pandas as pd
import os
import sys

script_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, script_dir)

from excel_reader import ExcelReader
from data_cleaner import DataCleaner
from matcher import Matcher

print("=" * 70)
print("                 边界场景测试")
print("=" * 70)

excel_reader = ExcelReader()
data_cleaner = DataCleaner()
matcher = Matcher()

test_output_dir = os.path.join(script_dir, 'test_boundary')
if not os.path.exists(test_output_dir):
    os.makedirs(test_output_dir)

print("\n[测试1] 学号为空，但姓名匹配")
print("-" * 70)

signup_data = [
    {'姓名': '测试学生A', '学号': '', '学院': '计算机学院', '班级': '2022计科1班', '手机号': '13800000001', '活动名称': '边界测试活动', '报名时间': '2024-01-01 10:00:00'},
    {'姓名': '测试学生B', '学号': '2022999002', '学院': '电子信息学院', '班级': '2022电信1班', '手机号': '13800000002', '活动名称': '边界测试活动', '报名时间': '2024-01-01 11:00:00'},
    {'姓名': '测试学生C', '学号': '', '学院': '经济管理学院', '班级': '2022金融1班', '手机号': '13800000003', '活动名称': '边界测试活动', '报名时间': '2024-01-01 12:00:00'},
]

signup_df = pd.DataFrame(signup_data)
signup_path = os.path.join(test_output_dir, 'test1_signup.xlsx')
with pd.ExcelWriter(signup_path, engine='xlsxwriter') as writer:
    signup_df.to_excel(writer, index=False)
print(f"报名表已创建: {len(signup_df)} 条记录")
print("  - 测试学生A: 学号为空")
print("  - 测试学生B: 学号正常 (2022999002)")
print("  - 测试学生C: 学号为空")

signin_data = [
    {'姓名': '测试学生A', '学号': '', '签到时间': '2024-01-02 19:00:00', '是否签到': '是'},
    {'姓名': '测试学生B', '学号': '2022999002', '签到时间': '2024-01-02 19:05:00', '是否签到': '是'},
]

signin_df = pd.DataFrame(signin_data)
signin_path = os.path.join(test_output_dir, 'test1_signin.xlsx')
with pd.ExcelWriter(signin_path, engine='xlsxwriter') as writer:
    signin_df.to_excel(writer, index=False)
print(f"\n签到表已创建: {len(signin_df)} 条记录")
print("  - 测试学生A: 学号为空，但在签到表中")
print("  - 测试学生B: 学号正常，在签到表中")
print("  - 测试学生C: 不在签到表中")

print("\n开始处理...")

cleaned_df, duplicates_df, incomplete_df = data_cleaner.clean_signup_data(signup_df)
print(f"\n清洗后: {len(cleaned_df)} 条有效记录")

match_result = matcher.match_signup_and_signin(cleaned_df, signin_df)
match_stats = matcher.get_match_statistics(match_result)

print(f"\n匹配结果:")
print(f"  总报名人数: {match_stats['总报名人数']}")
print(f"  已签到人数: {match_stats['已签到人数']}")
print(f"  未签到人数: {match_stats['未签到人数']}")
print(f"  学号匹配签到人数: {match_stats['学号匹配签到人数']}")
print(f"  姓名匹配签到人数: {match_stats['姓名匹配签到人数']}")

print(f"\n详细匹配信息:")
for detail in match_result.match_details:
    print(f"  - {detail['姓名']}: {detail['是否签到']}, 匹配方式: {detail['匹配方式']}")

test_student_a_signed = False
for detail in match_result.match_details:
    if detail['姓名'] == '测试学生A':
        test_student_a_signed = (detail['是否签到'] == '已签到')
        test_student_a_match = detail['匹配方式']
        break

print(f"\n[关键验证] 测试学生A (学号为空):")
print(f"  是否已签到: {'是' if test_student_a_signed else '否'}")
print(f"  匹配方式: {test_student_a_match}")

if test_student_a_signed and test_student_a_match == '姓名匹配':
    print("  结果: [PASS] 学号为空时成功通过姓名匹配")
else:
    print(f"  结果: [FAIL] 预期: 已签到+姓名匹配, 实际: {'已签到' if test_student_a_signed else '未签到'}+{test_student_a_match}")

print("\n" + "=" * 70)
print("[测试2] 同一个人(相同学号)报两个不同活动，不应被判定为重复")
print("-" * 70)

signup_data2 = [
    {'姓名': '张三', '学号': '2022888001', '学院': '计算机学院', '班级': '2022计科1班', '手机号': '13800000010', '活动名称': '活动一', '报名时间': '2024-01-01 10:00:00'},
    {'姓名': '张三', '学号': '2022888001', '学院': '计算机学院', '班级': '2022计科1班', '手机号': '13800000010', '活动名称': '活动二', '报名时间': '2024-01-02 10:00:00'},
    {'姓名': '李四', '学号': '2022888002', '学院': '电子信息学院', '班级': '2022电信1班', '手机号': '13800000011', '活动名称': '活动一', '报名时间': '2024-01-01 11:00:00'},
]

signup_df2 = pd.DataFrame(signup_data2)
signup_path2 = os.path.join(test_output_dir, 'test2_signup.xlsx')
with pd.ExcelWriter(signup_path2, engine='xlsxwriter') as writer:
    signup_df2.to_excel(writer, index=False)

print(f"\n报名表数据:")
for idx, row in signup_df2.iterrows():
    print(f"  - {row['姓名']} (学号: {row['学号']}), 活动: {row['活动名称']}")

print(f"\n原始报名记录数: {len(signup_df2)}")
print("预期: 没有重复（因为是不同活动）, 清洗后应该仍是 3 条")

cleaned_df2, duplicates_df2, incomplete_df2 = data_cleaner.clean_signup_data(signup_df2)

print(f"\n清洗结果:")
print(f"  有效报名记录: {len(cleaned_df2)} 条")
print(f"  检测到的重复: {len(duplicates_df2)} 条")
print(f"  信息不完整: {len(incomplete_df2)} 条")

if len(cleaned_df2) == 3 and len(duplicates_df2) == 0:
    print("\n结果: [PASS] 同一个人报不同活动没有被误判为重复")
else:
    print(f"\n结果: [FAIL] 预期: 3条有效+0条重复, 实际: {len(cleaned_df2)}条有效+{len(duplicates_df2)}条重复")

print("\n清洗后的报名记录（按活动查看）:")
if not cleaned_df2.empty:
    for activity in sorted(cleaned_df2['活动名称'].unique()):
        subset = cleaned_df2[cleaned_df2['活动名称'] == activity]
        print(f"\n  活动 '{activity}':")
        for idx, row in subset.iterrows():
            print(f"    - {row['姓名']} (学号: {row['学号']})")

print("\n" + "=" * 70)
print("[测试3] 同一个人(相同学号)报同一个活动两次，应该被去重")
print("-" * 70)

signup_data3 = [
    {'姓名': '王五', '学号': '2022777001', '学院': '外国语学院', '班级': '2022英语1班', '手机号': '13800000020', '活动名称': '重复测试活动', '报名时间': '2024-01-01 10:00:00'},
    {'姓名': '王五', '学号': '2022777001', '学院': '外国语学院', '班级': '2022英语1班', '手机号': '13800000020', '活动名称': '重复测试活动', '报名时间': '2024-01-02 10:00:00'},
    {'姓名': '赵六', '学号': '2022777002', '学院': '机械学院', '班级': '2022机械1班', '手机号': '13800000021', '活动名称': '重复测试活动', '报名时间': '2024-01-01 11:00:00'},
]

signup_df3 = pd.DataFrame(signup_data3)

print(f"\n报名表数据:")
for idx, row in signup_df3.iterrows():
    print(f"  - {row['姓名']} (学号: {row['学号']}), 活动: {row['活动名称']}")

print(f"\n原始报名记录数: {len(signup_df3)}")
print("预期: 王五重复报名应该被去重，清洗后应该是 2 条有效, 1 条重复")

cleaned_df3, duplicates_df3, incomplete_df3 = data_cleaner.clean_signup_data(signup_df3)

print(f"\n清洗结果:")
print(f"  有效报名记录: {len(cleaned_df3)} 条")
print(f"  检测到的重复: {len(duplicates_df3)} 条")
print(f"  信息不完整: {len(incomplete_df3)} 条")

if len(cleaned_df3) == 2 and len(duplicates_df3) == 1:
    print("\n结果: [PASS] 同一个人报同一个活动被正确去重")
else:
    print(f"\n结果: [FAIL] 预期: 2条有效+1条重复, 实际: {len(cleaned_df3)}条有效+{len(duplicates_df3)}条重复")

print("\n" + "=" * 70)
print("                      边界测试完成")
print("=" * 70)
