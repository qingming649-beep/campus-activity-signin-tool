import pandas as pd
import os

print("=" * 70)
print("            修改后导出报告验证")
print("=" * 70)

script_dir = os.path.dirname(os.path.abspath(__file__))
output_dir = os.path.join(script_dir, 'output')

excel_files = []
for f in os.listdir(output_dir):
    if f.endswith('.xlsx') and f.startswith('活动签到统计报告'):
        excel_files.append(os.path.join(output_dir, f))

excel_files.sort(key=lambda x: os.path.getmtime(x), reverse=True)
latest_report = excel_files[0] if excel_files else None

if latest_report:
    print(f"\n报告文件: {os.path.basename(latest_report)}")
    
    xl = pd.ExcelFile(latest_report)
    
    print(f"\n【Sheet 列表及行数】")
    print("-" * 70)
    
    sheet_row_counts = {}
    for sheet_name in xl.sheet_names:
        df = pd.read_excel(latest_report, sheet_name=sheet_name, engine='openpyxl')
        sheet_row_counts[sheet_name] = len(df)
        print(f"  - {sheet_name}: {len(df)} 行")
    
    print(f"\n【关键 Sheet 详细验证】")
    print("-" * 70)
    
    print(f"\n1. 已签到名单")
    signed_df = pd.read_excel(latest_report, sheet_name='已签到名单', engine='openpyxl')
    print(f"   行数: {len(signed_df)}")
    
    if '匹配方式' in signed_df.columns:
        print(f"\n   匹配方式分布:")
        match_counts = signed_df['匹配方式'].value_counts(dropna=False)
        for method, count in match_counts.items():
            print(f"     - {method}: {count} 人")
        
        id_match_count = len(signed_df[signed_df['匹配方式'] == '学号匹配']) if '匹配方式' in signed_df.columns else 0
        name_match_count = len(signed_df[signed_df['匹配方式'] == '姓名匹配']) if '匹配方式' in signed_df.columns else 0
        print(f"\n   学号匹配: {id_match_count} 人, 姓名匹配: {name_match_count} 人")
        if name_match_count > 0:
            print(f"   ✅ 验证: 存在姓名匹配的记录（学号为空时的姓名匹配生效）")
        else:
            print(f"   说明: 本次数据中没有需要姓名匹配的记录")
    
    print(f"\n2. 未签到名单")
    not_signed_df = pd.read_excel(latest_report, sheet_name='未签到名单', engine='openpyxl')
    print(f"   行数: {len(not_signed_df)}")
    
    if len(not_signed_df) > 0:
        print(f"\n   未签到人员示例（前5条）:")
        cols_to_show = ['姓名', '学号', '学院'] if all(c in not_signed_df.columns for c in ['姓名', '学号', '学院']) else not_signed_df.columns[:3].tolist()
        print(not_signed_df[cols_to_show].head().to_string(index=False))
    
    print(f"\n3. 重复报名名单")
    dup_df = pd.read_excel(latest_report, sheet_name='重复报名', engine='openpyxl')
    print(f"   行数: {len(dup_df)}")
    
    print(f"\n4. 信息异常名单")
    invalid_df = pd.read_excel(latest_report, sheet_name='信息异常', engine='openpyxl')
    print(f"   行数: {len(invalid_df)}")
    if len(invalid_df) == 0:
        print(f"   ✅ 验证: 信息异常名单为空（学号为空不再被当作异常）")
    
    print(f"\n5. 学院统计")
    college_df = pd.read_excel(latest_report, sheet_name='学院统计', engine='openpyxl')
    print(f"   行数: {len(college_df)}")
    if len(college_df) > 0:
        print(f"\n   内容:")
        print(college_df.to_string(index=False))
        
        total_signup = college_df['报名人数'].sum()
        total_signed = college_df['签到人数'].sum()
        print(f"\n   各学院报名人数汇总: {total_signup}")
        print(f"   各学院签到人数汇总: {total_signed}")
        
        cleaned_df = pd.read_excel(latest_report, sheet_name='清洗后报名名单', engine='openpyxl')
        signed_in_df = pd.read_excel(latest_report, sheet_name='已签到名单', engine='openpyxl')
        print(f"\n   清洗后报名名单人数: {len(cleaned_df)}")
        print(f"   已签到名单人数: {len(signed_in_df)}")
        
        if total_signup == len(cleaned_df) and total_signed == len(signed_in_df):
            print(f"   ✅ 验证: 学院统计与名单数量一致")
        else:
            print(f"   ⚠️  注意: 学院统计汇总与名单数量可能有差异")
    
    print(f"\n6. 班级统计")
    class_df = pd.read_excel(latest_report, sheet_name='班级统计', engine='openpyxl')
    print(f"   行数: {len(class_df)}")
    
    print(f"\n【汇总验证】")
    print("-" * 70)
    
    print(f"\n数量核对:")
    print(f"  原始报名: 63 条")
    print(f"  清洗后报名: {len(cleaned_df)} 条")
    print(f"  检测到重复: {len(dup_df)} 条")
    print(f"  信息异常: {len(invalid_df)} 条")
    print(f"  已签到: {len(signed_df)} 人")
    print(f"  未签到: {len(not_signed_df)} 人")
    
    print(f"\n数学验证:")
    print(f"  原始63 - 重复{len(dup_df)} - 异常{len(invalid_df)} = 有效{63 - len(dup_df) - len(invalid_df)}")
    print(f"  清洗后报名: {len(cleaned_df)}")
    
    if (len(signed_df) + len(not_signed_df) == len(cleaned_df)):
        print(f"\n✅ 已签到 + 未签到 = 清洗后报名人数（完全覆盖）")
    else:
        print(f"\n⚠️  已签到 + 未签到 != 清洗后报名人数")
    
    print("\n" + "=" * 70)
    print("                    验证完成")
    print("=" * 70)

else:
    print("\n❌ 没有找到导出的报告文件！")
