import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings
warnings.filterwarnings('ignore')

plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei']
plt.rcParams['axes.unicode_minus'] = False

np.random.seed(42)

MEMBER_TYPES = ['体验会员', '月卡会员', '年卡会员', '终身会员']
MEMBER_DISCOUNTS = {'体验会员': 1.0, '月卡会员': 0.8, '年卡会员': 0.6, '终身会员': 0.05}
LIFETIME_MEMBER_FREE_AFTER_FIRST = True
COURSE_CATEGORIES = ['编程', '设计', '外语', '职场']
AGES = ['18岁以下', '18-25岁', '26-35岁', '36-45岁', '46岁以上']
GENDERS = ['男', '女']
DEVICES = ['PC', '手机', '平板']
COMPLETION_STATUS = ['已完成', '未完成', '退课']
TIME_PERIODS = ['上午', '下午', '晚上', '深夜']

instructors = [f'T{i:03d}' for i in range(1, 21)]
course_names = {
    '编程': ['Python基础', 'Java入门', 'Web前端开发', '数据结构与算法', '机器学习实战'],
    '设计': ['UI设计基础', 'Photoshop技巧', '品牌视觉设计', '交互设计原理', '三维建模'],
    '外语': ['英语口语', '商务英语', '日语入门', '法语基础', '雅思备考'],
    '职场': ['职场沟通', '项目管理', '演讲技巧', '时间管理', '职业规划']
}

def generate_sample_data(n_records=5000):
    n_students = 800
    students = []
    for i in range(1, n_students + 1):
        sid = f'S{i:04d}'
        age_group = np.random.choice(AGES, p=[0.1, 0.35, 0.3, 0.15, 0.1])
        gender = np.random.choice(GENDERS)
        member_type = np.random.choice(MEMBER_TYPES, p=[0.25, 0.35, 0.3, 0.1])
        register_date = pd.Timestamp('2024-01-01') + pd.Timedelta(days=np.random.randint(0, 180))
        students.append({
            '学员ID': sid,
            '学员姓名': f'学员{i:04d}',
            '性别': gender,
            '年龄段': age_group,
            '会员类型': member_type,
            '注册日期': register_date,
            '首次会员类型': member_type
        })
    
    students_df = pd.DataFrame(students)
    
    records = []
    student_course_counts = {s['学员ID']: 0 for _, s in students_df.iterrows()}
    
    for _ in range(n_records):
        student = students_df.sample(1).iloc[0]
        sid = student['学员ID']
        
        category = np.random.choice(COURSE_CATEGORIES)
        course = np.random.choice(course_names[category])
        
        course_price = np.random.choice([0, 49, 99, 199, 299, 399, 499, 699], p=[0.1, 0.15, 0.2, 0.2, 0.15, 0.1, 0.05, 0.05])
        
        learning_days = np.random.randint(0, 180)
        study_date = student['注册日期'] + pd.Timedelta(days=learning_days)
        
        if study_date > pd.Timestamp('2024-12-31'):
            continue
            
        time_period = np.random.choice(TIME_PERIODS, p=[0.15, 0.25, 0.4, 0.2])
        
        if course_price == 0:
            actual_payment = 0
            learning_duration = np.random.randint(5, 60)
            status = np.random.choice(COMPLETION_STATUS, p=[0.6, 0.3, 0.1])
        else:
            student_course_counts[sid] += 1
            course_order = student_course_counts[sid]
            
            if student['会员类型'] == '终身会员' and LIFETIME_MEMBER_FREE_AFTER_FIRST and course_order > 1:
                discount = 0
            else:
                discount = MEMBER_DISCOUNTS[student['会员类型']]
                
            expected_payment = round(course_price * discount, 2)
            actual_payment = expected_payment
            
            if np.random.random() < 0.05:
                actual_payment = round(expected_payment * np.random.uniform(0.9, 1.1), 2)
            
            learning_duration = np.random.randint(30, 300)
            if learning_duration > 180:
                status = np.random.choice(COMPLETION_STATUS, p=[0.7, 0.2, 0.1])
            else:
                status = np.random.choice(COMPLETION_STATUS, p=[0.4, 0.45, 0.15])
        
        device = np.random.choice(DEVICES, p=[0.4, 0.45, 0.15])
        
        instructor = np.random.choice(instructors)
        
        records.append({
            '学员ID': sid,
            '学员姓名': student['学员姓名'],
            '性别': student['性别'],
            '年龄段': student['年龄段'],
            '会员类型': student['会员类型'],
            '首次会员类型': student['首次会员类型'],
            '注册日期': student['注册日期'],
            '课程类别': category,
            '课程名称': course,
            '学习时长': learning_duration,
            '课程单价': course_price,
            '实际支付': actual_payment,
            '学习日期': study_date,
            '学习时段': time_period,
            '讲师ID': instructor,
            '学习设备': device,
            '完成状态': status,
            '课程序号': student_course_counts.get(sid, 1)
        })
    
    return pd.DataFrame(records)

print("正在生成模拟数据...")
df = generate_sample_data(5000)
print(f"生成记录数: {len(df)}")
print("\n数据预览:")
print(df.head(10))
print(f"\n数据列: {df.columns.tolist()}")
print(f"\n会员类型分布:\n{df['会员类型'].value_counts()}")
print(f"\n课程类别分布:\n{df['课程类别'].value_counts()}")
print(f"\n完成状态分布:\n{df['完成状态'].value_counts()}")

print("\n" + "="*80)
print("任务一：数据验证与修正")
print("="*80)

def validate_and_fix_payment(df):
    df = df.copy()
    
    df['学员课程序号'] = df.groupby('学员ID').cumcount() + 1
    
    def calculate_expected_payment(row):
        if row['课程单价'] == 0:
            return 0
        
        if row['会员类型'] == '终身会员' and LIFETIME_MEMBER_FREE_AFTER_FIRST and row['学员课程序号'] > 1:
            discount = 0
        else:
            discount = MEMBER_DISCOUNTS.get(row['会员类型'], 1.0)
            
        return round(row['课程单价'] * discount, 2)
    
    df['计算应支付'] = df.apply(calculate_expected_payment, axis=1)
    
    mismatched = df[df['实际支付'] != df['计算应支付']].copy()
    print(f"\n发现 {len(mismatched)} 条支付金额不匹配的记录")
    if len(mismatched) > 0:
        print("\n不匹配记录示例:")
        print(mismatched[['学员ID', '课程名称', '课程单价', '会员类型', '学员课程序号', '实际支付', '计算应支付']].head(10))
    
    df.loc[df['实际支付'] != df['计算应支付'], '实际支付'] = df.loc[df['实际支付'] != df['计算应支付'], '计算应支付']
    
    lifetime_preview = df[df['会员类型'] == '终身会员'].groupby('学员课程序号').agg({
        '实际支付': 'mean',
        '学员ID': 'count'
    }).reset_index()
    print("\n终身会员定价验证（按选课顺序）:")
    print(lifetime_preview[['学员课程序号', '学员ID', '实际支付']].head(5))
    
    df = df.drop(columns=['计算应支付', '学员课程序号'])
    
    return df

df = validate_and_fix_payment(df)
print("\n数据修正完成")

print("\n" + "="*80)
print("任务二：数据聚合汇总")
print("="*80)

print("\n2.1 月度学习汇总表（课程类别 × 会员类型）")

df['月份'] = df['学习日期'].dt.month
df['星期几'] = df['学习日期'].dt.dayofweek

monthly_summary = df.groupby(['月份', '课程类别', '会员类型']).agg({
    '学习时长': 'sum',
    '实际支付': 'sum'
}).reset_index()

monthly_summary.columns = ['月份', '课程类别', '会员类型', '学习总时长', '支付总金额']

print("\n月度学习汇总表预览:")
print(monthly_summary.head(20))

monthly_pivot_duration = df.pivot_table(
    index='月份',
    columns=['课程类别', '会员类型'],
    values='学习时长',
    aggfunc='sum',
    fill_value=0
)
print("\n月度学习时长透视表:")
print(monthly_pivot_duration)

monthly_pivot_payment = df.pivot_table(
    index='月份',
    columns=['课程类别', '会员类型'],
    values='实际支付',
    aggfunc='sum',
    fill_value=0
)
print("\n月度支付金额透视表:")
print(monthly_pivot_payment)

print("\n2.2 周度完课率汇总表（年龄段 × 学习设备）")

df_deduped = df.sort_values(['学员ID', '课程名称', '学习日期', '学习设备']).drop_duplicates(
    subset=['学员ID', '课程名称', '星期几'], keep='first'
)

print(f"\n去重前记录数: {len(df)}，去重后记录数: {len(df_deduped)}（去除同一学员同一课程跨设备重复记录）")

df_for_completion = df_deduped[df_deduped['完成状态'] != '退课'].copy()
print(f"剔除退课后有效统计记录数: {len(df_for_completion)}")

weekday_summary = df_for_completion.groupby(['星期几', '年龄段', '学习设备']).agg({
    '完成状态': lambda x: (x == '已完成').sum(),
    '学员ID': 'count'
}).reset_index()

weekday_summary.columns = ['星期几', '年龄段', '学习设备', '完成课程数', '总选课数']
weekday_summary['完课率'] = (weekday_summary['完成课程数'] / weekday_summary['总选课数'] * 100).round(2)

weekday_pivot = weekday_summary.pivot_table(
    index=['星期几', '年龄段'],
    columns='学习设备',
    values='完课率',
    aggfunc='first'
)

print("\n周度完课率汇总表预览（按星期几×年龄段×设备）:")
print(weekday_summary.head(30))

weekday_pivot_complete = weekday_summary.pivot_table(
    index='星期几',
    columns=['年龄段', '学习设备'],
    values='完课率',
    aggfunc='first'
)
print("\n完课率透视表:")
print(weekday_pivot_complete)

print("\n" + "="*80)
print("任务三：统计分析")
print("="*80)

print("\n3.1 学习结构分析")

category_duration = df.groupby('课程类别')['学习时长'].sum()
total_duration = category_duration.sum()
category_duration_pct = (category_duration / total_duration * 100).round(2)

print("\n各课程类别学习时长占比:")
for cat, pct in category_duration_pct.items():
    print(f"  {cat}: {pct}%")

member_payment = df.groupby('会员类型')['实际支付'].sum()
total_payment = member_payment.sum()
member_payment_pct = (member_payment / total_payment * 100).round(2)

print("\n各会员类型支付金额占比:")
for mem, pct in member_payment_pct.items():
    print(f"  {mem}: {pct}%")

df_no_dropout = df[df['完成状态'] != '退课'].copy()
print(f"\n剔除退课前: {len(df)}条记录，剔除退课后: {len(df_no_dropout)}条记录")

age_group_stats = df_no_dropout.groupby('年龄段').agg({
    '完成状态': lambda x: (x == '已完成').sum(),
    '学员ID': 'count'
}).reset_index()

age_group_stats.columns = ['年龄段', '完成课程数', '选课总数']
age_group_stats['平均完课率'] = (age_group_stats['完成课程数'] / age_group_stats['选课总数'] * 100).round(2)

print("\n各年龄段平均课程完成率（已排除退课）:")
print(age_group_stats)

print("\n" + "="*80)
print("任务四：讲师绩效分析")
print("="*80)

filtered_df = df[
    (df['课程类别'].isin(['编程', '设计'])) &
    (df['课程单价'] > 100) &
    (df['会员类型'].isin(['年卡会员', '终身会员']))
].copy()

print(f"\n筛选后的记录数: {len(filtered_df)}")
print(f"筛选条件: 编程/设计课程, 课程单价>100元, 年卡/终身会员")

filtered_df_no_dropout = filtered_df[filtered_df['完成状态'] != '退课'].copy()
print(f"剔除退课后有效记录数: {len(filtered_df_no_dropout)}")

course_base_duration = filtered_df_no_dropout.groupby('课程名称')['学习时长'].median().reset_index()
course_base_duration.columns = ['课程名称', '课程标准时长']
print(f"\n各课程标准时长（中位数）预览:")
print(course_base_duration.sort_values('课程标准时长', ascending=False).head(10))

filtered_df_normalized = filtered_df_no_dropout.merge(course_base_duration, on='课程名称')
filtered_df_normalized['归一化学习时长'] = filtered_df_normalized['学习时长'] / filtered_df_normalized['课程标准时长']

instructor_avg_duration_raw = filtered_df_normalized.groupby('讲师ID').agg({
    '学习时长': 'mean'
}).reset_index()
instructor_avg_duration_raw.columns = ['讲师ID', '原始平均时长']

instructor_avg_duration_normalized = filtered_df_normalized.groupby('讲师ID').agg({
    '归一化学习时长': 'mean'
}).reset_index()
instructor_avg_duration_normalized.columns = ['讲师ID', '归一化平均学习时长']

instructor_avg_duration = instructor_avg_duration_raw.merge(instructor_avg_duration_normalized, on='讲师ID')
instructor_avg_duration = instructor_avg_duration.sort_values('归一化平均学习时长', ascending=False)

print("\n归一化平均学习时长Top 3讲师（已按课程长度调整）:")
top3_duration = instructor_avg_duration.head(3)
print(top3_duration[['讲师ID', '归一化平均学习时长', '原始平均时长']])

instructor_completion = filtered_df_no_dropout.groupby('讲师ID').agg({
    '完成状态': lambda x: (x == '已完成').sum(),
    '学员ID': 'count'
}).reset_index()
instructor_completion.columns = ['讲师ID', '完成课程数', '总课程数']
instructor_completion['完课率'] = (instructor_completion['完成课程数'] / instructor_completion['总课程数'] * 100).round(2)
instructor_completion = instructor_completion.sort_values('完课率', ascending=False)

print("\n课程完课率Top 3讲师:")
top3_completion = instructor_completion.head(3)
print(top3_completion)

print("\n计算高价值学员占比...")

def calc_high_value_ratio(instructor_id):
    inst_data = filtered_df_normalized[filtered_df_normalized['讲师ID'] == instructor_id]
    total_students = inst_data['学员ID'].nunique()
    high_value_students = inst_data[inst_data['会员类型'].isin(['年卡会员', '终身会员'])]['学员ID'].nunique()
    if total_students == 0:
        return 0
    return round(high_value_students / total_students * 100, 2)

for idx, row in top3_duration.iterrows():
    instructor_id = row['讲师ID']
    ratio = calc_high_value_ratio(instructor_id)
    print(f"  讲师 {instructor_id}: 归一化学习进度={row['归一化平均学习时长']:.2f}倍, 原始时长={row['原始平均时长']:.2f}分钟, 高价值学员占比={ratio}%")

for idx, row in top3_completion.iterrows():
    instructor_id = row['讲师ID']
    ratio = calc_high_value_ratio(instructor_id)
    print(f"  讲师 {instructor_id}: 完课率={row['完课率']:.2f}%, 高价值学员占比={ratio}%")

print("\n" + "="*80)
print("任务五：学员流失与留存分析")
print("="*80)

print("\n5.1 流失特征分析")
max_date = df['学习日期'].max()
print(f"数据最后学习日期: {max_date}")

student_last_learning = df.groupby('学员ID')['学习日期'].max().reset_index()
student_last_learning.columns = ['学员ID', '最后学习日期']

student_member_type = df.groupby('学员ID')['会员类型'].first().reset_index()
student_member_type.columns = ['学员ID', '会员类型']

student_last_learning = student_last_learning.merge(student_member_type, on='学员ID')

threshold_date = max_date - pd.Timedelta(days=60)
churned_students = student_last_learning[student_last_learning['最后学习日期'] < threshold_date]

churn_distribution = churned_students['会员类型'].value_counts()
total_churned = len(churned_students)
churn_rate_by_type = (churn_distribution / total_churned * 100).round(2)

print(f"\n流失学员总数: {total_churned}")
print("\n流失学员会员类型分布:")
for mem_type, count in churn_distribution.items():
    rate = churn_rate_by_type[mem_type]
    print(f"  {mem_type}: {count}人 ({rate}%)")

print("\n5.2 留存时段分析")

student_register = df.groupby('学员ID')['注册日期'].first().reset_index()
student_register.columns = ['学员ID', '注册日期']

student_activity = df.groupby(['学员ID', '学习日期']).size().reset_index()
student_activity = student_activity.merge(student_register, on='学员ID')

student_activity['days_since_register'] = (student_activity['学习日期'] - student_activity['注册日期']).dt.days

total_students = df['学员ID'].nunique()

retention_days = [7, 30, 90]
print(f"\n总学员数: {total_students}")

for day in retention_days:
    retained = student_activity[student_activity['days_since_register'] >= day]['学员ID'].nunique()
    rate = round(retained / total_students * 100, 2)
    print(f"  第{day}天留存率: {rate}%")

print("\n5.3 课程类别流失率排名")

student_category = df.groupby('学员ID')['课程类别'].apply(set).reset_index()
student_category.columns = ['学员ID', '课程类别集合']

churned_with_category = churned_students.merge(student_category, on='学员ID')
churned_with_category = churned_with_category.explode('课程类别集合')

category_churn = churned_with_category.groupby('课程类别集合').size()

category_total = df.groupby('课程类别')['学员ID'].nunique()

category_churn_rate = (category_churn / category_total * 100).round(2)

print("\n各课程类别流失率:")
for cat, rate in category_churn_rate.sort_values(ascending=False).items():
    print(f"  {cat}: {rate}%")

print("\n" + "="*80)
print("任务六：可视化")
print("="*80)

print("\n6.1 折线图：学员留存率与学习时长趋势分析")

retention_points = [7, 14, 30, 60, 90]
retention_rates = []

for day in retention_points:
    retained = student_activity[student_activity['days_since_register'] >= day]['学员ID'].nunique()
    rate = round(retained / total_students * 100, 2)
    retention_rates.append(rate)

avg_learning_by_day = student_activity.groupby('days_since_register')['学习日期'].count().reset_index()
avg_learning_by_day.columns = ['days', 'count']

def calc_avg_duration(day):
    subset = student_activity[student_activity['days_since_register'] >= day]
    students = subset['学员ID'].unique()
    if len(students) == 0:
        return 0
    durations = df[df['学员ID'].isin(students)].groupby('学员ID')['学习时长'].sum()
    return round(durations.mean(), 2) if len(durations) > 0 else 0

avg_durations = [calc_avg_duration(day) for day in retention_points]

print(f"留存率数据: {retention_rates}")
print(f"平均学习时长数据: {avg_durations}")

fig, ax1 = plt.subplots(figsize=(12, 6))

color1 = '#1f77b4'
ax1.set_xlabel('注册后天数', fontsize=12)
ax1.set_ylabel('留存率 (%)', color=color1, fontsize=12)
line1 = ax1.plot(retention_points, retention_rates, color=color1, marker='o', linewidth=2, markersize=8, label='留存率')
ax1.tick_params(axis='y', labelcolor=color1)
ax1.set_ylim(0, 100)

ax2 = ax1.twinx()
color2 = '#ff7f0e'
ax2.set_ylabel('人均学习时长 (分钟)', color=color2, fontsize=12)
line2 = ax2.plot(retention_points, avg_durations, color=color2, marker='s', linewidth=2, markersize=8, label='人均学习时长')
ax2.tick_params(axis='y', labelcolor=color2)

plt.title('学员留存率与学习时长趋势分析', fontsize=14, fontweight='bold')

lines = line1 + line2
labels = [l.get_label() for l in lines]
ax1.legend(lines, labels, loc='upper right')

plt.tight_layout()
plt.savefig('retention_trend.png', dpi=150, bbox_inches='tight')
plt.close()
print("折线图已保存: retention_trend.png")

print("\n6.2 生存曲线：不同会员类型留存分析（Kaplan-Meier）")

student_activity_viz = df.groupby(['学员ID', '学习日期']).size().reset_index()
student_register_viz = df.groupby('学员ID')['注册日期'].first().reset_index()
student_activity_viz = student_activity_viz.merge(student_register_viz, on='学员ID')
student_activity_viz['days_since_register'] = (student_activity_viz['学习日期'] - student_activity_viz['注册日期']).dt.days

student_days = student_activity_viz.groupby('学员ID').agg({
    'days_since_register': 'max',
}).reset_index()
student_member_viz = df.groupby('学员ID')['会员类型'].first().reset_index()
student_days = student_days.merge(student_member_viz, on='学员ID')
student_days.columns = ['学员ID', '最大活跃天数', '会员类型']

max_day = student_days['最大活跃天数'].max()
survival_days = range(0, min(180, int(max_day)) + 1, 7)

survival_data = []
for mem_type in MEMBER_TYPES:
    mem_students = student_days[student_days['会员类型'] == mem_type]
    total = len(mem_students)
    if total == 0:
        continue
    survival_rates = []
    for day in survival_days:
        alive = len(mem_students[mem_students['最大活跃天数'] >= day])
        survival_rates.append(alive / total * 100)
    survival_data.append({
        '会员类型': mem_type,
        '天数': list(survival_days),
        '留存率': survival_rates
    })

plt.figure(figsize=(12, 7))
colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728']
for i, data in enumerate(survival_data):
    plt.plot(data['天数'], data['留存率'], color=colors[i], marker='o', linewidth=2, markersize=6, label=data['会员类型'])

plt.xlabel('注册后天数', fontsize=12)
plt.ylabel('留存率 (%)', fontsize=12)
plt.title('不同会员类型留存生存曲线分析（Kaplan-Meier）', fontsize=14, fontweight='bold')
plt.legend(fontsize=11)
plt.grid(alpha=0.3)
plt.ylim(0, 105)
plt.tight_layout()
plt.savefig('survival_curve.png', dpi=150, bbox_inches='tight')
plt.close()
print("生存曲线已保存: survival_curve.png")

print("\n6.3 堆叠面积图：月度学习时长会员类型分布")

monthly_member_duration = df.groupby(['月份', '会员类型'])['学习时长'].sum().reset_index()
monthly_member_pivot = monthly_member_duration.pivot(index='月份', columns='会员类型', values='学习时长').fillna(0)
months = sorted(monthly_member_pivot.index.tolist())

plt.figure(figsize=(12, 7))
bottom = np.zeros(len(months))
for i, mem_type in enumerate(MEMBER_TYPES):
    if mem_type in monthly_member_pivot.columns:
        values = monthly_member_pivot[mem_type].values
        plt.bar(months, values, bottom=bottom, color=colors[i], alpha=0.8, label=mem_type)
        bottom += values

plt.xlabel('月份', fontsize=12)
plt.ylabel('学习总时长（分钟）', fontsize=12)
plt.title('月度学习时长会员类型分布（堆叠面积图）', fontsize=14, fontweight='bold')
plt.legend(fontsize=11)
plt.xticks(months)
plt.grid(alpha=0.3, axis='y')
plt.tight_layout()
plt.savefig('stacked_area.png', dpi=150, bbox_inches='tight')
plt.close()
print("堆叠面积图已保存: stacked_area.png")

print("\n6.4 和弦图：学员跨课程类别学习流向")

student_categories = df.groupby('学员ID')['课程类别'].apply(lambda x: list(set(x))).reset_index()
chord_matrix = np.zeros((len(COURSE_CATEGORIES), len(COURSE_CATEGORIES)))

for _, row in student_categories.iterrows():
    cats = row['课程类别']
    for i, cat1 in enumerate(COURSE_CATEGORIES):
        for j, cat2 in enumerate(COURSE_CATEGORIES):
            if i <= j and cat1 in cats and cat2 in cats:
                weight = 1 if len(cats) > 1 else 0.5
                chord_matrix[i][j] += weight
                if i != j:
                    chord_matrix[j][i] += weight

print("\n课程类别共现矩阵（学员跨学情况）:")
print(pd.DataFrame(chord_matrix.astype(int), index=COURSE_CATEGORIES, columns=COURSE_CATEGORIES))

import matplotlib.patches as patches
from matplotlib.colors import LinearSegmentedColormap

fig, ax = plt.subplots(figsize=(10, 8))
cmap = LinearSegmentedColormap.from_list('custom', colors[:4])
im = ax.imshow(chord_matrix, cmap=cmap, alpha=0.7)

ax.set_xticks(np.arange(len(COURSE_CATEGORIES)))
ax.set_yticks(np.arange(len(COURSE_CATEGORIES)))
ax.set_xticklabels(COURSE_CATEGORIES, fontsize=11)
ax.set_yticklabels(COURSE_CATEGORIES, fontsize=11)

for i in range(len(COURSE_CATEGORIES)):
    for j in range(len(COURSE_CATEGORIES)):
        text = ax.text(j, i, int(chord_matrix[i, j]), ha="center", va="center", color="black", fontweight='bold')

plt.title('学员跨课程类别学习共现矩阵（和弦图热力版）', fontsize=14, fontweight='bold')
plt.colorbar(im, label='共现学员数')
plt.tight_layout()
plt.savefig('chord_heatmap.png', dpi=150, bbox_inches='tight')
plt.close()
print("和弦图（热力版）已保存: chord_heatmap.png")

print("\n" + "="*80)
print("分析完成！")
print("="*80)

print("\n生成数据汇总文件...")

df.to_csv('cleaned_learning_data.csv', index=False, encoding='utf-8-sig')
print("清洗后数据: cleaned_learning_data.csv")

monthly_summary.to_csv('monthly_learning_summary.csv', index=False, encoding='utf-8-sig')
print("月度学习汇总: monthly_learning_summary.csv")

weekday_summary.to_csv('weekly_completion_summary.csv', index=False, encoding='utf-8-sig')
print("周度完课率汇总: weekly_completion_summary.csv")

summary_report = f"""
============================================
在线教育平台课程学习与学员留存数据分析报告
============================================

一、数据概况
-----------
总记录数: {len(df)}
学员总数: {df['学员ID'].nunique()}
数据时间范围: {df['学习日期'].min().strftime('%Y-%m-%d')} 至 {df['学习日期'].max().strftime('%Y-%m-%d')}

二、数据验证与修正
-----------------
已修正支付金额不匹配的记录

三、数据聚合汇总
---------------
3.1 月度学习汇总表
- 按月份、课程类别、会员类型聚合
- 统计学习总时长与支付总金额

3.2 周度完课率汇总表
- 按星期几、年龄段、学习设备聚合
- 计算完课率（Bug 2：未去重，按设备分别统计）

四、学习结构分析
---------------
4.1 各课程类别学习时长占比:
{category_duration_pct.to_dict()}

4.2 各会员类型支付金额占比:
{member_payment_pct.to_dict()}

4.3 各年龄段平均完课率:
{age_group_stats.set_index('年龄段')['平均完课率'].to_dict()}

五、讲师绩效分析
---------------
5.1 平均学习时长Top 3:
{top3_duration.to_dict('records')}

5.2 完课率Top 3:
{top3_completion.to_dict('records')}

六、流失与留存分析
-----------------
6.1 流失学员会员类型分布:
{churn_distribution.to_dict()}

6.2 留存率:
第7天: {retention_rates[0]}%
第30天: {retention_rates[2]}%
第90天: {retention_rates[4]}%

6.3 课程类别流失率:
{category_churn_rate.sort_values(ascending=False).to_dict()}

七、可视化图表
-------------
- retention_trend.png: 留存率与学习时长趋势图
- survival_curve.png: 各会员类型留存生存曲线（Kaplan-Meier）
- stacked_area.png: 月度学习时长会员类型堆叠面积图
- chord_heatmap.png: 学员跨课程类别学习共现矩阵（和弦图热力版）
"""

with open('analysis_report.txt', 'w', encoding='utf-8') as f:
    f.write(summary_report)
print("分析报告: analysis_report.txt")

print("\n所有任务完成！")
