"""
知识库清洗工具 — 知识治理面试项目
输入：原始 CSV 数据
输出：清洗后的结构化数据 + 质量报告
"""

import pandas as pd
import re
import os
import json
from datetime import datetime


def load_data(filepath: str) -> pd.DataFrame:
    """加载原始 CSV 数据"""
    df = pd.read_csv(filepath, encoding="utf-8")
    print(f"✅ 加载原始数据: {len(df)} 条")
    return df


def strip_whitespace(df: pd.DataFrame, columns: list) -> pd.DataFrame:
    """去除字段首尾空格"""
    for col in columns:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()
    print(f"✅ 去除字段首尾空格")
    return df


def fill_empty_department(df: pd.DataFrame) -> pd.DataFrame:
    """将空 department 标记为 '未分类'"""
    df["department"] = df["department"].replace(
        ["", "nan", "NULL", "None", "null"], "未分类"
    )
    print(f"✅ 处理空科室字段")
    return df


def clean_text(text: str) -> str:
    """清洗单条文本：去特殊符号、统一空格、去无意义内容"""
    if pd.isna(text):
        return ""
    text = str(text)
    # 去除特殊符号（保留中文、英文、数字、基本标点）
    text = re.sub(r"[【】!!\？\！\、\。\#\@\&]", "", text)
    # 合并多余空格
    text = re.sub(r"\s+", " ", text).strip()
    return text


def clean_all_text(df: pd.DataFrame) -> pd.DataFrame:
    """清洗 question 和 answer 列"""
    df["question"] = df["question"].apply(clean_text)
    df["answer"] = df["answer"].apply(clean_text)
    print(f"✅ 清洗文本字段（去除特殊符号、统一空格）")
    return df


def remove_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    """基于 question + answer 去重（保留第一条）"""
    before = len(df)
    df = df.drop_duplicates(subset=["question", "answer"], keep="first")
    after = len(df)
    print(f"✅ 去重完成: {before} → {after} 条（去重 {before - after} 条）")
    return df


def remove_invalid(df: pd.DataFrame) -> pd.DataFrame:
    """删除明显无效的数据（含关键词"测试"/"test"/太短）"""
    invalid_keywords = ["测试", "test", "示例"]
    mask = df["question"].str.contains("|".join(invalid_keywords), case=False, na=False)
    removed = mask.sum()
    df = df[~mask].reset_index(drop=True)
    print(f"✅ 剔除无效数据: {removed} 条")
    return df


def classify_by_keywords(df: pd.DataFrame) -> pd.DataFrame:
    """基于关键词给 question 打标签"""
    tag_map = {
        "感冒": "常见病",
        "发烧": "常见病",
        "咳嗽": "常见病",
        "头痛": "常见病",
        "痘痘": "皮肤问题",
        "湿疹": "皮肤问题",
        "过敏": "皮肤问题",
        "高血压": "慢性病",
        "糖尿病": "慢性病",
        "失眠": "心理健康",
        "焦虑": "心理健康",
    }

    def assign_tag(question):
        for keyword, tag in tag_map.items():
            if keyword in question:
                return tag
        return "其他"

    df["tag"] = df["question"].apply(assign_tag)
    print(f"✅ 关键词分类完成")
    return df


def generate_report(df_original: pd.DataFrame, df_cleaned: pd.DataFrame, output_dir: str):
    """生成数据质量报告"""
    report = {
        "报告生成时间": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "原始数据条数": len(df_original),
        "清洗后数据条数": len(df_cleaned),
        "去重数": len(df_original) - len(df_cleaned),
        "字段列表": list(df_cleaned.columns),
        "各科室数据量": df_cleaned["department"].value_counts().to_dict(),
        "各标签数据量": df_cleaned["tag"].value_counts().to_dict(),
        "空值统计": df_cleaned.isnull().sum().to_dict(),
    }

    # 输出 JSON 报告
    report_path = os.path.join(output_dir, "quality_report.json")
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    # 输出 TXT 可读报告
    report_txt_path = os.path.join(output_dir, "quality_report.txt")
    with open(report_txt_path, "w", encoding="utf-8") as f:
        f.write("=" * 50 + "\n")
        f.write("知识库数据质量报告\n")
        f.write("=" * 50 + "\n\n")
        f.write(f"生成时间: {report['报告生成时间']}\n\n")
        f.write(f"📊 数据规模\n")
        f.write(f"  • 原始数据: {report['原始数据条数']} 条\n")
        f.write(f"  • 清洗后:   {report['清洗后数据条数']} 条\n")
        f.write(f"  • 去重:     {report['去重数']} 条\n\n")
        f.write(f"📂 科室分布\n")
        for k, v in report["各科室数据量"].items():
            f.write(f"  • {k}: {v} 条\n")
        f.write(f"\n🏷️  标签分布\n")
        for k, v in report["各标签数据量"].items():
            f.write(f"  • {k}: {v} 条\n")
        f.write(f"\n✅ 空值检查\n")
        for k, v in report["空值统计"].items():
            status = "⚠️ 有空值" if v > 0 else "✅ 无空值"
            f.write(f"  • {k}: {v} ({status})\n")

    print(f"✅ 质量报告已生成: {report_path}")
    print(f"✅ 可读报告已生成: {report_txt_path}")
    return report


def main():
    # 路径配置
    input_path = "data/raw.csv"
    output_dir = "output"

    # 确保输出目录存在
    os.makedirs(output_dir, exist_ok=True)

    print("\n" + "=" * 50)
    print("🔧 知识库清洗工具 — 开始运行")
    print("=" * 50 + "\n")

    # 1. 加载
    df_raw = load_data(input_path)
    df = df_raw.copy()

    # 2. 清洗流程
    df = strip_whitespace(df, ["department", "question", "answer"])
    df = fill_empty_department(df)
    df = clean_all_text(df)
    df = remove_duplicates(df)
    df = remove_invalid(df)

    # 3. 分类标注
    df = classify_by_keywords(df)

    # 4. 保存清洗后的数据
    clean_path = os.path.join(output_dir, "cleaned_data.csv")
    df.to_csv(clean_path, index=False, encoding="utf-8-sig")
    print(f"\n✅ 清洗后数据已保存: {clean_path}")

    # 5. 生成报告
    report = generate_report(df_raw, df, output_dir)

    print("\n" + "=" * 50)
    print("🎉 清洗完成！")
    print("=" * 50 + "\n")
    print(f"📁 输出文件:")
    print(f"  • 清洗数据: output/cleaned_data.csv")
    print(f"  • JSON报告: output/quality_report.json")
    print(f"  • 文本报告: output/quality_report.txt")


if __name__ == "__main__":
    main()