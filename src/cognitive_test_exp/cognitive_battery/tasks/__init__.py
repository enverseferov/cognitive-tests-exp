"""All tests of the battery, one class per file."""

from .base import CognitiveTest, SpanTest
from .corsi import CorsiTest
from .digit_span import DigitSpanTest
from .flanker import FlankerTest
from .gonogo import GoNoGoTest
from .maze import MazeTest
from .stroop import StroopTest

# order of the sheets / Summary columns in the workbooks (NOT the order the tests run in,
# that is config.DEFAULT_ORDER or the shuffled order)
TEST_CLASSES = [MazeTest, DigitSpanTest, StroopTest, GoNoGoTest, CorsiTest, FlankerTest]
TEST_NAMES = [t.name for t in TEST_CLASSES]

__all__ = ["CognitiveTest", "SpanTest", "TEST_CLASSES", "TEST_NAMES", "MazeTest", "DigitSpanTest",
           "StroopTest", "GoNoGoTest", "CorsiTest", "FlankerTest"]
