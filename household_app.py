"""
家計簿（初心者向け）: 収入・支出をCSVに保存し、月ごとの収入合計・支出合計を表示する。
標準ライブラリの csv のみで CSV を扱う。GUI は Tkinter、使えない場合は CLI。
"""

from __future__ import annotations

import csv
import os
import sys
from typing import Literal, Tuple

CSV_FILE = "household.csv"
FIELDNAMES = ("date", "kind", "amount")
Kind = Literal["income", "expense"]


def ensure_csv_header() -> None:
    """CSV が無い、または空ならヘッダー行を書き出す。"""
    if not os.path.exists(CSV_FILE) or os.path.getsize(CSV_FILE) == 0:
        with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=FIELDNAMES)
            w.writeheader()


def validate_date_yyyy_mm_dd(s: str) -> None:
    if len(s) != 10 or s[4] != "-" or s[7] != "-":
        raise ValueError("日付は YYYY-MM-DD の形式で入力してください（例: 2026-03-30）")
    y, m, d = s[:4], s[5:7], s[8:10]
    if not (y.isdigit() and m.isdigit() and d.isdigit()):
        raise ValueError("日付に数字以外が含まれています。")
    if not (1 <= int(m) <= 12 and 1 <= int(d) <= 31):
        raise ValueError("日付の月日が不正です。")


def validate_month_yyyy_mm(s: str) -> None:
    if len(s) != 7 or s[4] != "-":
        raise ValueError("月は YYYY-MM の形式で入力してください（例: 2026-03）")
    y, m = s[:4], s[5:7]
    if not (y.isdigit() and m.isdigit()):
        raise ValueError("月に数字以外が含まれています。")
    if not (1 <= int(m) <= 12):
        raise ValueError("月が不正です。")


def append_entry(date_str: str, kind: Kind, amount: float) -> None:
    ensure_csv_header()
    validate_date_yyyy_mm_dd(date_str)
    with open(CSV_FILE, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDNAMES)
        w.writerow(
            {
                "date": date_str,
                "kind": kind,
                "amount": str(int(amount) if amount == int(amount) else amount),
            }
        )


def calc_month_totals(month_yyyy_mm: str) -> Tuple[float, float]:
    """指定月の (収入合計, 支出合計) を返す。ファイルが無い場合は 0, 0。"""
    validate_month_yyyy_mm(month_yyyy_mm)
    income = 0.0
    expense = 0.0
    if not os.path.exists(CSV_FILE):
        return income, expense
    with open(CSV_FILE, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != list(FIELDNAMES):
            # ヘッダーが想定と違う場合も読む（列名が合えば）
            pass
        for row in reader:
            if not row or "date" not in row:
                continue
            d = (row.get("date") or "").strip()
            if len(d) < 7 or d[:7] != month_yyyy_mm:
                continue
            try:
                amt = float(str(row.get("amount", "0")).strip() or "0")
            except ValueError:
                continue
            k = (row.get("kind") or "").strip().lower()
            if k == "income":
                income += amt
            elif k == "expense":
                expense += amt
    return income, expense


def parse_amount(s: str) -> float:
    s = s.strip().replace(",", "")
    if not s:
        raise ValueError("金額を入力してください。")
    v = float(s)
    if v <= 0:
        raise ValueError("金額は正の数にしてください。")
    return v


def run_cli() -> None:
    print("家計簿（CLI） — Ctrl+Z Enter（Windows）で終了")
    ensure_csv_header()
    while True:
        print("\n--- メニュー ---")
        print("1) 記録を追加  2) 月別集計  3) 終了")
        choice = input("選んでください (1/2/3): ").strip()
        if choice == "3":
            print("終了します。")
            break
        if choice == "1":
            date_str = input("日付 (YYYY-MM-DD): ").strip()
            k = input("種別 (income または expense): ").strip().lower()
            if k not in ("income", "expense"):
                print("種別は income か expense で入力してください。")
                continue
            amt_s = input("金額: ").strip()
            try:
                amt = parse_amount(amt_s)
                append_entry(date_str, k, amt)  # type: ignore[arg-type]
                print("保存しました。")
            except ValueError as e:
                print(f"エラー: {e}")
        elif choice == "2":
            mon = input("集計する月 (YYYY-MM): ").strip()
            try:
                inc, exp = calc_month_totals(mon)
                print(f"{mon} の収入合計: {inc}")
                print(f"{mon} の支出合計: {exp}")
            except ValueError as e:
                print(f"エラー: {e}")
        else:
            print("1, 2, 3 のいずれかを入力してください。")


def run_tk() -> None:
    import tkinter as tk
    from tkinter import messagebox, ttk

    root = tk.Tk()
    root.title("家計簿")
    root.geometry("420x280")

    frm = ttk.Frame(root, padding=10)
    frm.pack(fill="both", expand=True)

    ttk.Label(frm, text="日付 (YYYY-MM-DD)").grid(row=0, column=0, sticky="w", pady=4)
    date_var = tk.StringVar(value="")
    ttk.Entry(frm, textvariable=date_var, width=20).grid(row=0, column=1, sticky="w", pady=4)

    ttk.Label(frm, text="種別").grid(row=1, column=0, sticky="w", pady=4)
    kind_var = tk.StringVar(value="expense")
    kf = ttk.Frame(frm)
    kf.grid(row=1, column=1, sticky="w", pady=4)
    ttk.Radiobutton(kf, text="支出", variable=kind_var, value="expense").pack(side="left", padx=(0, 8))
    ttk.Radiobutton(kf, text="収入", variable=kind_var, value="income").pack(side="left")

    ttk.Label(frm, text="金額").grid(row=2, column=0, sticky="w", pady=4)
    amount_var = tk.StringVar(value="")
    ttk.Entry(frm, textvariable=amount_var, width=20).grid(row=2, column=1, sticky="w", pady=4)

    def on_add() -> None:
        try:
            amt = parse_amount(amount_var.get())
            ks: Kind = "income" if kind_var.get() == "income" else "expense"
            append_entry(date_var.get().strip(), ks, amt)
            messagebox.showinfo("保存", "CSVに保存しました。")
            amount_var.set("")
        except ValueError as e:
            messagebox.showerror("入力エラー", str(e))

    ttk.Button(frm, text="追加して保存", command=on_add).grid(row=3, column=0, columnspan=2, pady=12)

    sep = ttk.Separator(frm, orient="horizontal")
    sep.grid(row=4, column=0, columnspan=2, sticky="ew", pady=8)

    ttk.Label(frm, text="集計する月 (YYYY-MM)").grid(row=5, column=0, sticky="w", pady=4)
    month_var = tk.StringVar(value="")
    ttk.Entry(frm, textvariable=month_var, width=12).grid(row=5, column=1, sticky="w", pady=4)

    summary_var = tk.StringVar(value="月を入力して「集計」を押してください。")
    ttk.Label(frm, textvariable=summary_var, wraplength=380).grid(row=7, column=0, columnspan=2, sticky="w", pady=8)

    def on_summary() -> None:
        try:
            inc, exp = calc_month_totals(month_var.get().strip())
            summary_var.set(
                f"{month_var.get().strip()} — 収入合計: {inc}  /  支出合計: {exp}"
            )
        except ValueError as e:
            messagebox.showerror("入力エラー", str(e))

    ttk.Button(frm, text="集計", command=on_summary).grid(row=6, column=0, columnspan=2, pady=6)

    root.mainloop()


def main() -> None:
    try:
        import tkinter  # noqa: F401
    except ImportError:
        print("Tkinter がインストールされていないため、CLI で起動します。", file=sys.stderr)
        run_cli()
        return
    try:
        run_tk()
    except Exception as exc:
        print(f"GUI の起動に失敗しました: {exc}", file=sys.stderr)
        print("CLI で起動します。", file=sys.stderr)
        run_cli()


if __name__ == "__main__":
    main()
