"""Prompt generator for AI prediction tasks"""

import logging
from typing import Dict, Optional, List

from config import Settings

logger = logging.getLogger(__name__)


class PromptGenerator:
    """Generate standardized prompts for AI prediction"""

    _DEFAULT_PREDICTION_TEMPLATE = """请分析以下预测事件，并给出YES和NO的概率估计。

事件标题: {title}
{description_block}{context_block}

请提供以下信息:
1. 对该事件的简要分析
2. YES 的概率 (0-100%)
3. NO 的概率 (0-100%)
4. 主要考虑因素

请以以下JSON格式回复:
{{
    "analysis": "简要分析",
    "yes_probability": <0-100的数字>,
    "no_probability": <0-100的数字>,
    "key_factors": ["因素1", "因素2", ...]
}}
"""

    _DEFAULT_RISK_TEMPLATE = """请评估以下预测事件的投资风险:

事件: {title}
{prices_block}

请提供:
1. 风险评估等级 (低/中/高)
2. 主要风险因素
3. 建议的投资策略

请以JSON格式回复:
{{
    "risk_level": "低|中|高",
    "risk_factors": ["风险1", "风险2", ...],
    "strategy": "建议策略"
}}
"""

    _DEFAULT_COMPARATIVE_TEMPLATE = """请基于类似历史事件进行比较分析:

当前事件: {title}
{similar_events_block}

请提供:
1. 与历史事件的相似点和不同点
2. 基于历史模式的概率估计
3. 这次可能不同的因素

请以JSON格式回复:
{{
    "similarities": ["相似点1", "相似点2", ...],
    "differences": ["不同点1", "不同点2", ...],
    "historical_probability": <0-100>,
    "divergence_factors": ["可能不同的因素1", ...]
}}
"""

    _DEFAULT_CODE_REVIEW_TEMPLATE = """这套系统距离生产环境部署，还需要做哪些改进？
请从以下方面分析：
1. 错误处理和异常恢复
2. 日志记录的完整性
3. 配置管理的安全性
4. API限流和速率控制
5. 数据持久化
6. 代码可维护性
7. 性能优化
8. 安全性问题
9. 测试覆盖率
10. 文档完整性

请基于以下代码内容进行分析：
{code_excerpt}

请以JSON格式回复:
{{
    "summary": "总体评价",
    "improvements": [
        {{"area": "改进方向", "issue": "问题描述", "fix": "建议修复"}}
    ],
    "priority": {{"p0": ["..."], "p1": ["..."], "p2": ["..."]}}
}}
"""

    @staticmethod
    def _render_template(template: str, **kwargs) -> str:
        safe_kwargs = {key: (value or "") for key, value in kwargs.items()}
        return template.format(**safe_kwargs)

    @staticmethod
    def generate_prediction_prompt(
        title: str,
        description: Optional[str] = None,
        context: Optional[str] = None
    ) -> str:
        template = Settings.get_prompt_template(
            "prediction_prompt",
            PromptGenerator._DEFAULT_PREDICTION_TEMPLATE
        )
        description_block = f"\n事件描述: {description}" if description else ""
        context_block = f"\n背景信息: {context}" if context else ""

        return PromptGenerator._render_template(
            template,
            title=title,
            description_block=description_block,
            context_block=context_block
        )

    @staticmethod
    def generate_risk_assessment_prompt(
        title: str,
        current_prices: Optional[Dict[str, float]] = None
    ) -> str:
        template = Settings.get_prompt_template(
            "risk_assessment_prompt",
            PromptGenerator._DEFAULT_RISK_TEMPLATE
        )
        prices_block = ""
        if current_prices:
            price_lines = ["\n当前市场价格:"]
            for outcome, price in current_prices.items():
                price_lines.append(f"  {outcome}: ${price:.2f}")
            prices_block = "\n" + "\n".join(price_lines)

        return PromptGenerator._render_template(
            template,
            title=title,
            prices_block=prices_block
        )

    @staticmethod
    def generate_comparative_analysis_prompt(
        title: str,
        similar_events: Optional[List[str]] = None
    ) -> str:
        template = Settings.get_prompt_template(
            "comparative_analysis_prompt",
            PromptGenerator._DEFAULT_COMPARATIVE_TEMPLATE
        )
        similar_events_block = ""
        if similar_events:
            lines = ["\n相似历史事件:"]
            for event in similar_events:
                lines.append(f"  - {event}")
            similar_events_block = "\n" + "\n".join(lines)

        return PromptGenerator._render_template(
            template,
            title=title,
            similar_events_block=similar_events_block
        )

    @staticmethod
    def generate_code_review_prompt(code_excerpt: str) -> str:
        template = Settings.get_prompt_template(
            "code_review_prompt",
            PromptGenerator._DEFAULT_CODE_REVIEW_TEMPLATE
        )
        return PromptGenerator._render_template(template, code_excerpt=code_excerpt)

    @staticmethod
    def reload_templates() -> None:
        Settings.load_prompt_templates(force_reload=True)
