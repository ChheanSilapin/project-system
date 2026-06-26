# Ensure declarative models are imported when package is imported
from . import user  # noqa: F401
from . import role  # noqa: F401
from . import permission  # noqa: F401
from . import role_permission  # noqa: F401
from . import developer  # noqa: F401
from . import client  # noqa: F401
from . import project  # noqa: F401
from . import project_assignment  # noqa: F401
from . import project_component  # noqa: F401
from . import component_assignment  # noqa: F401
