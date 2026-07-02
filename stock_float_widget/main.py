"""股票行情悬浮窗 - 主程序

特性：
- 始终置顶 + 无边框 + 可拖动
- 右键菜单：添加/删除自选、刷新、设置刷新间隔、退出
- 配置文件 watchlist.json 保存自选股与刷新间隔
- 非交易时段（节假日、非 09:30-15:00）会提示

使用腾讯财经接口，无需鉴权。
代码格式参考：
    sh600000  沪市股票（浦发银行）
    sz000001  深市股票（平安银行）
    sh510300  ETF（沪深300ETF）
    sz159915  ETF（创业板ETF）
    sh601318  中国平安
    bj430047  北交所股票
"""
from __future__ import annotations

import json
import os
import sys
import threading
import time
from dataclasses import dataclass
from typing import Dict, List, Optional

import requests
import tkinter as tk
from tkinter import simpledialog, messagebox


TENCENT_URL = "https://qt.gtimg.cn/q={codes}"
HEADERS = {
    # 腾讯接口对 Referer/User-Agent 有一定校验
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Referer": "https://qt.gtimg.cn/",
}
# 接口字段以 ~ 分隔，以下为常用字段索引
_FIELDS = {
    "name": 1,          # 名称
    "code": 2,          # 代码
    "price": 3,         # 当前价
    "prev_close": 4,    # 昨收
    "open": 5,          # 今开
    "volume": 6,        # 成交量（手）
    "amount": 37,       # 成交额（元）
    "high": 33,         # 最高
    "low": 34,          # 最低
    "change_pct": 32,   # 涨跌幅百分比（字符串含+号）
}


@dataclass
class Quote:
    code: str
    name: str
    price: float
    prev_close: float
    change: float          # 涨跌额
    change_pct: float      # 涨跌幅 %
    high: float
    low: float
    open_price: float
    volume: int            # 手
    amount: float          # 元

    @property
    def color(self) -> str:
        if self.change_pct > 0:
            return "#e74c3c"   # 红
        if self.change_pct < 0:
            return "#27ae60"   # 绿
        return "#bdc3c7"      # 灰


def _parse_one(raw: str) -> Optional[Quote]:
    # v_sz000001="1~平安银行~000001~..."
    if "=\"" not in raw or raw.endswith('""'):
        return None
    try:
        body = raw.split('="', 1)[1].rstrip('";').strip()
        if not body:
            return None
        parts = body.split("~")
        if len(parts) < 40:
            return None
        code_key = raw.split('"')[0].split("_", 1)[1]
        price = float(parts[_FIELDS["price"]] or 0)
        prev_close = float(parts[_FIELDS["prev_close"]] or 0)
        if prev_close == 0:
            change = 0.0
            change_pct = 0.0
        else:
            change = round(price - prev_close, 3)
            change_pct = round(change / prev_close * 100, 2)
        return Quote(
            code=code_key,
            name=parts[_FIELDS["name"]],
            price=price,
            prev_close=prev_close,
            change=change,
            change_pct=change_pct,
            high=float(parts[_FIELDS["high"]] or 0),
            low=float(parts[_FIELDS["low"]] or 0),
            open_price=float(parts[_FIELDS["open"]] or 0),
            volume=int(float(parts[_FIELDS["volume"]] or 0)),
            amount=float(parts[_FIELDS["amount"]] or 0),
        )
    except (ValueError, IndexError):
        return None


def fetch_quotes(codes: List[str], timeout: float = 5.0) -> Dict[str, Quote]:
    """批量获取行情。返回 {code: Quote}，失败的代码不出现于结果。"""
    if not codes:
        return {}
    url = TENCENT_URL.format(codes=",".join(codes))
    try:
        resp = requests.get(url, headers=HEADERS, timeout=timeout)
        resp.encoding = "gbk"
        text = resp.text
    except requests.RequestException:
        return {}
    result: Dict[str, Quote] = {}
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        q = _parse_one(line)
        if q is not None:
            result[q.code] = q
    return result


def format_number(n: float, digits: int = 2) -> str:
    if n is None or n == 0:
        return "--"
    return f"{n:.{digits}f}"


def format_amount(amount: float) -> str:
    """把成交额格式化为易读形式：万 / 亿。"""
    if amount is None or amount <= 0:
        return "--"
    if amount >= 1e8:
        return f"{amount/1e8:.2f}亿"
    if amount >= 1e4:
        return f"{amount/1e4:.2f}万"
    return f"{amount:.0f}"


def human_time() -> str:
    return time.strftime("%H:%M:%S")


# ====================== 主程序 ======================

APP_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(APP_DIR, "watchlist.json")

DEFAULT_CODES: List[str] = [
    "sh600000",   # 浦发银行
    "sh601318",   # 中国平安
    "sz000001",   # 平安银行
    "sh510300",   # 沪深300ETF
    "sz159915",   # 创业板ETF
    "sh512880",   # 证券ETF
]

# 交易时段（简化判断，不区分集合竞价/午休）
TRADING_SEGMENTS = [
    ((9, 30), (11, 30)),
    ((13, 0), (15, 0)),
]


def load_config() -> Dict:
    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
            if not isinstance(data.get("codes"), list):
                data["codes"] = DEFAULT_CODES[:]
            if not isinstance(data.get("interval"), int):
                data["interval"] = 8
            return data
        except (json.JSONDecodeError, OSError):
            pass
    return {"codes": DEFAULT_CODES[:], "interval": 8}


def save_config(data: Dict) -> None:
    try:
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except OSError as e:
        print("保存配置失败:", e)


def in_trading_hours() -> bool:
    now = time.localtime()
    if now.tm_wday >= 5:
        return False
    hm = (now.tm_hour, now.tm_min)
    for start, end in TRADING_SEGMENTS:
        if start <= hm <= end:
            return True
    return False


class StockFloatApp:
    BG = "#1e1e2e"
    FG = "#e4e4e7"
    HEADER_BG = "#2a2a3e"
    ROW_ALT = "#252538"

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.config = load_config()
        self.quotes: Dict[str, Quote] = {}
        self.last_update = "--:--:--"
        self.running = True
        self.dragging = False
        self._drag_off = (0, 0)

        self._build_ui()
        self._refresh_async()  # 首次加载
        self._schedule_refresh()

    # ---------- UI ----------
    def _build_ui(self) -> None:
        self.root.overrideredirect(True)       # 无边框
        self.root.attributes("-topmost", True)  # 置顶
        try:
            self.root.attributes("-alpha", 0.92)
        except tk.TclError:
            pass
        self.root.configure(bg=self.BG)
        self.root.geometry("+120+120")

        # 标题栏
        self.header = tk.Frame(self.root, bg=self.HEADER_BG, height=26)
        self.header.pack(fill="x")
        self.header.pack_propagate(False)

        self.title_label = tk.Label(
            self.header, text="\U0001f4c8 行情悬浮窗", bg=self.HEADER_BG,
            fg=self.FG, font=("微软雅黑", 10, "bold"),
        )
        self.title_label.pack(side="left", padx=8)

        self.status_label = tk.Label(
            self.header, text="加载中…", bg=self.HEADER_BG,
            fg="#9ca3af", font=("微软雅黑", 9),
        )
        self.status_label.pack(side="right", padx=8)

        self.btn_close = tk.Label(
            self.header, text="✕", bg=self.HEADER_BG, fg="#fca5a5",
            font=("微软雅黑", 10, "bold"), cursor="hand2",
        )
        self.btn_close.pack(side="right", padx=6)
        self.btn_close.bind("<Button-1>", lambda e: self.quit_app())

        # 主体
        self.body = tk.Frame(self.root, bg=self.BG)
        self.body.pack(fill="both", expand=True, padx=6, pady=6)

        # 拖动
        for widget in (self.header, self.title_label):
            widget.bind("<Button-1>", self._start_drag)
            widget.bind("<B1-Motion>", self._on_drag)

        # 右键菜单
        self.menu = tk.Menu(self.root, tearoff=0)
        self.menu.add_command(label="➕ 添加自选", command=self.add_code)
        self.menu.add_command(label="🗑 删除自选", command=self.remove_code)
        self.menu.add_command(label="🔄 立即刷新", command=self._refresh_async)
        self.menu.add_command(label="⏱ 设置刷新间隔", command=self.set_interval)
        self.menu.add_separator()
        self.menu.add_command(label="🚪 退出", command=self.quit_app)

        for w in (self.root, self.body, self.header, self.status_label):
            w.bind("<Button-3>", self._show_menu)

    def _start_drag(self, event) -> None:
        self.dragging = True
        self._drag_off = (event.x_root - self.root.winfo_x(),
                          event.y_root - self.root.winfo_y())

    def _on_drag(self, event) -> None:
        if not self.dragging:
            return
        x = event.x_root - self._drag_off[0]
        y = event.y_root - self._drag_off[1]
        self.root.geometry(f"+{x}+{y}")

    def _show_menu(self, event) -> None:
        try:
            self.menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.menu.grab_release()

    # ---------- 渲染 ----------
    def _render(self) -> None:
        for child in self.body.winfo_children():
            child.destroy()

        codes = self.config.get("codes", [])
        if not codes:
            tip = tk.Label(
                self.body, text="（右键添加自选股）",
                bg=self.BG, fg="#9ca3af", font=("微软雅黑", 10),
            )
            tip.pack(pady=12)
            return

        # 表头
        header_cols = ("名称/代码", "现价", "涨跌", "%", "最高", "最低")
        widths = (18, 8, 8, 7, 8, 8)
        header_frame = tk.Frame(self.body, bg=self.HEADER_BG)
        header_frame.pack(fill="x")
        for text, w in zip(header_cols, widths):
            tk.Label(
                header_frame, text=text, bg=self.HEADER_BG, fg="#a1a1aa",
                font=("微软雅黑", 8, "bold"), width=w, anchor="w",
            ).pack(side="left", padx=4, pady=2)

        for idx, code in enumerate(codes):
            row_bg = self.ROW_ALT if idx % 2 else self.BG
            row = tk.Frame(self.body, bg=row_bg)
            row.pack(fill="x", pady=1)

            quote = self.quotes.get(code)
            if quote is None:
                name_text = f"{code}\n(未获取)"
                color = "#9ca3af"
                price = change = pct = high = low = "--"
            else:
                name_text = f"{quote.name}\n{quote.code}"
                color = quote.color
                price = format_number(quote.price)
                sign = "+" if quote.change > 0 else ("" if quote.change < 0 else "")
                change = f"{sign}{quote.change:.2f}"
                pct = f"{sign}{quote.change_pct:.2f}%"
                high = format_number(quote.high)
                low = format_number(quote.low)

            values = (name_text, price, change, pct, high, low)
            for i, (val, w) in enumerate(zip(values, widths)):
                justify = "w" if i == 0 else "e"
                tk.Label(
                    row,
                    text=val, bg=row_bg, fg=color if i in (2, 3) else self.FG,
                    font=("微软雅黑", 9, "bold" if i in (1, 2, 3) else "normal"),
                    anchor=justify,
                ).pack(side="left", padx=2, pady=1)

        # 底部状态
        footer = tk.Frame(self.body, bg=self.BG)
        footer.pack(fill="x", pady=(4, 0))
        total_amount = sum(q.amount for q in self.quotes.values() if q)
        tk.Label(
            footer,
            text=f"更新: {self.last_update}  |  共 {len(codes)} 只  |  成交额合计 {format_amount(total_amount)}",
            bg=self.BG, fg="#9ca3af", font=("微软雅黑", 8),
        ).pack(side="left")

    # ---------- 数据刷新 ----------
    def _refresh_async(self) -> None:
        threading.Thread(target=self._do_refresh, daemon=True).start()

    def _do_refresh(self) -> None:
        codes = self.config.get("codes", [])
        self.quotes = fetch_quotes(codes)
        self.last_update = human_time()
        trading = in_trading_hours()
        status = ("交易中" if trading else "非交易时段")
        self.root.after(0, self._update_status, status)
        self.root.after(0, self._render)

    def _update_status(self, trading: str) -> None:
        self.status_label.config(
            text=f"{trading}  ·  刷新 {self.config['interval']}s",
        )

    def _schedule_refresh(self) -> None:
        self._refresh_async()
        ms = int(max(3, self.config.get("interval", 8)) * 1000)
        if self.running:
            self.root.after(ms, self._schedule_refresh)

    # ---------- 菜单动作 ----------
    def add_code(self) -> None:
        code = simpledialog.askstring(
            "添加自选",
            "输入代码（格式 sh600000 / sz000001 / sh510300）:",
            parent=self.root,
        )
        if not code:
            return
        code = code.strip().lower()
        if not self._validate_code(code):
            messagebox.showwarning(
                "格式错误",
                "代码需以 sh/sz/bj 开头，后跟 6 位数字。\n例：sh600000, sz000001, sh510300",
            )
            return
        if code in self.config["codes"]:
            messagebox.showinfo("已存在", f"{code} 已在自选中。")
            return
        self.config["codes"].append(code)
        save_config(self.config)
        self._refresh_async()

    def remove_code(self) -> None:
        codes = self.config.get("codes", [])
        if not codes:
            messagebox.showinfo("提示", "当前没有自选股。")
            return
        text = simpledialog.askstring(
            "删除自选",
            "输入要删除的代码（可多行，用逗号/空格分隔）:\n\n当前:\n"
            + ", ".join(codes),
            parent=self.root,
        )
        if not text:
            return
        targets = [t.strip().lower() for t in text.replace(",", " ").split() if t.strip()]
        removed = [c for c in targets if c in codes]
        if not removed:
            messagebox.showinfo("无匹配", "没有可删除的代码。")
            return
        self.config["codes"] = [c for c in codes if c not in targets]
        save_config(self.config)
        self._refresh_async()

    def set_interval(self) -> None:
        val = simpledialog.askinteger(
            "刷新间隔", "刷新间隔（秒，3~60）:",
            parent=self.root, minvalue=3, maxvalue=60,
            initialvalue=self.config.get("interval", 8),
        )
        if val:
            self.config["interval"] = int(val)
            save_config(self.config)

    def quit_app(self) -> None:
        self.running = False
        save_config(self.config)
        self.root.destroy()

    @staticmethod
    def _validate_code(code: str) -> bool:
        if len(code) != 8:
            return False
        prefix = code[:2]
        if prefix not in ("sh", "sz", "bj"):
            return False
        return code[2:].isdigit()


def main() -> int:
    root = tk.Tk()
    root.title("行情悬浮窗")
    app = StockFloatApp(root)
    root.update_idletasks()
    try:
        root.mainloop()
    except KeyboardInterrupt:
        app.quit_app()
    return 0


if __name__ == "__main__":
    sys.exit(main())