from sqlalchemy.orm import declarative_base

Base = declarative_base()

# Import models so that they are registered on the Base.metadata for Alembic
from app.db import models_user  # noqa: F401,E402
from app.db import models_audit  # noqa: F401,E402
from app.db import models_network  # noqa: F401,E402
from app.db import models_alerts  # noqa: F401,E402
from app.db import models_ai  # noqa: F401,E402

