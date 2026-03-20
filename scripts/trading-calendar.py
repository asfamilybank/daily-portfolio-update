#!/usr/bin/env python3
"""
A 股交易日判断脚本

用法：
    python3 trading-calendar.py              # 判断今天
    python3 trading-calendar.py 2026-03-20   # 判断指定日期

输出：JSON 格式
    {"date": "2026-03-20", "is_trading_day": true, "reason": "正常交易日"}

退出码：0=交易日，1=非交易日，2=不确定，3=参数错误
"""

import sys
import json
import datetime

# 尝试加载 chinesecalendar 包（pip install chinesecalendar）
try:
    from chinese_calendar import is_workday as _is_workday
    HAS_CHINESE_CALENDAR = True
except ImportError:
    HAS_CHINESE_CALENDAR = False


def check_trading_day(date_str: str) -> dict:
    try:
        d = datetime.date.fromisoformat(date_str)
    except ValueError:
        return {
            "date": date_str,
            "is_trading_day": False,
            "reason": "日期格式错误，请使用 YYYY-MM-DD 格式",
        }

    day_names = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
    weekday_name = day_names[d.weekday()]

    if HAS_CHINESE_CALENDAR:
        try:
            workday = _is_workday(d)
        except NotImplementedError:
            # chinesecalendar 不覆盖该年份
            return {
                "date": date_str,
                "is_trading_day": None,
                "reason": (
                    f"chinesecalendar 包暂不覆盖 {d.year} 年数据，"
                    f"无法确认是否为节假日。请升级：pip install -U chinesecalendar"
                ),
            }
        if workday:
            return {
                "date": date_str,
                "is_trading_day": True,
                "reason": f"{date_str} 是{weekday_name}，正常交易日",
            }
        else:
            if d.weekday() >= 5:
                reason = f"{date_str} 是{weekday_name}，A 股休市"
            else:
                reason = f"{date_str} 是法定节假日或调休休息日，A 股休市"
            return {
                "date": date_str,
                "is_trading_day": False,
                "reason": reason,
            }
    else:
        # 降级：仅判断周末
        if d.weekday() >= 5:
            return {
                "date": date_str,
                "is_trading_day": False,
                "reason": f"{date_str} 是{weekday_name}，A 股休市",
            }
        return {
            "date": date_str,
            "is_trading_day": None,
            "reason": (
                f"{date_str} 是{weekday_name}，非周末，但无法确认是否为法定节假日。"
                f"请安装 chinesecalendar 以获得完整节假日支持：pip install chinesecalendar"
            ),
        }


def main():
    if len(sys.argv) > 1:
        date_str = sys.argv[1].strip()
    else:
        date_str = datetime.date.today().isoformat()

    result = check_trading_day(date_str)
    print(json.dumps(result, ensure_ascii=False, indent=2))

    trading = result.get("is_trading_day")
    if trading is True:
        sys.exit(0)
    elif trading is False:
        sys.exit(1)
    elif trading is None:
        sys.exit(2)
    else:
        sys.exit(3)


if __name__ == "__main__":
    main()
