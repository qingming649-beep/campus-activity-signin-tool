import pandas as pd
import os
from datetime import datetime

print("=" * 70)
print("                  结果质量验证报告")
print("=" * 70)

script_dir = os.path.dirname(os.path.abspath(__file__))
sample_data_dir = os.path.join(script_dir, 'sample_data')
signup_folder = os.path.join(sample_data_dir, '报名表')
signin_file = os.path.join(sample_data_dir, '签到表.xlsx')

print("\n[Part 1] 原始数据检查")
print("-" * 70)

all_signup_files = []
for f in os.listdir(signup_folder):
    if f.endswith('.xlsx') and not f.startswith('~$'):
        all_signup_files.append(os.path.join(signup_folder, f))

print(f"\n报名表文件数: {len(all_signup_files)}")

total_signup_rows = 0
combined_signup_df = pd.DataFrame()
for f in all_signup_files:
    df = pd.read_excel(f, engine='openpyxl')
    print(f"  - {os.path.basename(f)}: {len(df)} 行")
    total_signup_rows += len(df)
    combined_signup_df = pd.concat([combined_signup_df, df], ignore_index=True)

print(f"\n原始报名总记录数: {total_signup_rows}")

signin_df = pd.read_excel(signin_file, engine='openpyxl')
print(f"签到表记录数: {len(signin_df)}")
if '是否签到' in signin_df.columns:
    print(f"签到表'是否签到'分布:")
    print(signin_df['是否签到'].value_counts(dropna=False))

output_dir = os.path.join(script_dir, 'output')

excel_files = []
for f in os.listdir(output_dir):
    if f.endswith('.xlsx') and f.startswith('活动签到统计报告'):
        excel_files.append(os.path.join(output_dir, f))

excel_files.sort(key=lambda x: os.path.getmtime(x), reverse=True)
latest_report = excel_files[0] if excel_files else None

print("\n[Part 2] 导出报告结构")
print("-" * 70)

if latest_report:
    print(f"\n最新报告: {os.path.basename(latest_report)}")
    
    xl = pd.ExcelFile(latest_report)
    print(f"\n报告包含的 Sheet (名称: 行数):")
    for sheet_name in xl.sheet_names:
        df = pd.read_excel(latest_report, sheet_name=sheet_name, engine='openpyxl')
        print(f"  - {sheet_name}: {len(df)} 行")
    
    print("\n[Part 3] 去重逻辑验证")
    print("-" * 70)
    
    duplicates_df = pd.read_excel(latest_report, sheet_name='重复报名', engine='openpyxl')
    cleaned_df = pd.read_excel(latest_report, sheet_name='清洗后报名名单', engine='openpyxl')
    
    print(f"\n原始报名: {total_signup_rows} 条")
    print(f"检测到重复: {len(duplicates_df)} 条")
    print(f"清洗后报名: {len(cleaned_df)} 条")
    print(f"数学验证: {total_signup_rows} - {len(duplicates_df)} = {total_signup_rows - len(duplicates_df)}")
    
    if total_signup_rows - len(duplicates_df) == len(cleaned_df):
        print("结果: [PASS] 数量匹配正确")
    else:
        print(f"结果: [FAIL] 预期 {total_signup_rows - len(duplicates_df)}，实际 {len(cleaned_df)}")
    
    print("\n验证: 清洗后按(学号+活动名称)是否还有重复?")
    if '学号' in cleaned_df.columns and '活动名称' in cleaned_df.columns:
        unique_groups = cleaned_df.groupby(['学号', '活动名称']).size()
        dup_after_clean = unique_groups[unique_groups > 1]
        if len(dup_after_clean) == 0:
            print("结果: [PASS] 清洗后无重复（按学号+活动名称）")
        else:
            print(f"结果: [FAIL] 还有 {len(dup_after_clean)} 组重复")
            print(dup_after_clean)
    
    print("\n[Part 4] 签到匹配验证")
    print("-" * 70)
    
    signed_df = pd.read_excel(latest_report, sheet_name='已签到名单', engine='openpyxl')
    not_signed_df = pd.read_excel(latest_report, sheet_name='未签到名单', engine='openpyxl')
    
    print(f"\n已签到: {len(signed_df)} 人")
    print(f"未签到: {len(not_signed_df)} 人")
    print(f"合计: {len(signed_df) + len(not_signed_df)} 人")
    print(f"清洗后报名总数: {len(cleaned_df)} 人")
    
    if len(signed_df) + len(not_signed_df) == len(cleaned_df):
        print("结果: [PASS] 所有报名者都已覆盖（已签+未签）")
    else:
        print(f"结果: [FAIL] 人数不匹配")
    
    print("\n[Part 5] 未签到名单逻辑抽查")
    print("-" * 70)
    
    def normalize_id(s):
        if pd.isna(s):
            return ''
        s = str(s).strip().replace(' ', '').replace('.', '')
        import re
        m = re.search(r'\d+', s)
        if m:
            return m.group()
        return s
    
    def normalize_name(s):
        if pd.isna(s):
            return ''
        return str(s).strip().replace(' ', '')
    
    signin_df['_norm_id'] = signin_df.get('学号', pd.Series([])).apply(normalize_id)
    signin_df['_norm_name'] = signin_df.get('姓名', pd.Series([])).apply(normalize_name)
    
    signed_ids_in_signin = set(signin_df[
        (signin_df['_norm_id'] != '') & 
        (signin_df.get('是否签到', '是') == '是')
    ]['_norm_id'])
    
    print(f"\n签到表中已签到的唯一学号数: {len(signed_ids_in_signin)}")
    
    if len(not_signed_df) > 0:
        print(f"\n抽查未签到名单中的人是否真的不在已签到列表中:")
        
        sample = not_signed_df.head(min(3, len(not_signed_df)))
        all_ok = True
        
        for idx, row in sample.iterrows():
            person_id = normalize_id(row.get('学号', ''))
            person_name = normalize_name(row.get('姓名', ''))
            
            in_signin = person_id in signed_ids_in_signin
            
            print(f"  姓名: {row.get('姓名', '?')}, 学号: {row.get('学号', '?')}")
            print(f"    学号是否在签到表(已签)中: {in_signin}")
            
            if in_signin:
                print(f"    [FAIL] 这个人应该已签到，但出现在未签到名单中")
                all_ok = False
            else:
                print(f"    [PASS] 这个人确实不在已签到列表中")
        
        if all_ok:
            print("\n结果: [PASS] 抽查的未签到人员逻辑正确")
        else:
            print("\n结果: [FAIL] 发现问题")
    
    print("\n[Part 6] 学院统计抽查")
    print("-" * 70)
    
    college_stats_df = pd.read_excel(latest_report, sheet_name='学院统计', engine='openpyxl')
    
    print(f"\n学院统计 ({len(college_stats_df)} 个学院):")
    print(college_stats_df.to_string(index=False))
    
    print("\n[Part 7] 签到率计算验证")
    print("-" * 70)
    
    if '学院' in college_stats_df.columns and '报名人数' in college_stats_df.columns and '签到人数' in college_stats_df.columns and '签到率' in college_stats_df.columns:
        print("\n按学院实际统计，验证签到率:")
        
        if '学院' in cleaned_df.columns and '学院' in signed_df.columns:
            actual_signup = cleaned_df.groupby('学院').size()
            actual_signed = signed_df.groupby('学院').size()
            
            all_match = True
            
            for idx, row in college_stats_df.iterrows():
                college = row['学院']
                report_signup = row['报名人数']
                report_signed = row['签到人数']
                report_rate_str = row['签到率']
                
                if '%' in str(report_rate_str):
                    report_rate = float(str(report_rate_str).replace('%', '').strip())
                else:
                    report_rate = float(report_rate_str)
                
                actual_signup_count = actual_signup.get(college, 0)
                actual_signed_count = actual_signed.get(college, 0)
                actual_rate = (actual_signed_count / actual_signup_count * 100) if actual_signup_count > 0 else 0
                
                match_signup = (report_signup == actual_signup_count)
                match_signed = (report_signed == actual_signed_count)
                match_rate = abs(report_rate - actual_rate) < 0.01
                
                status = "PASS" if (match_signup and match_signed and match_rate) else "FAIL"
                
                if status == "FAIL":
                    all_match = False
                
                print(f"\n学院: {college}")
                print(f"  报名人数: 报告={report_signup}, 实际统计={actual_signup_count} [{'OK' if match_signup else 'DIFF'}]")
                print(f"  签到人数: 报告={report_signed}, 实际统计={actual_signed_count} [{'OK' if match_signed else 'DIFF'}]")
                print(f"  签到率: 报告={report_rate_str}, 手动计算={actual_rate:.2f}% [{'OK' if match_rate else 'DIFF'}]")
            
            if all_match:
                print("\n结果: [PASS] 所有学院的统计和签到率都正确")
            else:
                print("\n结果: [FAIL] 部分学院统计有误")
    
    print("\n" + "=" * 70)
    print("                      验证完成")
    print("=" * 70)

else:
    print("\n没有找到导出的报告文件！请先运行一次主程序。")
