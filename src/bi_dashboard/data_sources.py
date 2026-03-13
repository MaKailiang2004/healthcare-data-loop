# src/bi_dashboard/data_sources.py
"""看板用模拟数据：3 处核心链路瓶颈，用于漏斗图、折线图、热力图。"""

from __future__ import annotations

import pandas as pd


def get_registration_funnel() -> pd.DataFrame:
    """
    瓶颈 1：注册转化漏斗，模拟「验证码步骤」断崖式下跌。
    """
    return pd.DataFrame({
        "环节": ["访问首页", "进入注册页", "填写手机号", "发送验证码", "验证码通过", "完成注册"],
        "人数": [100_000, 72_000, 58_000, 58_000, 7_200, 6_500],
        "转化率": [100.0, 72.0, 80.6, 100.0, 12.4, 90.3],
    })


def get_version_crash_rates() -> pd.DataFrame:
    """
    瓶颈 2：各版本闪退率，模拟「2.0.0」版本异常偏高。
    """
    return pd.DataFrame({
        "版本": ["1.0.0", "1.1.0", "1.2.3", "2.0.0", "2.0.1", "2.1.0", "3.0.0"],
        "闪退率": [2.1, 1.8, 2.0, 12.4, 2.2, 1.9, 2.0],
        "启动次数": [12000, 18000, 22000, 15000, 19000, 21000, 8000],
    })


def get_feature_repeat_errors() -> pd.DataFrame:
    """
    瓶颈 3：各功能重复报错量，模拟「预约挂号」重复报错集中。
    """
    return pd.DataFrame({
        "功能模块": ["预约挂号", "化验单解读", "血压记录", "步数同步", "睡眠分析", "健康报告", "消息通知", "账号设置"],
        "重复报错次数": [3200, 480, 520, 380, 290, 410, 180, 95],
        "影响用户数": [2100, 420, 380, 310, 250, 340, 160, 80],
    })


def get_funnel_bottleneck_step() -> str:
    """返回当前漏斗中标识为瓶颈的环节名（用于高亮）。"""
    return "验证码通过"


def get_crash_bottleneck_version() -> str:
    """返回闪退率异常的版本号（用于高亮）。"""
    return "2.0.0"


def get_error_bottleneck_feature() -> str:
    """返回重复报错最突出的功能（用于高亮）。"""
    return "预约挂号"
