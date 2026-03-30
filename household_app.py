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
    import tkinter.font as tkfont
    from tkinter import messagebox

    # --- 型破りビジュアル（濃色 + アシッドアクセント、カード分割）---
    BG = "#0a0a0c"
    CARD = "#12121a"
    FG = "#ececf1"
    FG_MUTED = "#8b8b9a"
    LINE = "#2e2e38"
    ACID = "#c8ff00"
    MAGENTA = "#ff2d6a"
    CYAN = "#00e8ff"
    WHITE = "#ffffff"

    root = tk.Tk()
    root.title("金流帳 · CSV")
    root.geometry("720x520")
    root.minsize(640, 480)
    root.configure(bg=BG)

    try:
        title_font = tkfont.Font(family="Yu Gothic UI", size=26, weight="bold")
        hero_font = tkfont.Font(family="Yu Gothic UI", size=11)
        lbl_font = tkfont.Font(family="Yu Gothic UI", size=9)
        mono_big = tkfont.Font(family="Consolas", size=22, weight="bold")
        mono_sm = tkfont.Font(family="Consolas", size=12)
        big_toggle = tkfont.Font(family="Yu Gothic UI", size=18, weight="bold")
    except tk.TclError:
        title_font = tkfont.Font(size=22, weight="bold")
        hero_font = tkfont.Font(size=10)
        lbl_font = tkfont.Font(size=9)
        mono_big = tkfont.Font(size=20, weight="bold")
        mono_sm = tkfont.Font(size=11)
        big_toggle = tkfont.Font(size=16, weight="bold")

    outer = tk.Frame(root, bg=BG, padx=20, pady=18)
    outer.pack(fill="both", expand=True)

    # ヒーロー帯（ずらした下線で「規格外」感）
    hero = tk.Frame(outer, bg=BG)
    hero.pack(fill="x", pady=(0, 14))
    tk.Label(
        hero,
        text="金流帳",
        font=title_font,
        fg=WHITE,
        bg=BG,
        anchor="w",
    ).pack(anchor="w")
    tk.Label(
        hero,
        text="収入・支出をCSVへ直書き。月は切り取って集計。",
        font=hero_font,
        fg=FG_MUTED,
        bg=BG,
        anchor="w",
    ).pack(anchor="w", pady=(4, 0))
    rule = tk.Frame(hero, bg=ACID, height=3, width=120)
    rule.pack(anchor="w", pady=(10, 0))
    rule.pack_propagate(False)

    body = tk.Frame(outer, bg=BG)
    body.pack(fill="both", expand=True)
    body.grid_columnconfigure(0, weight=3, uniform="row")
    body.grid_columnconfigure(1, weight=2, uniform="row")

    def card(parent: tk.Misc, **kwargs) -> tk.Frame:
        f = tk.Frame(
            parent,
            bg=CARD,
            highlightthickness=1,
            highlightbackground=LINE,
            padx=18,
            pady=16,
            **kwargs,
        )
        return f

    left = card(body)
    left.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=0)
    right = card(body)
    right.grid(row=0, column=1, sticky="nsew", padx=(8, 0), pady=0)

    # --- 左：記録投入 ---
    tk.Label(
        left,
        text="01 記録",
        font=lbl_font,
        fg=CYAN,
        bg=CARD,
    ).pack(anchor="w")
    tk.Label(
        left,
        text="DATE",
        font=lbl_font,
        fg=FG_MUTED,
        bg=CARD,
    ).pack(anchor="w", pady=(10, 2))
    date_var = tk.StringVar(value="")
    e_date = tk.Entry(
        left,
        textvariable=date_var,
        font=mono_sm,
        fg=FG,
        bg="#1a1a24",
        insertbackground=ACID,
        relief="flat",
        highlightthickness=1,
        highlightbackground=LINE,
        highlightcolor=ACID,
    )
    e_date.pack(fill="x", ipady=6)

    tk.Label(
        left,
        text="FLOW",
        font=lbl_font,
        fg=FG_MUTED,
        bg=CARD,
    ).pack(anchor="w", pady=(14, 6))
    kind_var = tk.StringVar(value="expense")
    toggle_box = tk.Frame(left, bg=CARD)
    toggle_box.pack(fill="x")

    def paint_kind() -> None:
        k = kind_var.get()
        if k == "expense":
            btn_out.configure(bg=MAGENTA, fg=WHITE)
            btn_in.configure(bg="#1a1a24", fg=FG_MUTED)
        else:
            btn_in.configure(bg=ACID, fg="#0a0a0c")
            btn_out.configure(bg="#1a1a24", fg=FG_MUTED)

    def pick_expense(_: object = None) -> None:
        kind_var.set("expense")
        paint_kind()

    def pick_income(_: object = None) -> None:
        kind_var.set("income")
        paint_kind()

    btn_out = tk.Label(
        toggle_box,
        text="出",
        font=big_toggle,
        width=4,
        cursor="hand2",
    )
    btn_out.pack(side="left", expand=True, fill="x", padx=(0, 4), ipady=8)
    btn_out.bind("<Button-1>", pick_expense)

    btn_in = tk.Label(
        toggle_box,
        text="入",
        font=big_toggle,
        width=4,
        cursor="hand2",
    )
    btn_in.pack(side="left", expand=True, fill="x", padx=(4, 0), ipady=8)
    btn_in.bind("<Button-1>", pick_income)
    paint_kind()

    tk.Label(
        left,
        text="AMOUNT",
        font=lbl_font,
        fg=FG_MUTED,
        bg=CARD,
    ).pack(anchor="w", pady=(14, 2))
    amount_var = tk.StringVar(value="")
    e_amt = tk.Entry(
        left,
        textvariable=amount_var,
        font=mono_sm,
        fg=FG,
        bg="#1a1a24",
        insertbackground=ACID,
        relief="flat",
        highlightthickness=1,
        highlightbackground=LINE,
        highlightcolor=ACID,
    )
    e_amt.pack(fill="x", ipady=6)

    def on_add() -> None:
        try:
            amt = parse_amount(amount_var.get())
            ks: Kind = "income" if kind_var.get() == "income" else "expense"
            append_entry(date_var.get().strip(), ks, amt)
            messagebox.showinfo("OK", "CSVに追記しました。")
            amount_var.set("")
        except ValueError as e:
            messagebox.showerror("入力エラー", str(e))

    tk.Button(
        left,
        text="CSVへ書き込む",
        command=on_add,
        font=("Yu Gothic UI", 11, "bold"),
        fg="#0a0a0c",
        bg=ACID,
        activebackground="#dfff4d",
        activeforeground="#0a0a0c",
        relief="flat",
        cursor="hand2",
        pady=12,
    ).pack(fill="x", pady=(20, 0))

    # --- 右：月の切り取り ---
    tk.Label(
        right,
        text="02 月の切り取り",
        font=lbl_font,
        fg=CYAN,
        bg=CARD,
    ).pack(anchor="w")
    tk.Label(
        right,
        text="MONTH (YYYY-MM)",
        font=lbl_font,
        fg=FG_MUTED,
        bg=CARD,
    ).pack(anchor="w", pady=(12, 2))
    month_var = tk.StringVar(value="")
    e_mon = tk.Entry(
        right,
        textvariable=month_var,
        font=mono_sm,
        fg=FG,
        bg="#1a1a24",
        insertbackground=CYAN,
        relief="flat",
        highlightthickness=1,
        highlightbackground=LINE,
        highlightcolor=CYAN,
    )
    e_mon.pack(fill="x", ipady=6)

    stats = tk.Frame(right, bg=CARD)
    stats.pack(fill="both", expand=True, pady=(18, 0))

    tk.Label(stats, text="収入", font=lbl_font, fg=FG_MUTED, bg=CARD).pack(anchor="w")
    inc_lbl = tk.Label(stats, text="—", font=mono_big, fg=ACID, bg=CARD, anchor="w")
    inc_lbl.pack(anchor="w", pady=(0, 12))

    tk.Label(stats, text="支出", font=lbl_font, fg=FG_MUTED, bg=CARD).pack(anchor="w")
    exp_lbl = tk.Label(stats, text="—", font=mono_big, fg=MAGENTA, bg=CARD, anchor="w")
    exp_lbl.pack(anchor="w")

    def fmt_money(n: float) -> str:
        if n == int(n):
            return f"¥{int(n):,}"
        return f"¥{n:,.2f}"

    def on_summary() -> None:
        try:
            mon = month_var.get().strip()
            inc, exp = calc_month_totals(mon)
            inc_lbl.config(text=fmt_money(inc))
            exp_lbl.config(text=fmt_money(exp))
        except ValueError as e:
            messagebox.showerror("入力エラー", str(e))

    tk.Button(
        right,
        text="この月を集計",
        command=on_summary,
        font=("Yu Gothic UI", 10, "bold"),
        fg=FG,
        bg="#2a2a38",
        activebackground="#1a1a24",
        activeforeground=FG,
        relief="flat",
        cursor="hand2",
        highlightthickness=1,
        highlightbackground=LINE,
        pady=10,
    ).pack(fill="x", pady=(20, 0))

    foot = tk.Label(
        outer,
        text="household.csv · utf-8 · date / kind / amount",
        font=("Consolas", 8),
        fg=FG_MUTED,
        bg=BG,
    )
    foot.pack(side="bottom", anchor="e", pady=(12, 0))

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
