from typing import Callable, TypeAlias

import numpy as np
from numpy.typing import NDArray

Frame: TypeAlias = NDArray[np.int16]
AudioCallback: TypeAlias = Callable[[Frame], None]
