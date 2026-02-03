from enum import Enum

class CampaignStatus(str, Enum):
    PLANNING = "Planning"
    GENERATING_STRATEGY = "Generating Strategy"
    STRATEGY_REVIEW = "Strategy Review"
    GENERATING_ASSETS = "Generating Assets"
    ASSETS_GENERATED = "Assets Generated"
    ERROR = "Error"
    MISSING_INFO = "Missing Info"

class Tables(str, Enum):
    CAMPAIGNS = "Campaigns"
    BRANDS = "Brands"
    ASSETS = "Content_Assets"