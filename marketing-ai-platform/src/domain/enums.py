from enum import Enum

class FieldType(str, Enum):
    SINGLE_LINE_TEXT = "singleLineText"
    MULTILINE_TEXT = "multilineText"
    RICH_TEXT = "richText"
    SINGLE_SELECT = "singleSelect"
    MULTIPLE_RECORD_LINKS = "multipleRecordLinks"
    DATE = "date"
    # ... add others

class Color(str, Enum):
    BLUE = "blue"
    GREEN = "green"
    RED = "red"
    YELLOW = "yellow"
    GRAY = "gray"