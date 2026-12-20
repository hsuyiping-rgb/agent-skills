"""檢查依剪輯順序排列的 MV 時間表。"""
import csv, sys
from decimal import Decimal, InvalidOperation

def number(x):
    n = Decimal(x)
    if not n.is_finite() or n < 0:
        raise ValueError("請填非負有限數字")
    return n

def main(path, duration):
    target = number(duration)
    if not target:
        raise ValueError("歌曲長度須大於零")
    end = cost = Decimal(0)
    issues, unknown, seen = [], [], set()
    with open(path, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            name = row["鏡號"].strip()
            if not name or name in seen:
                raise ValueError("鏡號空白或重複 " + name)
            seen.add(name)
            a,b,c = (number(row[k]) for k in ("開始秒","結束秒","可用秒"))
            if b <= a:
                raise ValueError(name + " 起訖時間錯誤")
            if a != end:
                issues.append(f"{name} 前{'缺少' if a>end else '重疊'} {abs(a-end)} 秒")
            if b-a > c:
                issues.append(f"{name} 素材不足 {b-a-c} 秒")
            end = max(end,b)
            if row["點數"].strip():
                cost += number(row["點數"])
            else:
                unknown.append(name)
    if end != target:
        issues.append(f"片尾{'缺少' if end<target else '超出'} {abs(end-target)} 秒")
    print(f"{len(seen)} 鏡，時間軸終點 {end} 秒，已知費用 {cost} 點")
    if unknown:
        print("點數待查 " + "、".join(unknown))
    for msg in issues:
        print(msg)
    return int(bool(issues or unknown))

if __name__ == "__main__":
    try:
        if len(sys.argv)!=3:
            sys.exit("用法 python check_mv.py 分鏡.csv 歌曲總秒數")
        sys.exit(main(*sys.argv[1:]))
    except (ValueError, InvalidOperation, OSError, KeyError, AttributeError, TypeError, csv.Error) as exc:
        sys.exit("請檢查檔案、欄位與數字 " + str(exc))
