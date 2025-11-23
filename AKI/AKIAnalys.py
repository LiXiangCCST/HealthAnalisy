import pandas as pd

# ==== 1. 基本配置 ====
INPUT_FILE = "AKIData/MedicalExaminationInformation.csv"
OUTPUT_FILE = "AKIData/MedicalExaminationInformation_pivot.csv"

def build_test_id_list():
    """你给出的所有需要保留的 TESTID 列表"""
    ids = []
    ids += list(range(1, 14))        # 1-13
    ids += [15, 16, 17, 18, 19, 22, 23, 63, 64, 65, 66]
    ids += list(range(80, 99))       # 80-98
    ids += [100]
    ids += list(range(105, 123))     # 105-122
    ids += [
        130, 228, 870, 871, 872, 1097,
        5185, 5186, 5211, 5212, 5215,
        5362, 5525, 5526, 5600,
        5898, 5899, 5900, 5975,
        6027, 6039, 6044, 6045, 6046, 6047
    ]
    return ids

def main():
    # ==== 2. 读取原始 CSV ====
    # 如果是 GBK/ANSI 编码，改成 encoding="gbk"
    try:
        df = pd.read_csv(INPUT_FILE, encoding="utf-8-sig")
    except UnicodeDecodeError:
        df = pd.read_csv(INPUT_FILE, encoding="gb18030") 


    # ==== 3. 预处理字段 ====
    # 3.1 取检查日期：SAMPLENO 前 8 位，例如 20220713SHF104 -> 2022-07-13
    df["Date"] = df["SAMPLENO"].astype(str).str.slice(0, 8)
    df["Date"] = pd.to_datetime(df["Date"], format="%Y%m%d", errors="coerce")

    # 3.2 年龄：NL 取 Y 前面的数字，例如 74Y -> 74
    df["NL"] = (
        df["NL"].astype(str)
        .str.extract(r"(\d+)", expand=False)
        .astype("float")
    )

    # 3.3 TESTRESULT 转成数值（遇到 >,< 等符号会变成 NaN，你可以按需要再处理）
    df["TESTRESULT"] = pd.to_numeric(df["TESTRESULT"], errors="coerce")

    # ==== 4. 按 TESTID 过滤，只保留你列出的项目 ====
    valid_ids = build_test_id_list()
    df = df[df["TESTID"].isin(valid_ids)]

    # ==== 5. 透视表：一行 = 一个病人某一天，列 = 各 TESTID 数值 ====
    # 索引：BRXH（病人唯一号）、Date（日期）、XB（性别）、NL（年龄）
    # 列：TESTID（114, 5899, ...）
    # 值：TESTRESULT（检测结果）
    # 如果同一病人 + 日期 + TESTID 有多条记录，用 mean 平均一下；你也可以改成 "first"/"max"
    wide = df.pivot_table(
        index=["BRXH", "Date", "XB", "NL"],
        columns="TESTID",
        values="TESTRESULT",
        aggfunc="first",
    )

    # 透视后列索引是 MultiIndex，这里把 TESTID 列名变成简单的数字（114、5899 等）
    wide.reset_index(inplace=True)
    wide.columns = [str(c) for c in wide.columns]  # 统一转成字符串，避免保存 CSV 出问题

    # ==== 6. 保存结果 ====
    wide.to_csv(OUTPUT_FILE, index=False, encoding="utf-8-sig")

    print(f"整理完成，结果已保存到: {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
