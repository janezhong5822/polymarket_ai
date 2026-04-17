"""
Polymarket AI 自动交易机器人
核心包
"""

__version__ = "1.0.0"
__author__ = "Polymarket AI Team"
__license__ = "MIT"

import logging

# 配置根日志记录器
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

# 导入主要模块
from config import Settings
from utils import setup_logger, get_logger
from polymarket import GammaClient, ClobClient
from ai import PromptGenerator, ProbabilityVoter
from trading import TradingEngine, OrderManager

__all__ = [
    'Settings',
    'setup_logger',
    'get_logger',
    'GammaClient',
    'ClobClient',
    'PromptGenerator',
    'ProbabilityVoter',
    'TradingEngine',
    'OrderManager',
]

logger.info(f"Polymarket AI Trading Bot v{__version__} initialized")
